# Walkthrough - Tra Cứu và Lưu Trữ Toàn Bộ Cấu Trúc, Mã Nguồn Gói 00_SHARED_INTEGRATION

## 1. Tóm tắt kết quả cập nhật
Theo đúng nguyên tắc kỹ thuật chuẩn xác và thống nhất với người dùng:
1. **Lưu toàn văn 100% các file mã nguồn, thuật toán hình học và cấu hình tham số** (`.py`, `.m`, `.yaml`, `.seqmap`, `.txt`, `.json`) vào tệp Markdown.
2. **Không nhồi nhét dữ liệu dạng bảng biểu lớn** (`.jsonl` 6.551 dòng, `.csv` 6.608 dòng, và các file nhãn 3D ~8 MB) vào file Markdown để tránh làm phình tệp, giật lag trình đọc và tràn cửa sổ ngữ cảnh AI. Thay vào đó, tài liệu lưu trữ đầy đủ **Đường dẫn, Vai trò hệ thống, Cấu trúc Schema, Dòng mẫu và Lệnh thao tác trực tiếp trên thư mục thật**.

Tài liệu hoàn chỉnh hiện được lưu tại:
- [CAU_TRUC_VA_MA_NGUON_GOI_00_SHARED_INTEGRATION.md](file:///e:/KLTN-ADAS/reference/CAU_TRUC_VA_MA_NGUON_GOI_00_SHARED_INTEGRATION.md)

## 2. Toàn bộ mã nguồn & cấu hình được lưu trữ toàn văn 100%
- **Cấu hình YAML & Checkpoint**:
  - `configs/timebase.template.yaml`: Quy định biến số `dt_s` thời gian khung hình cho TTC của Khang.
  - `frozen_checkpoints/README.md`: Hướng dẫn khóa checkpoint SH-05.
- **Mã nguồn Python quản trị & kiểm tra**:
  - `prepare_member_view.py`: Script tự động tạo NTFS Junction / Symlink vào `ADAS_DATA_ROOT`.
  - `verify_data.py`: Script xác thực 6.607 tệp bằng SHA-256.
- **Toàn bộ 11 tệp MATLAB DevKit**:
  - `projectToImage.m`: Chiếu tọa độ điểm 3D sang 2D qua ma trận camera $P$.
  - `computeBox3D.m`: Tính 8 góc hộp 3D và ma trận xoay góc Yaw $R_y$.
  - `computeOrientation3D.m`: Tính vector hướng nhìn của phương tiện.
  - `drawBox3D.m`: Vẽ khung hộp 3D theo mức độ che khuất (Occlusion/Truncation).
  - `drawBox2D.m`: Vẽ Bounding Box 2D và chú thích nhãn.
  - `readCalibration.m`: Đọc ma trận camera calibration $P_0, P_1, P_2, P_3$.
  - `readLabels.m`: Trích xuất 17 trường nhãn ground truth hoặc 18 trường hypothesis.
  - `writeLabels.m`: Ghi file nhãn kết quả bám vết theo chuẩn KITTI Benchmark.
  - `visualization.m`: Giao diện trực quan hóa 2 màn hình đồng bộ 2D và 3D.
  - `run_demo.m` & `run_readWriteDemo.m`: Script demo vòng lặp duyệt sequence qua phím bấm.
- **Tài liệu quy chuẩn & Danh mục chuỗi Seqmap**:
  - `canonical/KITTI/Tracking/devkit/readme.txt`: Chi tiết 17 trường nhãn và công thức tích hợp Velodyne sang Camera.
  - `evaluate_tracking.seqmap` & `evaluate_tracking.seqmap.test`: Bản đồ danh sách chuỗi Dev, Val và Test.
- **Toàn bộ các tệp cấu hình JSON**:
  - `package_summary.json`, `dataset_catalog.json`, `mount_points.json`, `UPLOAD_READY.json`, `canonical/Integration/summary.json`.

## 3. Phần danh mục nhận diện các tệp bảng biểu lớn
- `canonical/Integration/dev/manifest.jsonl` (1.98 MB, 5.089 dòng) & `val/manifest.jsonl` (568 KB, 1.462 dòng).
- `package_inventory.csv` (1.18 MB, 6.608 dòng) & `SHA256SUMS.txt` (827 KB, 6.608 dòng).
- 18 tệp nhãn `canonical/KITTI/Tracking/training/label_02/*.txt` (~8 MB).
- Cung cấp sẵn các đoạn mã PowerShell và Python một dòng để người dùng/agent có thể đọc, lọc hoặc nạp thẳng vào dataframe khi cần chạy thật.
