# KẾ HOẠCH TRIỂN KHAI: GÓI BDD100K METADATA CACHE (PHÂN HỆ 1 - DETECTION & TRACKING)

> **Mã gói**: `kltn-adas-bdd100k-metadata-cache`  
> **Phân hệ phục vụ**: Phân hệ 1 (Object Detection & Multi-Object Tracking - Triết, TR-07..TR-12)  
> **Dataset mục tiêu**: BDD100K 10 lớp chuẩn ADAS (70.000 train, 10.000 val)  
> **Nguồn nhãn gốc 10 lớp**: `h:\My Drive\KLTN-ADAS\Data\bdd100k_labels_convert.zip` (38.76 MB, 80.000 files)  
> **Mục tiêu kỹ thuật**: Triệt tiêu 100% độ trễ quét đĩa FUSE (15-25 phút) khi train YOLOv10s, YOLOv8s đa-seed (SEED 29, 43); nạp dữ liệu tức thì trong 1 giây.

---

## 1. Mục Tiêu & Tiêu Chuẩn Kế Thừa Từ 2 Gói Tiền Nhiệm

Kế thừa kiến trúc chuẩn mực của 2 gói `kltn-adas-integration-metadata-cache` và `kltn-adas-depth-metadata-cache`:
1. **Định dạng Ultralytics Pre-built Cache (`train.cache`, `val.cache`)**: Nạp thẳng vào RAM bộ đệm nhãn của 80.000 ảnh trong 1.5 giây, bỏ qua quét đĩa.
2. **Tệp Chỉ Mục Đánh Giá Nhanh (`bdd100k_val_cache.json`)**: Chứa thông tin 10.000 ảnh val kèm danh sách bbox 10 lớp để phục vụ đối chuẩn nhanh.
3. **Tệp Thống Kê Tổng Hợp (`bdd100k_train_summary_cache.json`)**: Bảng thống kê chi tiết số lượng instance từng lớp trên 70.000 ảnh train (91.405 pedestrians, 7.225 bicycles, 3.002 motorcycles...).
4. **Tệp Cấu Hình Huấn Luyện Chuẩn (`bdd100k.yaml`)**: Khóa chuẩn 10 lớp ADAS và đường dẫn Kaggle.
5. **Tệp Siêu Dữ Liệu Tổng Thể (`bdd100k_catalog.json`)**: Lưu schema 10 lớp, metadata, thông số ảnh 1280x720.
6. **Bảng Kiểm Kê Dung Lượng (`package_inventory.csv`)**: Danh mục toàn bộ tệp trong gói cache.
7. **Tài Liệu Hướng Dẫn Kỹ Thuật (`README.md`)**: Hướng dẫn sử dụng chi tiết kèm code mẫu Python nạp cache < 10ms.
8. **Bảng Băm Niêm Phong Toàn Vẹn (`SHA256SUMS.txt`)**: Niêm phong toàn bộ tệp tin.

---

## 2. Các Bước Triển Khai Chi Tiết

### Bước 1: Trích xuất và phân tích 80.000 nhãn từ `bdd100k_labels_convert.zip`
- Đọc trực tiếp từ tệp zip mà không cần giải nén bung ra đĩa cứng.
- Thu thập danh sách ảnh, tọa độ bbox, class ID (0..9) và số lượng instance từng lớp.
- Thống kê chính xác số lượng mẫu thực tế 100% (tuân thủ Rule 1: Zero Mock).

### Bước 2: Tạo Ultralytics `.cache` nhị phân chuẩn (`train.cache`, `val.cache`)
- Định dạng pickle chuẩn của Ultralytics `YOLODataset`:
  - `hash`: mã băm SHA-256 danh sách nhãn.
  - `results`: mảng numpy hoặc danh sách `[im_file, shape, (cls, bboxes, ...)]`.
  - `msgs`: danh sách cảnh báo (nếu có).
  - `version`: phiên bản tương thích Ultralytics YOLOv8 / YOLOv10.

### Bước 3: Tạo các tệp JSON chỉ mục và cấu hình
- `bdd100k_val_cache.json`
- `bdd100k_train_summary_cache.json`
- `bdd100k_catalog.json`
- `bdd100k.yaml`

### Bước 4: Tạo tài liệu `README.md`, `package_inventory.csv` và `SHA256SUMS.txt`
- Trình bày bảng thống kê số lượng 10 lớp thực tế.
- Hướng dẫn tích hợp vào notebook huấn luyện SEED 29 và 43.
- Tính toán băm SHA-256 cho toàn bộ tệp thành phẩm.

### Bước 5: Đóng gói tệp zip bàn giao
- Đóng gói toàn bộ vào thư mục và tệp `h:\My Drive\KLTN-ADAS\Data\kltn-adas-bdd100k-metadata-cache.zip`.
- Đồng bộ vào workspace theo đúng quy chuẩn phân chia.
