# Báo cáo cá nhân · Lab 17

> Bản này ghi thông tin định danh và chỉ mục bằng chứng có trong repo. Học viên cần tự xác nhận thông tin lịch lớp, repo/LMS, và tự viết phần phản tư cá nhân trước khi nộp.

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

Học viên tự viết phần tóm tắt đường đi từ profile đến tối ưu pipeline, phép đo song song, policy scale và thiết kế S3; nêu phần nào tự thực hiện và giới hạn còn lại.

## 3. Kết quả và bằng chứng

### S1 — GPU

- Stack: [STACK.md](../../submission/s1/STACK.md)
- Phân tích tối ưu: [OPTIMISE.md](../../submission/s1/OPTIMISE.md)
- Kết quả export: [s1.json](../../results/s1.json)
- Baseline: [bench_baseline.json](../../results/s1/bench_baseline.json)
- Profile: [profile_baseline_summary.json](../../results/s1/profile_baseline_summary.json)
- Các tag tối ưu: `amp_fp16`, `amp_fp16_channels_last`, `amp_fp16_channels_last_compile`.
- Tag export: `amp_fp16_channels_last`; đạt 1,879 img/s, p95 3.59 ms, cold start 0.275 s và 100% prediction agreement.
- Tag compile đạt 1,964 img/s nhưng cold start 21.758 s; phân tích đánh đổi ở OPTIMISE.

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

Học viên tự bổ sung lý do cá nhân và chuẩn bị giải thích một con số trong vấn đáp. Các số đo, công thức sizing và giả định hiện có trong [OPTIMISE](../../submission/s1/OPTIMISE.md), [FINDINGS](../../submission/s2/FINDINGS.md) và [DESIGN](../../submission/s3/DESIGN.md).

## 5. Khó khăn và cách xử lý

Học viên tự ghi các khó khăn đã gặp và cách xác nhận đã xử lý. Trong phiên tự kiểm của repo, các lệnh CLI cần `PYTHONIOENCODING=utf-8` trên PowerShell để in ký tự Unicode.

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

Code, dữ liệu CIFAR-10 và hướng dẫn trong repo đề bài; số đo được dẫn từ các file `results/` ở trên. Học viên tự bổ sung các nguồn ngoài repo đã dùng, nếu có.
