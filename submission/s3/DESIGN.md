# ParcelSnap: scaling image classification at a sorting station

## 1. Application and load

ParcelSnap accepts a parcel photo from a sorting-station camera, validates and normalizes it, queues it for inference, then returns one of ten parcel-image labels and a confidence score. The planning scenario is **20 images/s at peak**: 100 concurrent stations, each sending one image every five seconds. The assumed daily average is one quarter of peak (5 images/s); this is a scenario assumption, not a figure from station traffic logs. The **250 ms p95** target is a planning SLO, not a measured production result.

## 2. Bottleneck and evidence

At the measured batch size of 16, the selected Tesla T4 path reached **1,879 img/s**, with **3.59 ms p95 batch latency**, **0.275 s cold start**, and 100% prediction agreement. The compiled variant reached 1,964 img/s but took 21.76 s to cold start, so this design uses the non-compiled AMP + channels-last result. These are lab benchmark numbers; the design assumes the service uses bounded micro-batches and needs a separate single-image/load test before deployment.

The S2 laptop results show why the API and inference tiers need different signals. Threads sped up socket IO 7.36×, while the CPU autoscaler saw low CPU and let p95 queue wait reach 137 s. The queue policy brought that student-seeded replay to 1 s p95 at the cost of 430 rather than 220 worker-seconds. This synthetic worker result motivates a queue signal; its wait times do not predict this image service's latency.

## 3. Sizing

The CPU API is assumed to sustain 25 requests/s per replica at 70% target utilization. At peak it needs `ceil(20 / (25 × 0.7)) = 2` replicas. Its assumed service time is 20 ms, so Little's Law gives `L = 20 × 0.02 = 0.4` requests in flight. Keep one replica at minimum.

For inference, the checker input is the measured batch-16 throughput `X = 1,879.13 images/s` at 70% target utilization. At 20 images/s, the arithmetic gives `ceil(20 / (1,879.13 × 0.7)) = 1` GPU replica, but this is only a preliminary capacity estimate: the S1 run did not measure single-image throughput, and waiting to fill a batch of 16 would violate the 250 ms SLO at this arrival rate. The service must flush partial batches on a short timer and verify single-image and burst behavior before treating one replica as sufficient. Its planning residence time is 50 ms including bounded micro-batch wait and response handling, so `L = 20 × 0.05 = 1` request. Keep one replica warm because measured cold start is 0.275 s, slightly above the SLO. Peak headroom during one cold start is `λ × T_cold = 20 × 0.275 = 5.51` images; the warm replica handles traffic during replacement.

## 4. Architecture and scaling

```mermaid
flowchart LR
  Camera[Station cameras] --> API[CPU API: validate, auth, enqueue]
  API --> Q[Durable image queue]
  Q --> GPU[Ready T4 inference pods: micro-batch ≤16]
  GPU --> API
  API --> Camera
  GPU --> DLQ[Low-confidence / failed-image review]
```

The API is a Kubernetes Deployment scaled by CPU and request concurrency. The inference service is a Deployment scaled by queue depth and oldest request age, with a floor of one ready replica. Queue-based scaling reacts to work waiting for service; CPU is low in the lab's IO-bound simulation even when its queue is unhealthy. The readiness probe only succeeds after weights are loaded and a warm-up inference succeeds. The HPA references `inference_queue_depth`; a cluster must install a custom-metrics adapter that exports this metric.

## 5. GPU choice and sharing

Use one dedicated Tesla T4 per inference replica. At the assumed 20 images/s peak, a single T4 is far below the measured throughput, so time-slicing or MIG would add contention without helping this scenario. Keep the inference namespace's GPU quota at one initially; allow a second GPU only for a sustained queue alert or a maintenance/rollout window. If demand grows beyond the tested envelope, re-benchmark batching and model accuracy before raising the replica limit.

## 6. Manifests

The files in `manifests/` define the CPU API Deployment/Service, GPU inference Deployment/Service, and queue-depth autoscaling policy. The image tags are local build targets and must be built and available on the cluster before applying the manifests. The inference `readinessProbe` calls `/health/ready`; the application must return success only after weights load and warm-up completes. The T4 request is an integer resource quantity. The HPA also requires a custom-metrics adapter for `inference_queue_depth`.

## 7. Failure modes

- Corrupt, dark or oversized station photos: watch decode errors, dimensions and low-confidence share; reject malformed uploads and send uncertain parcels to a human exception lane.
- Belt-speed burst: watch queue depth, oldest item age and p95 latency; scale from queue signals, retain one warm GPU and place overflow in a durable retry queue.
- GPU memory/device fault: watch readiness failures, CUDA errors and memory use; keep the pod out of service, restart on a healthy node and divert parcels to manual sorting.
- Model/camera drift: watch confidence and human override rate by class, station and model version; roll back the model and replay quarantined images after validation.

## 8. Cost and cheaper option

For a transparent planning estimate, assume a T4 costs **$0.35 per GPU-hour** (an input to this exercise, not a provider quote). The design keeps one GPU warm all day, so both minimum and peak allocation are 24 GPU-hours/day, or **$8.40/day**. With 5 average images/s (432,000/day), that is about **$0.0194 per 1,000 images** when the full daily warm capacity is charged to average daily volume. At peak 20 images/s, the same GPU-hour rate amortizes to $0.0049 per 1,000 images.

A cheaper option is a CPU-only quantized model or scale-to-zero GPU. It lowers GPU spend but needs a new throughput/accuracy benchmark; CPU inference likely needs more replicas, while scale-to-zero adds the measured cold start before the first image can be served. These options fit an offline/manual lane whose latency target can absorb that delay.

## Assumptions and limits

The load profile, API throughput, 50 ms inference residence time and GPU-hour price are explicit design assumptions. S1 throughput was measured with batch 16 on a shared T4 environment, and S2 ran on an 8-worker Windows laptop; neither is a production load test. The one-GPU result is provisional until a single-image, bounded-batch load test confirms the 250 ms SLO. Revisit the size after testing real camera images, queue bursts and node failure.
