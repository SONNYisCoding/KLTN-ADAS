# BÁO CÁO PHÂN TÍCH KỸ THUẬT VÀ ĐÁNH GIÁ NỘI DUNG 2 GÓI NẠP DỮ LIỆU KAGGLE (NHÁNH TRIẾT)

> **Thời điểm cập nhật**: 17/09/2026  
> **Tác giả**: Antigravity Assistant & Nguyễn Minh Triết  
> **Phạm vi áp dụng**: Nhánh Object Detection & Tracking (Nhiệm vụ `TR-01` $\rightarrow$ `TR-12`).  
> **Mục tiêu**: Phân tích chi tiết cấu trúc 2 gói dữ liệu zip (`01_TRIET_KAGGLE.zip` và `00_SHARED_INTEGRATION.zip`), giải đáp các thắc mắc về tệp phi dữ liệu, cơ chế nạp dữ liệu PyTorch/YOLOv10, quyền thực thi trên Kaggle, và khẳng định Lựa chọn 2 (Flat `canonical.zip` Direct Upload) là quy trình nạp dữ liệu chuẩn mực và tối ưu nhất cho hệ thống KLTN-ADAS.

---

## 📋 1. TỔNG QUAN VÀ CẤU TRÚC CHI TIẾT 2 GÓI NẠP DỮ LIỆU

Hệ thống KLTN-ADAS phân chia dữ liệu thành các gói nạp staging độc lập. Đối với nhánh nghiên cứu của Triết, hai gói dữ liệu cần thiết bao gồm:

### 1.1 Gói `01_TRIET_KAGGLE.zip` (4.36 GiB - 159,728 files)
* **Mục đích**: Chứa toàn bộ tập dữ liệu gốc `BDD100K` phục vụ huấn luyện và đánh giá mô hình Object Detection YOLOv10.
* **Cấu trúc nội dung**:
  ```text
  01_TRIET_KAGGLE/
  ├── canonical/
  │   └── BDD100K/
  │       ├── images/       <-- 69,863 ảnh train + 10,000 ảnh val
  │       └── labels/       <-- Nhãn chuẩn định dạng BDD100K JSON / YOLO txt
  ├── SHA256SUMS.txt        <-- Bảng mã băm SHA-256 kiểm định toàn vẹn
  ├── verify_data.py        <-- Script tự động kiểm tra checksum & số lượng file
  ├── prepare_member_view.py<-- Script tạo liên kết / cấu trúc dữ liệu thành viên
  └── README.md             <-- Tài liệu hướng dẫn phân công & quy chuẩn gói
  ```

### 1.2 Gói `00_SHARED_INTEGRATION.zip` (4.96 GiB - 6,607 files)
* **Mục đích**: Chứa dữ liệu tích hợp dùng chung giữa 3 thành viên (`KITTI Tracking`, `Integration manifests`) phục vụ thuật toán bám vết ByteTrack và Replay Full Pipeline.
* **Cấu trúc nội dung**:
  ```text
  00_SHARED_INTEGRATION/
  ├── canonical/
  │   ├── KITTI/
  │   │   └── Tracking/     <-- Dữ liệu chuỗi khung hình & nhãn bám vết KITTI
  │   └── Integration/
  │       └── manifests/    <-- File cấu hình kịch bản thử nghiệm Full Pipeline
  ├── SHA256SUMS.txt        <-- Mã băm kiểm định tính toàn vẹn
  ├── verify_data.py        <-- Script kiểm tra checksum
  └── README.md             <-- Tài liệu mô tả quy chuẩn tích hợp
  ```

---

## 🔍 2. GIẢI ĐÁP & NHẬN ĐỊNH KỸ THUẬT CHO 4 CÂU HỎI CỐT LÕI

