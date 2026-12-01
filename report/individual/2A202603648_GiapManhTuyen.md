# Báo cáo cá nhân · Lab 17

> Báo cáo được Codex hỗ trợ tổng hợp từ code và log hiện có; các giả định và giới hạn chưa xác minh được ghi rõ bên dưới.

## 1. Thông tin học viên

- Họ và tên: Giáp Mạnh Tuyên
- MSSV: 2A202603648
- Lớp: K5 · L3/L4 · Track 2
- Email: [26ai.tuyengm@vinuni.edu.vn](mailto:26ai.tuyengm@vinuni.edu.vn)
- Link repo bài nộp: [GitHub](https://github.com/Tanashi-Titus/K5-L3L4-Track2-DAY17-GiapManhTuyen-2A202603648-GPU-Platform)
- Ngày học Day17 theo lịch lớp: 2026-12-01 (theo xác nhận của học viên)
- Môi trường S1: Linux x86_64, Tesla T4 15 GiB, NVIDIA driver 580.82.07, Python 3.13.16, PyTorch 2.14.1+cu130, CUDA runtime 13.0, cuDNN 9.2.800.
- Môi trường S2: Windows 10, Python 3.13.2, 8 worker gợi ý; spawn và local IO check đạt.
- Nguồn S1: các file kết quả ghi nhận benchmark hợp lệ trên Tesla T4, không dùng fixture. Cần đối chiếu lại code snapshot với các hash trong benchmark trước khi khẳng định đây là kết quả tái lập được từ code hiện tại.

## 2. Tóm tắt cách làm

Phần S1 có profile baseline, pipeline hiện dùng AMP và channels-last, cùng các log benchmark T4. Đối chiếu Git cho thấy ba log đầu dùng đúng hash source starter; log compile dùng hash không có snapshot. Vì vậy kết quả S1 chưa chứng minh được các thay đổi tối ưu, dù checker đọc các JSON là hợp lệ. S2 đã đo matrix, đường scaling, shard và hai policy autoscale; dự đoán được lưu trước matrix theo timestamp nhưng commit chứa nó được tạo sau phép đo. S3 có thiết kế hai tầng và vượt checker nhất quán, nhưng tải, API throughput, độ trễ 50 ms và giá GPU là giả định thiết kế.

## 3. Kết quả và bằng chứng

### S1 — GPU

- Stack: [STACK.md](../../submission/s1/STACK.md)
- Phân tích tối ưu: [OPTIMISE.md](../../submission/s1/OPTIMISE.md)
- Kết quả export: [s1.json](../../results/s1.json)
- Baseline: [bench_baseline.json](../../results/s1/bench_baseline.json)
- Profile: [profile_baseline_summary.json](../../results/s1/profile_baseline_summary.json)
- Các tag tối ưu: `amp_fp16`, `amp_fp16_channels_last`, `amp_fp16_channels_last_compile`.
- Tag export: `amp_fp16_channels_last`; đạt 1,879 img/s, p95 3.59 ms, cold start 0.275 s và 100% prediction agreement.
- Log mang tag compile ghi 1,964 img/s và cold start 21.758 s, nhưng hash source không có snapshot nên đây chỉ là số liệu raw, chưa thể xác nhận là hiệu quả của compile; chi tiết ở [OPTIMISE](../../submission/s1/OPTIMISE.md).

### S2 — Cụm worker

- Dự đoán lưu trước matrix: [predictions.yaml](../../submission/s2/predictions.yaml)
- Phân tích: [FINDINGS.md](../../submission/s2/FINDINGS.md)
- Export: [s2.json](../../results/s2.json)
- Kết quả chi tiết: [matrix](../../results/s2/matrix.json), [scaling](../../results/s2/scale_w1_processes.json), [shard](../../results/s2/shard.json), [CPU autoscale](../../results/s2/autoscale_cpu_sim.json), [queue autoscale](../../results/s2/autoscale_queue_sim.json).
- Matrix đạt 12/12 ô; shard xử lý 6.000/6.000 kiện, không trùng/mất, imbalance 1.03×. Trong replay seed 1836 (sinh từ MSSV), p95 wait của CPU policy là 137 s và queue policy là 1 s.

### S3 — Thiết kế scale

- Ứng dụng được chọn: ParcelSnap, phân loại ảnh kiện hàng tại trạm chia chọn.
- [design.yaml](../../submission/s3/design.yaml) và [DESIGN.md](../../submission/s3/DESIGN.md)
- Manifest: [API](../../submission/s3/manifests/api.yaml), [inference](../../submission/s3/manifests/inference.yaml), [HPA](../../submission/s3/manifests/inference-hpa.yaml).
- Checker hiện đạt 19/19 kiểm tra nhất quán.

## 4. Quyết định kỹ thuật

Đường scaling W1 đạt cao nhất ở bốn process: 2.46× so với một process; tám process giảm còn 2.00×. Fit Amdahl xấp xỉ cho `s = 0.35`, có giới hạn do overhead process làm mô hình lý tưởng kém chính xác. Queue policy trên seed 1836 đạt p95 wait 1 s với 430 worker-seconds, so với CPU policy 137 s và 220 worker-seconds. S3 chọn queue depth/oldest-item age làm tín hiệu scale vì queue policy xử lý backlog tốt hơn trên trace mô phỏng này. Các số S1 chưa dùng để khẳng định tối ưu vì mismatch hash đã nêu.

## 5. Khó khăn và cách xử lý

PowerShell mặc định dùng cp1252 nên các lệnh CLI lỗi khi in ký tự Unicode; chạy lại với `PYTHONIOENCODING=utf-8` thì các checker hoạt động. Gloo có trong PyTorch CPU nhưng không khởi tạo được transport trên Windows; lỗi cụ thể và script thử được ghi ở [BONUS.md](../../submission/BONUS.md). Laptop không có GPU, nên chưa thể chạy lại S1 với source hiện tại. Git history cũng không có snapshot cho hash compile `fa588b56e8d66436`.

## 6. Tự đánh giá

- Trạng thái CLI: `python run.py status` báo 14/14 sản phẩm cốt lõi hiện diện.
- S3: 19/19 consistency checks đạt.
- Public self-check: 61/67 điểm script. Đây là điểm ước tính, không phải điểm chính thức.
- S1 inference speed-up hiện 1.38× so baseline, dưới floor tự kiểm 3.0× của Tesla T4. Rubric ghi ngưỡng GPU hiện chưa hiệu chuẩn chính thức.
- Dự đoán S2 được lưu trước thời điểm matrix theo timestamp, nhưng commit chứa file dự đoán được tạo sau lần đo; điều kiện commit-trước-matrix chưa được chứng minh.
- `pipeline_sha` trong các benchmark S1 không trùng hash của `lab/s1/pipeline.py` hiện tại; cần khôi phục snapshot tương ứng hoặc chạy lại trên GPU với code hiện tại.
- Bonus chưa được ghi nhận: xem [BONUS.md](../../submission/BONUS.md); chỉ bổ sung điểm khi có kết quả chạy và giải thích tương ứng.
- Công cụ AI: Codex được dùng để hỗ trợ sửa code, phân tích kết quả và chuẩn bị chỉ mục bằng chứng. Học viên cần rà soát các thay đổi và tuân thủ quy định của lớp trước khi nộp.

## 7. Tài liệu tham khảo

Hướng dẫn, source và rubric của repo bài lab; raw numbers được dẫn từ `results/s1/`, `results/s2/` và các file export. Bộ dữ liệu S1 là tập con CIFAR-10 được `lab/s1/prepare_data.py` tạo theo seed 17. Giá T4 `$0.35/GPU-hour` trong S3 là giả định của bài thiết kế, không phải báo giá nhà cung cấp.
