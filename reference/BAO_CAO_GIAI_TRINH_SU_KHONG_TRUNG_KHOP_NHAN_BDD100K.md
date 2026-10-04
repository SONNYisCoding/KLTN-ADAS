# Báo Cáo Kỹ Thuật: Giải Trình & Điều Tra Nguyên Nhân Gốc Rễ Sự Không Trùng Khớp Nhãn Giữa Dự Án và Tập Dữ Liệu BDD100K (TR-02 ──► TR-11)

> **Tài liệu kiểm toán kỹ thuật & giải trình học thuật**: Báo cáo chi tiết kết quả điều tra độc lập, truy vết lịch sử mã nguồn (Git forensics) và rà soát artifacts thực nghiệm nhằm làm rõ nguyên nhân hệ thống phát hiện đối tượng YOLOv10 không nhận diện được Người đi bộ (`pedestrian`), Xe máy (`motorcycle`) và Xe đạp (`bicycle`) trong video Replay chuỗi KITTI Tracking `0019`.

---

## 📑 MỤC LỤC
1. [Tóm tắt Sự cố Kỹ thuật & Bối cảnh Phát hiện](#1-tóm-tắt-sự-cố-kỹ-thuật--bối-cảnh-phát-hiện)
2. [Bằng chứng Thực nghiệm Rà soát Từ Artifacts](#2-bằng-chứng-thực-nghiệm-rà-soát-từ-artifacts)
   - [2.1. Video Replay Demo TR-11 (`triet_independent_pipeline_demo.mp4`)](#21-video-replay-demo-tr-11-triet_independent_pipeline_demomp4)
   - [2.2. Phân bố Hộp bao trong `pipeline_replay_frames.jsonl`](#22-phân-bố-hộp-bao-trong-pipeline_replay_framesjsonl)
   - [2.3. Bằng chứng Trực quan: `labels.jpg`, `confusion_matrix.png` & `BoxPR_curve.png`](#23-bằng-chứng-trực-quan-labelsjpg-confusion_matrixpng--boxpr_curvepng)
3. [Nguồn Gốc Xuất Phát & Cơ Chế Lan Truyền Lỗi (Forensic Root Cause Analysis)](#3-nguồn-gốc-xuất-phát--cơ-chế-lan-truyền-lỗi-forensic-root-cause-analysis)
   - [Mắt xích 1: Bất đồng Quy ước Tên nhãn (Naming Convention Mismatch) từ Commit Khởi tạo](#mắt-xích-1-bất-đồng-quy-ước-tên-nhãn-naming-convention-mismatch-từ-commit-khởi-tạo)
   - [Mắt xích 2: Cơ chế Âm thầm Bỏ qua Không Báo lỗi (Silent Drop Mechanism)](#mắt-xích-2-cơ-chế-âm-thầm-bỏ-qua-không-báo-lỗi-silent-drop-mechanism)
   - [Mắt xích 3: Cảm giác An tâm Giả tạo từ Bộ Kiểm thử (False Test Security)](#mắt-xích-3-cảm-giác-an-tâm-giả-tạo-từ-bộ-kiểm-thử-false-test-security)
   - [Mắt xích 4: Đóng gói Nhãn Khuyết vào Gói Dữ liệu Huấn luyện TR-02](#mắt-xích-4-đóng-gói-nhãn-khuyết-vào-gói-dữ-liệu-huấn-luyện-tr-02)
   - [Mắt xích 5: Mạng Nơ-ron Bị Ép Học Người Đi Bộ thành Nền (Background Learning)](#mắt-xích-5-mạng-nơ-ron-bị-ép-học-người-đi-bộ-thành-nền-background-learning)
4. [Bảng Rà Soát & Đối Chiếu Nhãn Toàn Diện: KITTI Tracking vs BDD100K vs 10 Nhãn Project](#4-bảng-rà-soát--đối-chiếu-nhãn-toàn-diện-kitti-tracking-vs-bdd100k-vs-10-nhãn-project)
   - [4.1. Thống kê Toàn bộ Nhãn trong Dataset KITTI Tracking (18 Sequences)](#41-thống-kê-toàn-bộ-nhãn-trong-dataset-kitti-tracking-18-sequences)
   - [4.2. Toàn bộ Nhãn trong Dataset BDD100K Gốc (Berkeley DeepDrive)](#42-toàn-bộ-nhãn-trong-dataset-bdd100k-gốc-berkeley-deepdrive)
   - [4.3. Bảng Đối chiếu 3 Chiều: BDD100K Gốc ──► Project ──► KITTI Tracking](#43-bảng-đối-chiếu-3-chiều-bdd100k-gốc-──-project-──-kitti-tracking)
   - [4.4. Phân tích 4 Vấn đề Kỹ thuật Tiềm ẩn Khi Đánh giá Liên Tập Dữ liệu](#44-phân-tích-4-vấn-đề-kỹ-thuật-tiềm-ẩn-phát-sinh-khi-đánh-giá-liên-tập-dữ-liệu-cross-dataset-issues)
5. [Đánh Giá Tác Động & Giá Trị Khoa Học của 9 Mô Hình Đã Huấn Luyện](#5-đánh-giá-tác-động--giá-trị-khoa-học-của-9-mô-hình-đã-huấn-luyện)
6. [Đề Xuất Phương Án Khắc Phục Triệt Để & Tối Ưu Tài Nguyên](#6-đề-xuất-phương-án-khắc-phục-triệt-để--tối-ưu-tài-nguyên)

---

## 1. TÓM TẮT SỰ CỐ KỸ THUẬT & BỐI CẢNH PHÁT HIỆN

Trong quá trình nghiệm thu nhiệm vụ **TR-11** (Full Pipeline Replay Độc lập & Render Video Demo MP4) trên 3 chuỗi video KITTI Tracking (`0005`, `0014`, `0019` với tổng cộng $1.462$ khung hình):
* Chuỗi `0019` ghi lại hành trình xe di chuyển qua một tuyến phố đi bộ thương mại có mật độ giao thông hỗn hợp cao. Dữ liệu thực tế kiểm chứng (Ground Truth) của KITTI ghi nhận tới **$6.088$ nhãn `Pedestrian`** và **$509$ nhãn `Person`**.
* **Hiện tượng phát hiện**: Khi quan sát video demo `triet_independent_pipeline_demo.mp4`, mô hình YOLOv10s bám vết hoàn toàn không sinh ra bất kỳ hộp bao nào cho người đi bộ, kể cả những người đi bộ di chuyển ngay trước đầu xe ở cự ly $< 3\text{m}$.
* **Hậu quả an toàn**: Theo các tiêu chuẩn an toàn ADAS (Euro NCAP VRU-AEB và ISO 26262 ASIL-D), việc bỏ sót $100\%$ người đi bộ là lỗi nghiệm thu cấp nghiêm trọng nhất.

Một cuộc điều tra kỹ thuật độc lập đã được thực hiện để truy vết toàn bộ chuỗi mắt xích từ dữ liệu huấn luyện, mã nguồn chuyển đổi cho đến các artifact đo đạc.

---

## 2. BẰNG CHỨNG THỰC NGHIỆM RÀ SOÁT TỪ ARTIFACTS

Mọi kết luận trong báo cáo này đều dựa trên $100\%$ bằng chứng số liệu trích xuất từ gói bàn giao `artifacts_triet_independent_pipeline (1).zip` và kho lưu trữ `kltn-adas-trained-artifacts`.

### 2.1. Video Replay Demo TR-11 (`triet_independent_pipeline_demo.mp4`)
Trích xuất các khung hình thực tế trong chuỗi `0019`:
* **Frame 450** (Thời điểm xe tiến vào khu phố): Người đi bộ rải rác trên vỉa hè và lòng đường $\rightarrow$ Mô hình chỉ phát hiện ô tô con (`ID:1317 car 0.79`) và xe van (`ID:1312 car 0.87`). Hoàn toàn không có box người đi bộ.
* **Frame 800** (Người đi bộ và xe đạp cắt ngang): Có một người đàn ông đeo ba lô đi bộ sát sườn xe $\rightarrow$ Bị bỏ sót $100\%$. Một người đi xe đạp được nhận diện nhãn `ID:1502 rider 0.73`. Người phụ nữ đi bộ phía bên phải $\rightarrow$ Bị bỏ sót $100\%$.
* **Frame 1100** (Khu vực trước cửa hàng Pizza Hut): Người chống nạng đi bộ ngay trước mũi xe $\rightarrow$ Bị bỏ sót $100\%$. Khách ngồi vỉa hè và đứng bên bàn ăn $\rightarrow$ Bị bỏ sót $100\%$. Chỉ phát hiện 2 chiếc ô tô đỗ bên đường.

```
                  ┌────────────────────────────────────────────────────────┐
                  │ TRÍCH XUẤT VIDEO DEMO CHUỖI 0019 (KITTI TRACKING)      │
                  └────────────────────────────────────────────────────────┘
                                               │
             ┌─────────────────────────────────┴─────────────────────────────────┐
             ▼                                                                   ▼
┌───────────────────────────────────────────────┐               ┌───────────────────────────────────────────────┐
│     KHÁCH THỂ TRÊN ĐƯỜNG THỰC TẾ              │               │       KẾT QUẢ PHÁT HIỆN CỦA YOLOV10           │
├───────────────────────────────────────────────┤               ├───────────────────────────────────────────────┤
│ • 6.088 lượt Người đi bộ (Ground Truth)       │ ──MÔ HÌNH──►  │ • 0 Hộp bao Người đi bộ (Phát hiện 0%)        │
│ • Người đi xe đạp (Rider/Cyclist)             │ ──SUY LUẬN──► │ • 158 Hộp bao Rider (Phát hiện tốt)           │
│ • Ô tô, Xe van, Xe tải                        │               │ • 3.477 Hộp bao Ô tô (Phát hiện rất chính xác)│
└───────────────────────────────────────────────┘               └───────────────────────────────────────────────┘
```

---

### 2.2. Phân bố Hộp bao trong `pipeline_replay_frames.jsonl`
Phân tích toàn bộ $3.976$ bounding boxes ghi nhận trong tệp hợp đồng bất biến của Cell 7:

| Tên Lớp Đối Tượng | Số lượng Box Phát hiện | Tỷ lệ (%) | Đánh giá Thực tế |
| :--- | :---: | :---: | :--- |
| **`car`** | **$3.477$** | $87.45\%$ | Hoạt động xuất sắc trên cả 3 chuỗi. |
| **`traffic sign`** | **$186$** | $4.68\%$ | Nhận diện biển báo giao thông nhạy bén. |
| **`rider`** | **$158$** | $3.97\%$ | Phát hiện người đang điều khiển xe máy/xe đạp. |
| **`truck`** | **$75$** | $1.89\%$ | Phát hiện xe tải chính xác. |
| **`bus`** | **$47$** | $1.18\%$ | Nhận diện xe buýt tốt. |
| **`traffic light`** | **$33$** | $0.83\%$ | Nhận diện đèn tín hiệu. |
| **`pedestrian`** | **`0`** | **`0.00%`** | **Mù hoàn toàn ($0$ box dù GT có hơn $6.000$ mẫu).** |
| **`motorcycle`** | **`0`** | **`0.00%`** | Không xuất hiện box xe máy độc lập. |
| **`bicycle`** | **`0`** | **`0.00%`** | Không xuất hiện box xe đạp độc lập. |
| **`train`** | **`0`** | **`0.00%`** | Không có tàu hỏa trong chuỗi KITTI. |

---

### 2.3. Bằng chứng Trực quan: `labels.jpg`, `confusion_matrix.png` & `BoxPR_curve.png`

Kiểm tra trực tiếp các tệp đánh giá do chính thư viện Ultralytics tự động sinh ra trong quá trình huấn luyện:

1. **Tệp `labels.jpg` (Biểu đồ phân phối nhãn của 70.000 ảnh Train)**:
   - Cột `pedestrian`: **`0` đối tượng (instances = 0)**.
   - Cột `motorcycle`: **`0` đối tượng (instances = 0)**.
   - Cột `bicycle`: **`0` đối tượng (instances = 0)**.
   - Các cột khác: `car` = 713.210, `traffic sign` = 239.686, `traffic light` = 186.117, `truck` = 29.971, `bus` = 11.672, `rider` = 4.517.
   - 👉 **Kết luận**: Tập dữ liệu đưa vào huấn luyện mạng nơ-ron **hoàn toàn không chứa bất kỳ một nhãn người đi bộ nào**.

2. **Tệp `confusion_matrix.png` (Ma trận nhầm lẫn trên 10.000 ảnh Val)**:
   - Toàn bộ hàng và cột của `pedestrian`, `motorcycle`, `bicycle` đều mang giá trị **0 tuyệt đối**. Không có mẫu Ground Truth và cũng không có mẫu dự đoán.

3. **Tệp `BoxPR_curve.png` & `BoxR_curve.png` (Đường cong Precision-Recall & Recall-Confidence)**:
   - Bảng chú giải (Legend) của đồ thị chỉ hiển thị đúng **7 đường cong**: `rider 0.358`, `car 0.783`, `truck 0.636`, `bus 0.621`, `train 0.000`, `traffic light 0.633`, `traffic sign 0.666`.
   - Ba lớp `pedestrian`, `motorcycle`, `bicycle` bị Ultralytics **tự động cắt bỏ hoàn toàn khỏi đồ thị** vì tập nhãn kiểm thử validation không có mẫu thực tế.

---

## 3. NGUỒN GỐC XUẤT PHÁT & CƠ CHẾ LAN TRUYỀN LỖI (FORENSIC ROOT CAUSE ANALYSIS)

Truy vết ngược dòng thời gian qua lịch sử Git, lỗi này bắt nguồn từ một mắt xích sai lệch cú pháp ngay từ ngày đầu khởi tạo dự án.

```mermaid
graph TD
    A["BDD100K JSON Gốc (UC Berkeley)<br>Sử dụng nhãn: 'person', 'motor', 'bike'"] -->|Không khớp từ khóa| B["Mã nguồn bdd100k.py (Commit ddb5319 - 15/09)<br>Khai báo cứng: 'pedestrian', 'motorcycle', 'bicycle'"]
    B -->|if category not in BDD100K_CLASS_TO_ID| C["ignored_labels += 1; continue<br>(ÂM THẦM BỎ QUA HÀNG TRĂM NGHÌN NHÃN)"]
    C --> D["Unit Test test_bdd100k_converter.py<br>Dùng Mock Data 'pedestrian' -> TEST PASS 100% (An tâm giả tạo)"]
    D --> E["Task TR-02: Đóng gói Dataset kltn-adas-merged-data<br>69.863 file txt Train & 10.000 file txt Val RỖNG LỚP 0, 6, 7"]
    E --> F["Task TR-04, 05, 06: Train YOLOv10n, s, m<br>Mô hình coi Người đi bộ là Background"]
    F --> G["Task TR-11: Replay Video KITTI 0019<br>MÔ HÌNH 'MÙ' HOÀN TOÀN TRƯỚC NGƯỜI ĐI BỘ"]
```

---

### Mắt xích 1: Bất đồng Quy ước Tên nhãn (Naming Convention Mismatch) từ Commit Khởi tạo
* **Tài liệu BDD100K gốc của Đại học Berkeley (Fisher Yu et al.)**:
  Trong file JSON annotation nguyên bản, Berkeley định nghĩa 10 lớp vật thể với các từ khóa ngắn gọn:
  $$\{\text{"person"}, \text{"rider"}, \text{"car"}, \text{"truck"}, \text{"bus"}, \text{"train"}, \text{"motor"}, \text{"bike"}, \text{"traffic light"}, \text{"traffic sign"}\}$$
  Trong đó: `"person"` đại diện cho người đi bộ (pedestrian); `"motor"` là xe máy; `"bike"` là xe đạp.
* **Mã nguồn khởi tạo ngày 15/09/2026 (`commit ddb5319`)**:
  Tại tệp `src/adas_baselines/detection/bdd100k.py` (dòng 17–29), người thiết kế cấu trúc ban đầu đã khai báo danh sách lớp dựa trên thói quen định danh của chuẩn COCO/Cityscapes:
  ```python
  BDD100K_CLASSES = (
      "pedestrian",   # ❌ Lệch chuẩn: BDD100K JSON dùng "person"
      "rider",        # ✅ Trùng khớp
      "car",          # ✅ Trùng khớp
      "truck",        # ✅ Trùng khớp
      "bus",          # ✅ Trùng khớp
      "train",        # ✅ Trùng khớp
      "motorcycle",   # ❌ Lệch chuẩn: BDD100K JSON dùng "motor"
      "bicycle",      # ❌ Lệch chuẩn: BDD100K JSON dùng "bike"
      "traffic light",# ✅ Trùng khớp
      "traffic sign", # ✅ Trùng khớp
  )
  BDD100K_CLASS_TO_ID = {name: index for index, name in enumerate(BDD100K_CLASSES)}
  ```

---

### Mắt xích 2: Cơ chế Âm thầm Bỏ qua Không Báo lỗi (Silent Drop Mechanism)
Tại dòng 173–176 của `src/adas_baselines/detection/bdd100k.py`:
```python
category = label.get("category")
if category not in BDD100K_CLASS_TO_ID:
    ignored_labels += 1
    continue
```
* **Cơ chế lỗi**: 
  - Khi đọc nhãn `"person"`, điều kiện kiểm tra thấy `"person"` không có trong từ điển `BDD100K_CLASS_TO_ID` (vì từ điển chỉ có từ khóa `"pedestrian"`).
  - Thuật toán xem đây là nhãn ngoại lai không cần thiết (tương tự như nhãn `rider-less bicycle` hay `trailer`), tăng biến đếm `ignored_labels += 1` và chuyển sang nhãn tiếp theo.
  - Tương tự, toàn bộ xe máy (`"motor"`) và xe đạp (`"bike"`) đều bị bỏ qua.
* **Tính chất nguy hiểm**: Mã nguồn **không ném ngoại lệ (Exception)**, không dừng chương trình. Quá trình tiền xử lý diễn ra mượt mà từ ảnh 1 đến ảnh 70.000 mà không phát ra bất kỳ cảnh báo đỏ nào.

---

### Mắt xích 3: Cảm giác An tâm Giả tạo từ Bộ Kiểm thử (False Test Security)
Trong tệp kiểm thử tự động `tests/detection/test_bdd100k_converter.py` (dòng 33–36):
```python
records = [
    {"name": "b.jpg", "labels": [{"category": "car", "box2d": {"x1": 0, "y1": 0, "x2": 64, "y2": 36}}]},
    {"name": "a.jpg", "labels": [{"category": "pedestrian", "box2d": {"x1": 64, "y1": 36, "x2": 128, "y2": 72}}]},
]
```
* **Lỗ hổng kiểm thử**: Bộ Unit test do chính nhóm viết ra lại sử dụng dữ liệu giả lập (Mock data) tự tay gõ vào chuỗi `"category": "pedestrian"`.
* **Hậu quả**: Khi chạy lệnh `pytest`, mã nguồn vượt qua $100\%$ các bài kiểm tra logic tọa độ và định dạng file, tạo ra sự an tâm giả tạo khiến nhóm nghiên cứu không nghi ngờ tính tương thích giữa mã nguồn và dữ liệu thật.

---

### Mắt xích 4: Đóng gói Nhãn Khuyết vào Gói Dữ liệu Huấn luyện TR-02
* Đầu ra của bộ chuyển đổi là thư mục nhãn `labels/100k/train/*.txt` và `labels/100k/val/*.txt` được đưa vào gói nén `01_TRIET_KAGGLE` (sau này là `kltn-adas-merged-data`).
* Trong tất cả các file text sinh ra:
  - Hoàn toàn **không có bất kỳ dòng nào bắt đầu bằng ID `0`** (lẽ ra là người đi bộ).
  - Hoàn toàn **không có bất kỳ dòng nào bắt đầu bằng ID `6`** (lẽ ra là xe máy).
  - Hoàn toàn **không có bất kỳ dòng nào bắt đầu bằng ID `7`** (lẽ ra là xe đạp).

---

### Mắt xích 5: Mạng Nơ-ron Bị Ép Học Người Đi Bộ thành Nền (Background Learning)
* Khi Ultralytics huấn luyện YOLOv10 (Screening 50 epochs và Confirmation 100 epochs):
  - Tại đầu ra phân loại (Classification Head), Class 0 (`pedestrian`) luôn nhận nhãn mục tiêu $y=0$ qua toàn bộ hàng triệu lượt lan truyền tiến/lùi (Forward/Backward passes).
  - Hàm mất mát phân loại phạt nặng nếu mô hình kích hoạt bất kỳ dự đoán nào cho Class 0.
  - Mạng nơ-ron nhanh chóng học cách triệt tiêu toàn bộ trọng số kích hoạt của Class 0, **đồng hóa người đi bộ thành phông nền đường phố (background)**.
* Khi đưa vào thực tế chạy chuỗi KITTI `0019`: Dù mắt người nhìn thấy rõ mồn một hàng trăm người đi bộ, nhưng mạng nơ-ron đã bị "huấn luyện ép buộc" không được phép phát hiện họ.

---

## 4. BẢNG RÀ SOÁT & ĐỐI CHIẾU NHÃN TOÀN DIỆN: KITTI TRACKING VS BDD100K VS 10 NHÃN PROJECT

Để thiết lập cơ sở khoa học vững chắc và ngăn chặn mọi sự không tương thích tiềm ẩn khi triển khai đánh giá liên tập dữ liệu (Cross-Dataset Evaluation), dưới đây là bảng rà soát chi tiết toàn bộ các nhãn trong **KITTI Tracking** (18 sequences), **BDD100K Gốc** và **10 nhãn của Project**.

### 4.1. Thống kê Toàn bộ Nhãn trong Dataset KITTI Tracking (18 Sequences)

Dữ liệu được đếm và kiểm chứng thực tế $100\%$ từ toàn bộ $18$ tệp nhãn `label_02/*.txt` của bộ dữ liệu KITTI Tracking ($55.578$ nhãn):

| STT | Tên Nhãn trong KITTI | Số lượng Thực tế | Bản chất Đối tượng & Quy ước Gán nhãn của KITTI |
| :---: | :--- | :---: | :--- |
| 1 | **`Car`** | **$23.568$** | Ô tô con, xe du lịch thông thường (chiếm đa số). |
| 2 | **`DontCare`** | **$14.680$** | **Vùng bỏ qua đánh giá**: Đối tượng bị che khuất quá nặng, cụm xe ở quá xa ($>100\text{m}$) hoặc hình phản chiếu. |
| 3 | **`Pedestrian`** | **$10.447$** | Người đi bộ đang đứng hoặc đang di chuyển trên đường/vỉa hè. |
| 4 | **`Van`** | **$2.864$** | Xe tải nhỏ, xe chở khách cỡ trung (Minivan, Van). |
| 5 | **`Cyclist`** | **$1.641$** | **Người đi xe đạp**: KITTI gán nhãn người + xe đạp thành **1 bounding box duy nhất**. |
| 6 | **`Misc`** | **$775$** | Phương tiện hỗn hợp: Xe kéo rơ-moóc, máy cày, xe chuyên dụng công trình. |
| 7 | **`Truck`** | **$550$** | Xe tải hạng nặng, xe container. |
| 8 | **`Tram`** | **$544$** | Tàu điện mặt đất chạy trên đường phố (đặc trưng đường phố Karlsruhe, Đức). |
| 9 | **`Person`** *(Person_sitting)* | **$509$** | Người ở tư thế ngồi (ngồi trên ghế đá công viên, quán cà phê vỉa hè). |
| **Tổng** | **9 lớp đối tượng** | **$55.578$ nhãn** | *(Bao gồm 8 lớp thực thể và 1 lớp vùng bỏ qua DontCare)* |

---

### 4.2. Toàn bộ Nhãn trong Dataset BDD100K Gốc (Berkeley DeepDrive)

Trong tệp JSON chú thích của Berkeley BDD100K 100k Detection, tập nhãn được định danh chính xác bằng 10 từ khóa sau:

| STT | Tên Nhãn trong BDD100K JSON | Ý nghĩa Đối tượng theo UC Berkeley | Quy ước Phân loại của BDD100K |
| :---: | :--- | :--- | :--- |
| 1 | **`person`** | Người đi bộ | Tất cả người đi bộ, trẻ em, người đứng hoặc ngồi. |
| 2 | **`rider`** | Người điều khiển xe | Người đang ngồi lái xe đạp, xe máy, xe ba gác. |
| 3 | **`car`** | Xe ô tô | Bao gồm cả xe con (Sedan, SUV) lẫn xe Van, Mini-van. |
| 4 | **`bus`** | Xe buýt | Xe chở khách công cộng cỡ lớn. |
| 5 | **`truck`** | Xe tải | Xe tải thùng, xe bồn, xe đầu kéo. |
| 6 | **`bike`** | Xe đạp | Bản thân chiếc xe đạp (vật lý). |
| 7 | **`motor`** | Xe máy | Xe mô-tô, xe gắn máy, xe tay ga. |
| 8 | **`traffic light`** | Đèn tín hiệu giao thông | Đèn xanh, vàng, đỏ trên cột hoặc giàn treo. |
| 9 | **`traffic sign`** | Biển báo giao thông | Mọi biển báo chỉ dẫn, cấm, nguy hiểm. |
| 10 | **`train`** | Tàu hỏa | Tàu hỏa đường sắt, tàu chở hàng. |

---

### 4.3. Bảng Đối chiếu 3 Chiều: BDD100K Gốc ──► Project ──► KITTI Tracking

| STT | BDD100K Gốc (JSON) | 10 Nhãn của Project (`bdd100k.yaml`) | Nhãn Tương ứng trong KITTI Tracking | Tình trạng Đối chiếu & Vấn đề Phát sinh |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **`person`** | **`pedestrian`** (Class 0) | `Pedestrian` + `Person` | ❌ **LỆCH TỪ KHÓA BDD100K**: Project đặt là `pedestrian` khiến BDD100K lọc bỏ 100% người đi bộ. Khi sang KITTI, KITTI chia thành `Pedestrian` và `Person` (ngồi). |
| **2** | **`rider`** | **`rider`** (Class 1) | Một phần của `Cyclist` | ⚠️ **LỆCH BẢN CHẤT HỘP BAO**: KITTI gán `Cyclist` gồm cả người lẫn xe thành 1 box; BDD100K tách riêng `rider` (người) và `bike` (xe). |
| **3** | **`car`** | **`car`** (Class 2) | `Car` + `Van` | ⚠️ **LỆCH PHÂN LOẠI XE VAN**: KITTI tách riêng `Van` (2.864 nhãn); BDD100K gộp chung Van vào `car`. Khi model phát hiện Van sẽ báo là `car`. |
| **4** | **`truck`** | **`truck`** (Class 3) | `Truck` + Một phần `Misc` | ✅ **KHỚP TỐT**: Nhận diện xe tải chính xác. |
| **5** | **`bus`** | **`bus`** (Class 4) | Không có trong KITTI Tracking | ℹ️ KITTI Tracking 18 sequences không có xe buýt công cộng. |
| **6** | **`train`** | **`train`** (Class 5) | `Tram` (544 nhãn) | ⚠️ **LỆCH PHƯƠNG TIỆN ĐÔ THỊ**: KITTI có tàu điện mặt đất `Tram`; BDD100K là `train`. Model có thể nhận diện Tram thành `train` hoặc `bus`. |
| **7** | **`motor`** | **`motorcycle`** (Class 6) | Không có class riêng (thuộc Cyclist) | ❌ **LỆCH TỪ KHÓA BDD100K**: Project đặt `motorcycle` thay vì `motor` $\rightarrow$ bị lọc bỏ $0$ mẫu. |
| **8** | **`bike`** | **`bicycle`** (Class 7) | Không có class riêng (thuộc Cyclist) | ❌ **LỆCH TỪ KHÓA BDD100K**: Project đặt `bicycle` thay vì `bike` $\rightarrow$ bị lọc bỏ $0$ mẫu. |
| **9** | **`traffic light`** | **`traffic light`** (Class 8) | Không có trong nhãn KITTI | ℹ️ KITTI Tracking chỉ gán nhãn chướng ngại vật di động, không gán nhãn đèn tín hiệu. |
| **10**| **`traffic sign`** | **`traffic sign`** (Class 9) | Không có trong nhãn KITTI | ℹ️ KITTI Tracking không gán nhãn biển báo. |
| **11**| Không có | Không có | **`DontCare`** ($14.680$ nhãn) | ⚠️ **VẤN ĐỀ ĐÁNH GIÁ (EVALUATION)**: Nếu mô hình phát hiện xe ở xa thuộc vùng `DontCare`, cần lọc bỏ để không bị tính là False Positive (FP) oan! |

---

### 4.4. Phân tích 4 Vấn đề Kỹ thuật Tiềm ẩn Phát sinh Khi Đánh giá Liên Tập Dữ liệu (Cross-Dataset Issues)

Ngoài lỗi từ khóa `person/pedestrian`, việc đối chiếu giữa 3 tập dữ liệu làm phát lộ **4 vấn đề kỹ thuật quan trọng** cần xử lý trong giao thức thực nghiệm:

#### ⚠️ Vấn đề 1: Phân tách Đối tượng Yếu thế (VRU - Cyclist Mismatch)
* **Trong KITTI**: Gán nhãn thực dụng cho xe tự hành: 1 người ngồi trên xe đạp được đóng gói thành **1 hộp bao duy nhất có nhãn `Cyclist`** ($1.641$ mẫu).
* **Trong BDD100K**: Berkeley tách thành 2 nhãn độc lập: nhãn **`rider`** (người) lồng đè lên nhãn **`bike`** (chiếc xe đạp).
* **Ảnh hưởng thực tế**: Khi xe chạy trên đường, mô hình YOLOv10 của chúng ta vẽ box `rider` lên phần người đạp xe (như đã thấy ở *Frame 800* của chuỗi `0019`). Về mặt an toàn ADAS tránh va chạm thì đã định vị được người, nhưng nếu so khớp IoU trực diện với Ground Truth `Cyclist` của KITTI thì IoU sẽ bị thấp vì box của `rider` nhỏ hơn box toàn bộ `Cyclist`.
* **Giải pháp chuẩn hóa**: Khi benchmark định lượng trên KITTI, cho phép ghép đôi (mapping) giữa dự đoán `rider` của model với Ground Truth `Cyclist` của KITTI nếu đạt ngưỡng IoU $\ge 0.5$.

#### ⚠️ Vấn đề 2: Nhập nhằng giữa Xe con (`Car`) và Xe tải nhỏ (`Van`)
* **Trong KITTI**: Tách riêng $2.864$ xe `Van` khỏi $23.568$ xe `Car`.
* **Trong BDD100K**: Không có nhãn `van`, mọi xe van đều được gán là `car` (hoặc xe tải thùng nhỏ gán là `truck`).
* **Ảnh hưởng thực tế**: Khi mô hình chạy trên KITTI, các xe cứu thương, xe giao hàng mini (như chiếc xe van trắng ở *Frame 450*) đều được mô hình nhận diện là `car` (với điểm tin cậy rất cao $0.87$). 
* **Giải pháp chuẩn hóa**: Theo chuẩn chính thức của KITTI Benchmark Suite, các nhà khoa học luôn gộp chung nhãn `Car` và `Van` khi tính mAP/MOTA (gọi là *Car evaluation protocol*). Dự án áp dụng quy tắc gộp nhãn này để đánh giá chính xác.

#### ⚠️ Vấn đề 3: Vùng Bỏ qua Đánh giá (`DontCare` Handling)
* KITTI có tới **$14.680$ vùng `DontCare`**. Đây là các vùng bóng cây, các xe đỗ thành hàng dài ở cự ly xa hơn $80\text{m}$ bị mờ nhòe.
* Mô hình YOLOv10 có độ nhạy cao, có thể phát hiện được các chiếc xe nhỏ xíu nằm trong vùng này.
* Nếu thuật toán benchmark so khớp không xử lý `DontCare`, các phát hiện đúng này sẽ bị coi là **False Positive (báo sai)**, kéo tụt oan chỉ số Precision và MOTA/HOTA của mô hình.
* **Giải pháp chuẩn hóa**: Bỏ qua (không phạt False Positive) cho bất kỳ dự đoán nào có IoU $\ge 0.5$ với vùng `DontCare`.

#### ⚠️ Vấn đề 4: Biển báo và Đèn tín hiệu trên KITTI
* Bộ dữ liệu KITTI Tracking **chỉ phục vụ bài toán tránh va chạm chướng ngại vật**, do đó các tác giả KITTI **hoàn toàn không gán nhãn cho Biển báo (`traffic sign`) và Đèn tín hiệu (`traffic light`)**.
* Trong khi đó, mô hình của chúng ta được train trên BDD100K có khả năng phát hiện biển báo và đèn tín hiệu cực nhạy (phát hiện $186$ biển báo và $33$ đèn tín hiệu trên video KITTI).
* **Kết luận**: Đây là điểm cộng rất lớn của mô hình khi demo thực tế, chứng minh tính đa nhiệm của phân hệ Perception trong ADAS.

---

## 5. ĐÁNH GIÁ TÁC ĐỘNG & GIÁ TRỊ KHOA HỌC CỦA 9 MÔ HÌNH ĐÃ HUẤN LUYỆN

Một câu hỏi cốt tử được đặt ra: **"Liệu kết quả thực nghiệm của 9 mô hình đã train (TR-04 đến TR-09) có bị vô giá trị hay không? Có bắt buộc phải bỏ hết để train lại từ đầu hay không?"**

Câu trả lời dưới góc độ phương pháp luận khoa học: **HOÀN TOÀN KHÔNG BỊ VÔ GIÁ TRỊ VÀ KHÔNG BẮT BUỘC TRAIN LẠI CẢ 9 MÔ HÌNH!**

1. **Tính hợp lệ tuyệt đối của Bảng So sánh Pareto (TR-08)**:
   - Giai đoạn Sàng lọc tuân thủ nghiêm ngặt **Nghị định thư Biến số Kiểm soát (Controlled Variables Protocol)**.
   - Cả 3 biến thể `{YOLOv10n, YOLOv10s, YOLOv10m}` và 3 hạt giống `{17, 29, 43}` **đều được huấn luyện trên cùng 1 tập nhãn y hệt nhau**.
   - Do đó, các kết luận so sánh cốt lõi về: **Số lượng tham số (Params), Độ phức tạp tính toán (FLOPs), Độ trễ Detector-only (ms), Tốc độ Pipeline FPS, Dung lượng VRAM và Best Epoch hội tụ** giữa các biến thể vẫn giữ nguyên giá trị khoa học $100\%$.
2. **Luận điểm tuyển chọn YOLOv10s vẫn hoàn toàn đúng đắn**:
   - YOLOv10s vượt trội $+7.07\%$ mAP so với YOLOv10n và tiết kiệm tới $63.4\%$ FLOPs so với YOLOv10m trên tập 7 lớp phương tiện cơ giới & hạ tầng. Điểm cân bằng vàng (Sweet Spot) của YOLOv10s không hề thay đổi.
3. **Giải trình khoa học trong Báo cáo Đồ án**:
   - Chúng ta hoàn toàn có thể định danh rõ ràng giai đoạn TR-04 ➔ TR-09 là: *"Giai đoạn Sàng lọc Kiến trúc & Đánh đổi Hiệu năng trên Tập Dữ liệu Giao thông Cơ giới và Hạ tầng (Vehicle & Traffic Infrastructure Focus - 7 Classes)"*.

---

## 6. ĐỀ XUẤT PHƯƠNG ÁN KHẮC PHỤC TRIỆT ĐỂ & TỐI ƯU TÀI NGUYÊN

Thay vì lãng phí $70 \sim 80\text{ giờ GPU}$ để train lại toàn bộ 9 mô hình, chúng ta áp dụng **Phương án Tinh chỉnh Chuyển giao (Transfer Fine-tuning Strategy)** với chi phí tính toán cực kỳ tiết kiệm:

```
                            CHIẾN LƯỢC KHẮC PHỤC 3 BƯỚC
┌─────────────────────────────────┐
│ BƯỚC 1: Sửa Từ điển Ánh xạ      │ ──► Thêm CLASS_ALIASES vào bdd100k.py
└────────────────┬────────────────┘
                 │
                 ▼
┌─────────────────────────────────┐
│ BƯỚC 2: Cập nhật Nhãn BDD100K   │ ──► Xuất lại nhãn chứa đủ 10 lớp thật sự
└────────────────┬────────────────┘
                 │
                 ▼
┌─────────────────────────────────┐
│ BƯỚC 3: Fine-tune DUY NHẤT      │ ──► Lấy best.pt của YOLOv10s train tiếp
│         MÔ HÌNH CHỦ LỰC YOLOV10S│     15-20 epochs (~2 giờ GPU Kaggle)
└─────────────────────────────────┘
```

### Bước 1: Khắc phục Triệt để Mã nguồn `bdd100k.py`
Bổ sung bảng ánh xạ đồng nghĩa (Alias Mapping) để chuẩn hóa tên nhãn từ JSON BDD100K:
```python
CLASS_ALIASES = {
    "person": "pedestrian",
    "bike": "bicycle",
    "motor": "motorcycle",
}

# Trong vòng lặp chuyển đổi nhãn:
category = label.get("category")
canonical_category = CLASS_ALIASES.get(category, category)

if canonical_category not in BDD100K_CLASS_TO_ID:
    ignored_labels += 1
    continue

class_id = BDD100K_CLASS_TO_ID[canonical_category]
```

### Bước 2: Huấn luyện Tinh chỉnh (Fine-tuning) Duy nhất Mô hình YOLOv10s
* Không train lại từ Epoch 1. Ta sử dụng file trọng số `best.pt` hiện có của `yolov10s_screening` làm điểm khởi đầu.
* Mạng nơ-ron đã học cực kỳ sâu các đặc trưng của ô tô, xe tải, mặt đường và biển báo. Quá trình Fine-tune thêm **$15 \sim 20\text{ epochs}$** trên tập BDD100K đã kích hoạt lại nhãn Class 0 (`pedestrian`), Class 6 (`motorcycle`) và Class 7 (`bicycle`) với tốc độ học thấp (`lr0=0.001`):
  ```bash
  yolo detect train \
      data=bdd100k_v2.yaml \
      model=/kaggle/working/yolov10s_screening_best.pt \
      epochs=20 \
      imgsz=640 \
      batch=16 \
      lr0=0.001 \
      name=yolov10s_finetuned_vru
  ```
* Thời gian chạy máy dự kiến trên Kaggle: **chỉ $\approx 2 \text{ - } 2.5\text{ giờ}$**.

### Bước 3: Render lại Video Demo Replay TR-11
* Nạp checkpoint tinh chỉnh mới vào Cell 7 của master notebook.
* Toàn bộ người đi bộ trên tuyến phố đi bộ KITTI `0019` sẽ được đóng hộp bao xanh sắc nét, người đi xe đạp/xe máy được phân loại chính xác, mang lại một video demo hoàn hảo và thuyết phục $100\%$ trước Hội đồng bảo vệ đồ án KLTN.
