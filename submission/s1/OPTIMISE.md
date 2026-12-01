# S1 profile and optimization findings

> **Provenance audit:** baseline was recorded at 17:14, `amp_fp16` at 17:16, `amp_fp16_channels_last` at 17:17, and the run labeled compile at 17:20 on 2026-12-01 (+07). The first three all record pipeline SHA `39106c29a962b173`, which matches the starter source in commit `3a264d0`; they are not distinct code versions in the history. The compile run records `fa588b56e8d66436`, but no matching source snapshot exists in reachable or unreachable Git objects. `results/s1.json` selected the channels-last-labeled JSON at 20:07. The current `lab/s1/pipeline.py` hashes to `50e00da700ec8328` and first appears in commit `50a53c4` at 21:53—after all four benchmark timestamps and the export. The table below records the JSON values, but their tags do not establish which code produced them. Rerun on a GPU with a saved source snapshot before attributing speed changes to the current code.

## Profile before changes

The baseline profiler measured a median **6.02 ms waiting for the next batch** and **16.98 ms moving/computing it** per training step (40-step CUDA profile). This points to model compute as the larger share on the measured T4, while the two-core host and Python/PIL resize pipeline still consume about a quarter of the step. The baseline inference throughput was 1,419 img/s, p95 batch latency 4.71 ms, with 100% agreement against the frozen fp32 reference.

## Raw benchmark records

| Tag | Change | Train img/s | Inference img/s | Infer speed-up vs baseline | p95 batch ms | Cold start | Agreement |
|---|---|---:|---:|---:|---:|---:|---:|
| baseline | fp32, contiguous | 830.1 | 1,419.2 | 1.00× | 4.71 | 0.189 s | 100% |
| amp_fp16 | CUDA autocast fp16 for train/infer | 838.8 | 1,446.5 | 1.02× | 5.34 | 0.184 s | 100% |
| amp_fp16_channels_last | autocast + channels-last | 850.9 | 1,879.1 | 1.32× | 3.59 | 0.275 s | 100% |
| amp_fp16_channels_last_compile | compile with AMP/channels-last | 818.2 | 1,964.1 | 1.38× | 2.93 | 21.758 s | 100% |

All four logs report 100% prediction agreement. Because the first three carry the same starter-source hash and the fourth has no retained source snapshot, these numbers do **not** verify that AMP, channels-last, or compilation caused the observed differences. The 1.02× and 1.32× throughput ratios are descriptive comparisons of the recorded JSON files only; source attribution remains unresolved.

The run tagged `amp_fp16_channels_last_compile` reports 1,964 img/s and a 21.758 s cold start. Its source snapshot is missing, so this cannot be treated as a reproducible compile comparison. The historical export points to `bench_amp_fp16_channels_last.json` (1,879 img/s; 0.275 s cold start); S2/S3 consume that exported value, with the provenance caveat above.

The raw runs and profile summary are in [`results/s1/`](../../results/s1/). The exported choice is [`results/s1.json`](../../results/s1.json).