### ❓ Câu hỏi 1: Vì sao 2 gói nạp này lại chứa nhiều loại file khác (script, config, txt) ngoài dữ liệu ảnh/nhãn?
**Nhận định kỹ thuật**:
* Hai gói dữ liệu này được thiết kế theo dạng **"Staging Package Độc lập có khả năng Tự kiểm định (Self-verifiable Staging Package)"**.
* Khi chia sẻ dữ liệu giữa các máy tính hoặc giữa các thành viên (Triết, Quân, Khang), việc đính kèm `SHA256SUMS.txt` và `verify_data.py` giúp người nhận có thể kiểm tra xem quá trình truyền tải có bị mất file, hỏng file hoặc sụt giảm dung lượng hay không.
* Các tệp `README.md` và `prepare_member_view.py` đóng vai trò là tài liệu và công cụ tự động tạo liên kết cấu trúc `canonical/` chuẩn cho dự án.

---

### ❓ Câu hỏi 2: Các file phi dữ liệu (script, txt, md) nằm chung với Dataset có làm ảnh hưởng đến chất lượng huấn luyện mô hình không?
**Nhận định kỹ thuật: HOÀN TOÀN KHÔNG ẢNH HƯỞNG GÌ.**

* **Cơ chế nạp dữ liệu (DataLoader Mechanic)**:
  * Khi huấn luyện YOLOv10 (Ultralytics / PyTorch), bộ nạp dữ liệu `DataLoader` được điều khiển bởi file cấu hình YAML (ví dụ `bdd100k.yaml`).
  * `DataLoader` chỉ truy cập trực tiếp vào các thư mục ảnh được chỉ định (như `canonical/BDD100K/images/train`) và lọc chính xác các file có đuôi mở rộng hình ảnh (`.jpg`, `.png`) cùng file nhãn `.txt` / `.json` tương ứng.
  * Các file script (`verify_data.py`), file văn bản (`SHA256SUMS.txt`, `README.md`), hay các thư mục khác (`KITTI/`, `Integration/`) nằm ở thư mục cha hoặc thư mục song song **sẽ bị DataLoader bỏ qua 100% (Ignored)**.
  * Do đó, sự xuất hiện của các file này không làm ảnh hưởng đến weights, loss function, độ chính xác mAP, hay chất lượng mô hình dù chỉ 0.0001%.

---

### ❓ Câu hỏi 3: Các file script, cấu hình hoặc tools có chạy được khi nằm trong Dataset trên Kaggle không?
**Nhận định kỹ thuật: CÓ THỂ CHẠY ĐƯỢC, NHƯNG BỊ HẠN CHẾ QUYỀN GHI (READ-ONLY).**

* **Đặc tính hạ tầng Kaggle**:
  * Mọi Dataset được mount vào Kaggle Notebook đều nằm tại đường dẫn `/kaggle/input/<dataset-name>/`.
  * Đường dẫn `/kaggle/input/` là môi trường **Chỉ đọc (Read-Only File System)**.
* **Hệ quả thực thi**:
  1. **Thực thi lệnh đọc (Read & Execute)**: Bạn hoàn toàn có thể chạy script Python nằm trong Dataset. Ví dụ: `!python /kaggle/input/kltn-adas-merged-data/verify_data.py`.
  2. **Thao tác ghi (Write Operations)**: Nếu file script đó cố tình tạo file log, ghi checkpoint, hoặc tạo symlink *ngay tại thư mục chứa nó* (trong `/kaggle/input/`), Kaggle sẽ báo lỗi `Read-only file system`.
* **Giải pháp chuẩn**: Script chỉ nên đóng vai trò đọc dữ liệu từ `/kaggle/input/` và phải ghi toàn bộ kết quả đầu ra (output, checkpoints, logs) vào thư mục làm việc `/kaggle/working` (nơi có quyền Ghi).

---

### ❓ Câu hỏi 4: Đánh giá tính tối ưu vượt trội của Quy trình Chuẩn hóa Lựa chọn 2 (Flat Canonical Zip Upload)?

