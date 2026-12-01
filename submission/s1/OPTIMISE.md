# S1 profile and optimization findings

> **Provenance needs reconciliation before submission:** the baseline, `amp_fp16`, and `amp_fp16_channels_last` JSON files all record pipeline SHA `39106c29a962b173`; the compile run records `fa588b56e8d66436`; the current `lab/s1/pipeline.py` hashes to `50e00da700ec8328`. The measured logs do not prove that the listed changes were present in the exact source used for each run. Restore each recorded source snapshot or rerun the tags on GPU and update the table before claiming these comparisons as reproducible.

## Profile before changes

The baseline profiler measured a median **6.02 ms waiting for the next batch** and **16.98 ms moving/computing it** per training step (40-step CUDA profile). This points to model compute as the larger share on the measured T4, while the two-core host and Python/PIL resize pipeline still consume about a quarter of the step. The baseline inference throughput was 1,419 img/s, p95 batch latency 4.71 ms, with 100% agreement against the frozen fp32 reference.

## Measured changes

| Tag | Change | Train img/s | Inference img/s | Infer speed-up vs baseline | p95 batch ms | Cold start | Agreement |
|---|---|---:|---:|---:|---:|---:|---:|
| baseline | fp32, contiguous | 830.1 | 1,419.2 | 1.00× | 4.71 | 0.189 s | 100% |
| amp_fp16 | CUDA autocast fp16 for train/infer | 838.8 | 1,446.5 | 1.02× | 5.34 | 0.184 s | 100% |
| amp_fp16_channels_last | autocast + channels-last | 850.9 | 1,879.1 | 1.32× | 3.59 | 0.275 s | 100% |
| amp_fp16_channels_last_compile | compile with AMP/channels-last | 818.2 | 1,964.1 | 1.38× | 2.93 | 21.758 s | 100% |

FP16 alone barely changed inference throughput and worsened p95 latency (5.34 vs 4.71 ms), so it was not enough on its own. Adding channels-last gave a useful 32% inference throughput gain and reduced p95 latency by 24%; its 2.5% train-throughput gain is small. All measured prediction agreements stayed at 100%.

Compilation was the change that did not help the whole pipeline: it made steady-state inference only 4.5% faster than AMP + channels-last, reduced training throughput by 1.4% versus baseline, and raised cold start from 0.275 s to 21.758 s. For a service where a newly started replica must become ready quickly, the small steady-state gain does not repay that startup cost. The exported result is AMP + channels-last, so S2/S3 use the non-compiled cold-start measurement.

The raw runs and profile summary are in [`results/s1/`](../../results/s1/). The exported choice is [`results/s1.json`](../../results/s1.json).
