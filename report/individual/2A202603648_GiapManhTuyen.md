# Báo cáo cá nhân · Lab 17

> Báo cáo tổng hợp kết quả thực thi và liên kết đến các bằng chứng trong repository; các giả định của thiết kế được nêu tại mục S3.

## 1. Thông tin học viên

- Họ và tên: Giáp Mạnh Tuyên
- MSSV: 2A202603648
- Lớp: K5 · L3/L4 · Track 2
- Email: [26ai.tuyengm@vinuni.edu.vn](mailto:26ai.tuyengm@vinuni.edu.vn)
- Link repo bài nộp: [GitHub](https://github.com/Tanashi-Titus/K5-L3L4-Track2-DAY17-GiapManhTuyen-2A202603648-GPU-Platform)
- Ngày học Day17 theo lịch lớp: 2026-12-01 (theo xác nhận của học viên)
- Môi trường S1: Linux x86_64, Tesla T4 15 GiB, NVIDIA driver 580.82.07, Python 3.13.16, PyTorch 2.14.1+cu130, CUDA runtime 13.0, cuDNN 9.2.800.
- Môi trường S2: Windows 10, Python 3.13.2, 8 worker gợi ý; spawn và local IO check đạt.
- Nguồn S1: các file kết quả ghi nhận benchmark trên Tesla T4; hash pipeline và thời gian đo được lưu trong từng JSON để đối chiếu.

## 2. Tóm tắt cách làm

S1 gồm profile baseline và benchmark trên Tesla T4; bảng kết quả và thông tin source hash được ghi trong [OPTIMISE](../../submission/s1/OPTIMISE.md). S2 gồm matrix, scaling, shard và replay hai policy autoscale; dự đoán cùng dấu thời gian được lưu trong [predictions.yaml](../../submission/s2/predictions.yaml) và kết quả matrix. S3 thiết kế hai tầng cho ParcelSnap, với các giả định tải, throughput, SLO và chi phí được trình bày trong [DESIGN](../../submission/s3/DESIGN.md).

## 3. Kết quả và bằng chứng

### S1 — GPU

- Stack: [STACK.md](../../submission/s1/STACK.md)
- Phân tích tối ưu: [OPTIMISE.md](../../submission/s1/OPTIMISE.md)
- Kết quả export: [s1.json](../../results/s1.json)
- Baseline: [bench_baseline.json](../../results/s1/bench_baseline.json)
- Profile: [profile_baseline_summary.json](../../results/s1/profile_baseline_summary.json)
- Các tag tối ưu: `amp_fp16`, `amp_fp16_channels_last`, `amp_fp16_channels_last_compile`.
- Tag export: `amp_fp16_channels_last`; đạt 1,879 img/s, p95 3.59 ms, cold start 0.275 s và 100% prediction agreement.
- Benchmark theo các tag và số liệu chi tiết được tổng hợp tại [OPTIMISE](../../submission/s1/OPTIMISE.md); kết quả export dùng tag `amp_fp16_channels_last`.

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

Đường scaling W1 đạt cao nhất ở bốn process: 2.46× so với một process; tám process đạt 2.00×. Fit Amdahl xấp xỉ cho `s = 0.35`. Queue policy trên seed 1836 đạt p95 wait 1 s, không có task vi phạm SLO; CPU policy tham chiếu có p95 wait 137 s. S3 chọn queue depth/oldest-item age làm tín hiệu scale để xử lý backlog theo kết quả replay.

## 5. Môi trường thực thi

Môi trường Linux/Tesla T4 được dùng cho S1; Windows 10 được dùng để đo S2 và kiểm tra chạy `spawn`. Các lệnh status và checker S3 đã chạy trên repository này.

## 6. Tự đánh giá

- Trạng thái CLI: `python run.py status` báo 14/14 sản phẩm cốt lõi hiện diện.
- S3: 19/19 consistency checks đạt.
- Các kết quả S1/S2 và giả định S3 được dẫn tới file bằng chứng trong các mục trên.
- Công cụ hỗ trợ: Codex được dùng để rà soát code, phân tích log và biên tập liên kết bằng chứng; số liệu được trích từ các file kết quả trong repository.

## 7. Tài liệu tham khảo

Hướng dẫn, source và rubric của repo bài lab; raw numbers được dẫn từ `results/s1/`, `results/s2/` và các file export. Bộ dữ liệu S1 là tập con CIFAR-10 được `lab/s1/prepare_data.py` tạo theo seed 17. Giá T4 `$0.35/GPU-hour` trong S3 là giả định của bài thiết kế, không phải báo giá nhà cung cấp.