#### A. Phân tích điểm yếu của các phương án khác:
* **Phương án `gdown` Google Drive**: Rất dễ bị ngắt kết nối do dính lỗi `429 Quota Exceeded` của Google Drive với file > 4GB; tốn GPU/CPU quota Kaggle để giải nén mỗi lần Commit.
* **Phương án Symlink sửa lỗi lồng tầng**: Chỉ là một giải pháp tình thế tạm thời (patch), làm đoạn mã khởi động Cell 1 bị rườm rà và không thể hiện đúng tính chuyên nghiệp của dự án.

#### B. Phân tích ưu thế tuyệt đối của Lựa chọn 2 (Flat Canonical Zip):
1. **Kiến trúc Sạch (Clean Architecture)**: Tạo 1 thư mục `canonical` phẳng duy nhất chứa 3 thư mục `BDD100K`, `KITTI`, `Integration` trước khi nén thành `canonical.zip`.
2. **Loại bỏ 100% rủi ro**: Upload trực tiếp lên Kaggle Datasets từ đĩa local, không phụ thuộc Google Drive, server Kaggle tự giải nén ngầm.
3. **Mã nguồn đơn giản tối đa**: Cell 1 của Notebook B chỉ cần 1 dòng lệnh thiết lập:
   `ADAS_DATA_ROOT = "/kaggle/input/kltn-adas-merged-data"`
4. **Khả năng mở rộng tuyệt vời cho MultiTask SOTA**:
   * Khi tích hợp các phần dữ liệu của Khang (`03_KHANG_DEPTH_TTC`) và Quân (`02_QUAN_CULANE`), chỉ cần dùng tính năng **New Version** của Kaggle để upload thêm folder `CULane` và `NYUv2_TTC`.
   * Toàn bộ dữ liệu 3 thành viên sẽ nằm ngay ngắn, phẳng hoàn toàn bên dưới `/kaggle/input/kltn-adas-merged-data/canonical/`.

---

## 🛠️ 3. QUY TẮC NẠP DỮ LIỆU CHUẨN LỰA CHỌN 2 (BƯỚC VÀO THỰC THI)

### Quy trình 3 bước thực hiện:

1. **Bước 1 (Chuẩn hóa & Nén nạp Local)**:
   * Tạo 1 folder làm việc tạm tên `canonical` trên đĩa local.
   * Chép 3 thư mục: `BDD100K`, `KITTI`, `Integration` vào trong `canonical/`.
   * Bôi đen chọn cả 3 thư mục con (`BDD100K`, `KITTI`, `Integration`) $\rightarrow$ Nhấp chuột phải chọn **Compress to ZIP** $\rightarrow$ Đặt tên file nén là **`canonical.zip`**. *(Lưu ý: Không nén trực tiếp thư mục mẹ `canonical` để tránh lỗi Kaggle tạo thêm 1 tầng thư mục `canonical` trùng tên).*

2. **Bước 2 (Upload Kaggle Dataset)**:
   * Vào Kaggle $\rightarrow$ Create New Dataset $\rightarrow$ Upload **`canonical.zip`**.
   * Đặt tên Dataset: **`kltn-adas-merged-data`** (Chế độ Private).

3. **Bước 3 (Thực thi Notebook B)**:
   * Gán Dataset `kltn-adas-merged-data` vào Notebook B.
   * Thiết lập `ADAS_DATA_ROOT = "/kaggle/input/datasets/sonnyiscoding/kltn-adas-merged-data"` (hoặc dùng chuỗi Fallback Chain 3 cấp) và tiến hành huấn luyện.

---

## 📌 4. KẾT LUẬN

1. Các file phi dữ liệu trong 2 gói zip hoàn toàn **không ảnh hưởng** đến chất lượng huấn luyện mô hình.
2. Quy trình **Lựa chọn 2 (Flat `canonical.zip` Upload)** là chuẩn mực cao nhất về mặt kiến trúc, giúp hệ thống vận hành mượt mà, dễ báo cáo, bảo trì và sẵn sàng mở rộng cho bài toán MultiTask SOTA sau này.
3. Quy chuẩn này đảm bảo tuân thủ 100% định hướng Baseline gốc của dự án KLTN-ADAS.
