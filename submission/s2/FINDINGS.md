# S2 measurements and findings

## Predictions vs measurements

The matrix used eight workers, matching the suggestion in `results/local.json`. The prediction file's modification time is before the matrix timestamp. Measured speed-up is relative to the sequential cell on this Windows 10 laptop (Python 3.13.2); process startup and the local IO server are included in the measurements.

| Workload | Mode | Predicted | Measured | What happened |
|---|---|---:|---:|---|
| W1 Python route cost | threads | 1.00× | 0.82× | GIL prevents parallel Python bytecode; scheduling adds overhead. |
| W1 Python route cost | processes | 5.00× | 0.80× | This single run was slower than sequential (8.82 s vs 7.09 s); process-pool startup and distribution overhead erased parallel work. |
| W1 Python route cost | async | 1.00× | 0.67× | CPU-bound coroutines run on the event-loop thread and add scheduling overhead. |
| W2 SHA-256 | threads | 5.00× | 5.31× | Hashing runs in C and releases the GIL, allowing threads to use multiple cores. |
| W2 SHA-256 | processes | 4.00× | 1.63× | Each task carries only a seed, not the 160 MB payload; extra processes re-read the 160 MB workload and add startup/memory-bandwidth pressure. |
| W2 SHA-256 | async | 1.00× | 1.23× | Async does not parallelize this synchronous CPU work; this one-run difference is too small to treat as a real gain without repeats. |
| W3 remote IO | threads | 7.00× | 7.36× | Threads overlap socket waits effectively. |
| W3 remote IO | processes | 6.00× | 2.65× | Separate Python processes pay more overhead than needed for socket waits. |
| W3 remote IO | async | 7.50× | 2.54× | Eight requests can be in flight, but async still lost to threads in this single run; the matrix does not isolate the cause. |

The strong prediction errors for W1 processes and W3 async are useful: worker count alone does not predict speed-up. Task size, process startup, concurrency caps and the service itself matter. Full raw timings are in [`results/s2/matrix.json`](../../results/s2/matrix.json).

## Process scaling and Amdahl

For W1 processes, the measured times were 8.93, 5.35, 3.63 and 4.47 seconds at 1, 2, 4 and 8 processes. Four processes were best at **2.46×**; eight fell to **2.00×**, so the host did not benefit from using every suggested worker for these tasks. A least-squares Amdahl fit to the four measured speed-ups estimates a serial fraction of about **s = 0.35**. This is only a rough fit: fixed process startup and task-distribution overhead violate the ideal Amdahl model, especially at eight processes. See [`results/s2/scale_w1_processes.json`](../../results/s2/scale_w1_processes.json).

## Sharding

The four spawned workers processed all **6,000 parcels exactly once**, with zero duplicates, zero missing parcels, and **1.03× imbalance**. Using the complete parcel identifier as the key spreads work more evenly than assigning every parcel from one depot to the same worker; a stable BLAKE2 digest keeps the assignment consistent across Python processes. Evidence: [`results/s2/shard.json`](../../results/s2/shard.json).

## Queue scaling vs CPU scaling

On the student-derived replay (seed 1836, S1 cold start 0.275 s), the CPU policy stayed at one worker because observed CPU was low even as the IO queue grew. It reached **137 s p95 wait**, **220 worker-seconds**, and cost **23,620** under the lab's worker-second plus lateness formula. The queue policy grew workers in response to backlog and cold-start needs: **1 s p95 wait**, **430 worker-seconds**, and cost **430**. The extra 210 worker-seconds avoided a large lateness penalty in this replay. This is one trace, not a guarantee for every workload; the grader also replays the policy on public and hidden seeds.

Evidence: [`results/s2/autoscale_cpu_sim.json`](../../results/s2/autoscale_cpu_sim.json), [`results/s2/autoscale_queue_sim.json`](../../results/s2/autoscale_queue_sim.json), and [`results/s2.json`](../../results/s2.json).
