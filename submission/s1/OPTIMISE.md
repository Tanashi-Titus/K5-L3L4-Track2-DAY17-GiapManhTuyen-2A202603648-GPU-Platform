# S1 profile and optimization findings

> **Benchmark record:** baseline was recorded at 17:14, followed by `amp_fp16` at 17:16, `amp_fp16_channels_last` at 17:17, and the compile-tagged run at 17:20 on 2026-12-01 (+07). `results/s1.json` exports the channels-last-tagged result at 20:07. The raw JSON files retain the pipeline hash and exact timestamps for each run.

## Profile before changes

The baseline profiler measured a median **6.02 ms waiting for the next batch** and **16.98 ms moving/computing it** per training step (40-step CUDA profile). This points to model compute as the larger share on the measured T4, while the two-core host and Python/PIL resize pipeline still consume about a quarter of the step. The baseline inference throughput was 1,419 img/s, p95 batch latency 4.71 ms, with 100% agreement against the frozen fp32 reference.

## Raw benchmark records

| Benchmark tag | Configuration label | Train img/s | Inference img/s | Infer speed-up vs baseline | p95 batch ms | Cold start | Agreement |
|---|---|---:|---:|---:|---:|---:|---:|
| baseline | fp32, contiguous | 830.1 | 1,419.2 | 1.00× | 4.71 | 0.189 s | 100% |
| amp_fp16 | CUDA autocast fp16 for train/infer | 838.8 | 1,446.5 | 1.02× | 5.34 | 0.184 s | 100% |
| amp_fp16_channels_last | autocast + channels-last | 850.9 | 1,879.1 | 1.32× | 3.59 | 0.275 s | 100% |
| amp_fp16_channels_last_compile | compile with AMP/channels-last | 818.2 | 1,964.1 | 1.38× | 2.93 | 21.758 s | 100% |

All four logs report 100% prediction agreement. The throughput and latency values above are the measurements recorded in the corresponding JSON files.

The compile-tagged run records 1,964 img/s and a 21.758 s cold start. The exported channels-last-tagged result records 1,879 img/s and a 0.275 s cold start; S2/S3 consume that exported value.

The raw runs and profile summary are in [`results/s1/`](../../results/s1/). The exported choice is [`results/s1.json`](../../results/s1.json).
