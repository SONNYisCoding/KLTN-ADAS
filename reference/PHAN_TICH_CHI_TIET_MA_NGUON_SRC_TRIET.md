# Báo cáo Kỹ thuật: Phân tích & Giảng giải Chi tiết Toàn bộ Cấu trúc Mã nguồn `Phân chia/Triết/src` (Package `adas_baselines`)

> **Tài liệu tham chiếu chuyên sâu**: Giải mã chi tiết kiến trúc phần mềm, nguyên lý thiết kế hướng hợp đồng (Contract-driven Development), ý nghĩa toán học/kỹ thuật và chức năng của $100\%$ các tệp mã nguồn trong thư mục `src/adas_baselines` của phân hệ Object Detection & Tracking (Triết) trong Đồ án KLTN-ADAS.

---

## 📑 MỤC LỤC
1. [Tổng quan Kiến trúc Gói Mã nguồn `adas_baselines`](#1-tổng-quan-kiến-trúc-gói-mã-nguồn-adas_baselines)
2. [Khối 1: Giao diện Hợp đồng Dữ liệu & Vòng đời Hệ thống (Core Architecture)](#2-khối-1-giao-diện-hợp-đồng-dữ-liệu--vòng-đời-hệ-thống-core-architecture)
   - [2.1. `contracts.py` — Hợp đồng Dữ liệu Chuẩn hóa v1.0](#21-contractspy--hợp-đồng-dữ-liệu-chuẩn-hóa-v10)
   - [2.2. `adapters.py` — Lớp Cơ sở Trừu tượng Quản lý Vòng đời `BaseAdapter`](#22-adapterspy--lớp-cơ-sở-trừu-tượng-quản-lý-vòng-đời-baseadapter)
   - [2.3. `pipeline.py` — Bộ Tích hợp Đa nhiệm `IntegratedPipeline`](#23-pipelinepy--bộ-tích-hợp-đa-nhiệm-integratedpipeline)
3. [Khối 2: Phân hệ Chuyên sâu của Triết — Detection & Tracking (`detection/`)](#3-khối-2-phân-hệ-chuyên-sâu-của-triết--detection--tracking-detection)
   - [3.1. `detection/config.py` — Bộ Xác thực Cấu hình Thực nghiệm Khóa](#31-detectionconfigpy--bộ-xác-thực-cấu-hình-thực-nghiệm-khóa)
   - [3.2. `detection/bdd100k.py` — Bộ Xử lý Dữ liệu BDD100K 10 Classes & Chống Rò rỉ](#32-detectionbdd100kpy--bộ-xử-lý-dữ-liệu-bdd100k-10-classes--chống-rò-rỉ)
   - [3.3. `detection/external.py` — Adapter Bọc Ultralytics YOLOv10 & ByteTrack](#33-detectionexternalpy--adapter-bọc-ultralytics-yolov10--bytetrack)
4. [Khối 3: Hệ thống Đo lường & Xuất Artifacts Nghiệm thu](#4-khối-3-hệ-thống-đo-lường--xuất-artifacts-nghiệm-thu)
   - [4.1. `metrics.py` — Trình Tính toán Độ đo & Thống kê Thời gian thực](#41-metricspy--trình-tính-toán-độ-đo--thống-kê-thời-gian-thực)
   - [4.2. `artifacts.py` — Trình Xuất Dữ liệu Nghiệm thu Chuẩn hóa](#42-artifactspy--trình-xuất-dữ-liệu-nghiệm-thu-chuẩn-hóa)
   - [4.3. `manifests.py`, `cli.py` & `notebook_smoke.py` — Bộ Công cụ Tiện ích & Kiểm thử](#43-manifestspy-clipy--notebook_smokepy--bộ-công-cụ-tiện-ích--kiểm-thử)
5. [Khối 4: Các Phân hệ Phối hợp Đồng đội (`lane/` & `depth/`)](#5-khối-4-các-phân-hệ-phối-hợp-đồng-đội-lane--depth)
   - [5.1. Phân hệ Phối hợp của Quân (`lane/`)](#51-phân-hệ-phối-hợp-của-quân-lane)
   - [5.2. Phân hệ Phối hợp của Khang (`depth/`)](#52-phân-hệ-phối-hợp-của-khang-depth)
6. [Bảng Tổng hợp Ma trận Đóng góp của Từng File trong Lộ trình TR-01 ──► TR-12](#6-bảng-tổng-hợp-ma-trận-đóng-góp-của-từng-file-trong-lộ-trình-tr-01-tr-12)

---

## 1. TỔNG QUAN KIẾN TRÚC GÓI MÃ NGUỒN `adas_baselines`

Gói mã nguồn [Phân chia/Triết/src/adas_baselines](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines) được thiết kế theo chuẩn kiến trúc hướng hợp đồng (**Contract-driven Clean Architecture**). Mục tiêu cốt lõi của kiến trúc này là:
1. **Cô lập Phân hệ (Track Isolation)**: Mỗi thành viên (Triết, Quân, Khang) phát triển và thử nghiệm độc lập trên nhánh của mình mà không làm gãy vỡ mã nguồn của nhau.
2. **Khóa Ranh giới Giao diện (Locked Interface Boundary)**: Toàn bộ dữ liệu truyền giữa các module phải tuân theo Hợp đồng dữ liệu `CONTRACT_VERSION = "1.0"` bất biến.
3. **Thuần Python & Tối giản Phụ thuộc (Zero-overhead Core)**: Khối core không phụ thuộc vào các thư viện nặng bên ngoài (chỉ dùng thư viện chuẩn của Python), các thư viện bên thứ 3 (`ultralytics`, `torch`, `cv2`) được bọc gọn gàng trong các adapter ngoại vi (`external.py`).

```
Phân chia/Triết/src/
└── adas_baselines/
    ├── __init__.py               # Điểm nạp giao diện trung tâm của package
    ├── contracts.py              # Định nghĩa các Hợp đồng dữ liệu chuẩn hóa v1.0
    ├── adapters.py               # Lớp cơ sở trừu tượng BaseAdapter quản lý vòng đời mô hình
    ├── pipeline.py               # Lớp tích hợp đa nhiệm IntegratedPipeline & gộp dữ liệu khung hình
    ├── manifests.py              # Xử lý và xác thực tính toàn vẹn của dataset manifests
    ├── metrics.py                # Đo đạc các chỉ số độ trễ, FPS, p95 Latency và VRAM
    ├── artifacts.py              # Trình xuất dữ liệu nghiệm thu chuẩn (JSONL, CSV, JSON)
    ├── cli.py                    # Giao diện dòng lệnh (Command Line Interface) phục vụ đánh giá
    ├── notebook_smoke.py         # Kiểm thử nhanh (Smoke Test) tính tương thích trong Jupyter Notebook
    │
    ├── detection/                # 👉 [PHÂN HỆ TRỌNG TÂM CỦA TRIẾT - OBJECT DETECTION & TRACKING]
    │   ├── __init__.py           # Khai báo các module detection
    │   ├── config.py             # Bộ xác thực cấu hình thực nghiệm khóa (Screening vs Confirmation)
    │   ├── bdd100k.py            # Bộ xử lý dữ liệu BDD100K 10 classes, chuyển đổi nhãn YOLO & chống rò rỉ
    │   └── external.py           # Adapter bọc Ultralytics YOLOv10 & tích hợp ByteTrack chuẩn hóa
    │
    ├── lane/                     # [Phân hệ phối hợp của Quân - Lane Detection]
    │   ├── canny_hough.py        # Baseline thuật toán thị giác cổ điển (Canny + Hough Transform)
    │   ├── culane.py             # Bộ nạp và đánh giá tập dữ liệu CULane
    │   └── external.py           # Adapter bọc mô hình học sâu UFLDv2
    │
    └── depth/                    # [Phân hệ phối hợp của Khang - Depth & TTC]
        ├── kitti.py & carla.py   # Bộ nạp dữ liệu độ sâu KITTI và mô phỏng CARLA
        ├── external.py           # Adapter bọc mô hình Depth Anything V2
        ├── metrics.py            # Các độ đo sai số độ sâu (AbsRel, RMSE, delta < 1.25)
        └── ttc.py                # Thuật toán tính toán Thời gian Va chạm (Time-to-Collision & FCW)
```

---

## 2. KHỐI 1: GIAO DIỆN HỢP ĐỒNG DỮ LIỆU & VÒNG ĐỜI HỆ THỐNG (CORE ARCHITECTURE)

### 2.1. `contracts.py` — Hợp đồng Dữ liệu Chuẩn hóa v1.0 (Versioned Data Contracts)

* **Vị trí**: `src/adas_baselines/contracts.py` (531 dòng code).
* **Bản chất**: Trái tim của toàn bộ dự án. Định nghĩa các kiểu dữ liệu dùng chung bằng `@dataclass(frozen=True, slots=True)` giúp dữ liệu có tính bất biến (Immutable), an toàn với đa luồng và tối ưu hóa bộ nhớ RAM.
* **Các cấu trúc dữ liệu cốt lõi**:
  1. `BBox`: Tọa độ hộp bao 4 điểm $(xmin, ymin, xmax, ymax)$ với hàm kiểm tra tự động:
     - Giá trị tọa độ phải là số thực hữu hạn $\ge 0$.
     - Bắt buộc $xmin < xmax$ và $ymin < ymax$ (loại trừ các hộp bao lỗi/ngược tọa độ).
  2. `Detection`: Đại diện cho 1 đối tượng phát hiện được trên đường phố:
     - `label: str`: Tên lớp vật thể (ví dụ: `"car"`, `"pedestrian"`).
     - `confidence: float`: Điểm tin cậy $0.0 \le \text{conf} \le 1.0$.
     - `bbox: BBox`: Đối tượng hộp bao chuẩn.
     - `track_id: str | None`: Định danh bám vết duy nhất của ByteTrack (ví dụ: `"1"`, `"2"`).
     - `class_id: int | None`: Mã định danh số của lớp ($0 \rightarrow 9$).
  3. `LanePoint`, `LanePolyline`, `LaneEstimate`: Đại diện cho hệ thống vạch kẻ làn đường trái/phải với độ tin cậy.
  4. `DepthArtifact`: Biểu diễn bản đồ độ sâu phục vụ tính toán khoảng cách Metric $Z$.
  5. `RiskAssessment`: Cấp độ nguy hiểm va chạm (`level: "safe" | "warning" | "critical"`), thời gian va chạm `ttc_seconds` và điểm rủi ro `risk_score`.
  6. `Timing`: Độ trễ phân rã từng khâu (`preprocess_ms`, `inference_ms`, `postprocess_ms`, `total_ms`, `fps`, `peak_vram_mb`).
  7. `FrameRecord`: Cấu trúc tổng hợp đầu ra của một khung hình, chứa đầy đủ kết quả của cả 3 phân hệ Lane + Detection + Depth + TTC.
* **Vai trò trong ADAS**: Ngăn chặn hoàn toàn lỗi bất đồng bộ định dạng (Format Mismatch) khi ghép nối 3 phân hệ độc lập vào một Pipeline duy nhất.

---

### 2.2. `adapters.py` — Lớp Cơ sở Trừu tượng Quản lý Vòng đời `BaseAdapter`

* **Vị trí**: `src/adas_baselines/adapters.py` (89 dòng code).
* **Bản chất**: Lớp cha trừu tượng (Abstract Base Class) quản lý vòng đời 4 trạng thái (`"new"` $\rightarrow$ `"loading"` $\rightarrow$ `"loaded"` $\rightarrow$ `"closed"`).
* **Các phương thức chuẩn hóa**:
  - `load()`: Nạp mô hình vào bộ nhớ GPU an toàn. Nếu phát sinh lỗi trong quá trình nạp, tự động kích hoạt `_close()` để dọn sạch VRAM.
  - `predict(frame, frame_id, timestamp_seconds)`: Bắt buộc mô hình trả về đúng kiểu `FrameRecord`.
  - `evaluate(records)`: Tính toán các chỉ số thống kê trên chuỗi frame.
  - `close()`: Đóng mô hình, giải phóng VRAM GPU.
  - Hỗ trợ Context Manager (`with Adapter() as model:`): Tự động dọn dẹp tài nguyên khi khối lệnh kết thúc.
* **Vai trò trong ADAS**: Giúp hệ thống không bao giờ bị rò rỉ bộ nhớ VRAM (Memory Leak) khi chạy liên tục qua hàng nghìn khung hình video dài trên thiết bị nhúng.

---

### 2.3. `pipeline.py` — Bộ Tích hợp Đa nhiệm `IntegratedPipeline`

* **Vị trí**: `src/adas_baselines/pipeline.py` (98 dòng code).
* **Bản chất**: Lớp điều phối luồng thực thi liên hoàn, nạp đồng thời danh sách các adapter độc lập (`[LaneAdapter, DetectionAdapter, DepthAdapter]`) và thực thi suy luận trên từng khung hình video.
* **Hàm cốt lõi `merge_frame_records()`**:
  - Tự động gộp các phát hiện vật thể (`detections`), vạch làn đường (`lanes`), độ sâu (`depth`) và đánh giá rủi ro (`risk`) vào một đối tượng `FrameRecord` thống nhất.
  - Tính tổng thời gian trễ thực tế:
    $$\text{Total Latency} = \sum T_{\text{preprocess}} + \sum T_{\text{inference}} + \sum T_{\text{postprocess}}$$
  - Trích xuất mức chiếm dụng bộ nhớ đồ họa đỉnh lớn nhất ($\text{Peak VRAM} = \max(\text{VRAM}_i)$).
* **Vai trò trong ADAS**: Là bộ khung thực thi cho bước **TR-11 (Full Pipeline Replay)** trên GPU cục bộ RTX 4060, đo đạc thông lượng đầu cuối xem toàn hệ thống có đạt chuẩn thời gian thực $\ge 30\text{ FPS}$ hay không.

---

## 3. KHỐI 2: PHÂN HỆ CHUYÊN SÂU CỦA TRIẾT — DETECTION & TRACKING (`detection/`)

### 3.1. `detection/config.py` — Bộ Xác thực Cấu hình Thực nghiệm Khóa

* **Vị trí**: `src/adas_baselines/detection/config.py` (99 dòng code).
* **Bản chất**: Bộ kiểm thử tự động xác thực các tệp cấu hình `screening.yaml` và `confirmation.yaml` trước khi huấn luyện.
* **Cơ chế Khóa Nghiêm ngặt (Strict Locking)**:
  - Danh mục mô hình hợp lệ: Chỉ chấp nhận 3 biến thể trong `APPROVED_SMALL_CHECKPOINTS = {"YOLOv10n": "yolov10n.pt", "YOLOv10s": "yolov10s.pt", "YOLOv10m": "yolov10m.pt"}`.
  - Cấu hình Pha Sàng lọc (Screening): Bắt buộc `epochs=50`, `patience=10`, `imgsz=640`, `seeds=[17]`.
  - Cấu hình Pha Xác nhận (Confirmation): Bắt buộc `epochs=100`, `patience=15`, `imgsz=640`, `seeds=[17, 29, 43]`.
  - Quy chuẩn kích thước Batch: Bắt buộc `batch * accumulate = effective_batch = 16` đồng nhất trên toàn bộ các mô hình.
* **Vai trò trong ADAS**: Đảm bảo $100\%$ tính trung thực và công bằng khoa học, loại bỏ việc hạ độ phân giải hoặc sửa batch size trái phép giữa các mô hình đối chứng.

---

### 3.2. `detection/bdd100k.py` — Bộ Xử lý Dữ liệu BDD100K 10 Classes & Chống Rò rỉ

* **Vị trí**: `src/adas_baselines/detection/bdd100k.py` (248 dòng code).
* **Bản chất**: Module xử lý nhãn JSON nguyên bản của tập dữ liệu BDD100K sang định dạng chuẩn YOLO `.txt` ($class\_id, x\_center, y\_center, width, height$).
* **Chức năng kỹ thuật**:
  - Cố định thứ tự 10 lớp giao thông ADAS chuẩn:
    `0: pedestrian, 1: rider, 2: car, 3: truck, 4: bus, 5: train, 6: motorcycle, 7: bicycle, 8: traffic light, 9: traffic sign`.
  - Chuyển đổi tọa độ pixel $(x1, y1, x2, y2)$ thành tọa độ tương đối $[0.0, 1.0]$.
  - **Hàm `validate_disjoint_manifests()`**: Kiểm tra chéo loại trừ trùng lặp giữa tập Train ($70.000$ ảnh) và tập Val ($10.000$ ảnh) để **ngăn ngừa $100\%$ rò rỉ dữ liệu (Data Leakage)**.
* **Vai trò trong ADAS**: Cung cấp dữ liệu đầu vào chuẩn xác đến từng pixel, làm sạch các hộp bao lỗi ngoài biên màn hình.

---

### 3.3. `detection/external.py` — Adapter Bọc Ultralytics YOLOv10 & ByteTrack

* **Vị trí**: `src/adas_baselines/detection/external.py` (152 dòng code).
* **Bản chất**: Cầu nối kỹ thuật giữa thư viện `ultralytics` và hệ thống hợp đồng dữ liệu chuẩn `contracts.py`.
* **Hai lớp Adapter chính**:
  1. `UltralyticsDetectorAdapter`:
     - Nạp trọng số `.pt` cục bộ (ngăn chặn tự tải lậu trọng số qua `LocalWeightsError`).
     - Thực thi hàm `model.predict()`, trích xuất tọa độ BBox, confidence, class ID và chuẩn hóa thành các đối tượng `Detection` canonical.
  2. `UltralyticsByteTrackAdapter`:
     - Kích hoạt chế độ bám vết đa đối tượng: `model.track(tracker="bytetrack.yaml", persist=True)`.
     - Duy trì định danh `track_id` qua từng khung hình liên tiếp, làm sạch các ID số thực thành chuỗi ID nguyên vẹn.
* **Vai trò trong ADAS**: Đóng gói toàn bộ khả năng phát hiện vật thể và bám vết đa đối tượng (MOT) của Triết thành một module chuẩn hóa, sẵn sàng tích hợp với một dòng lệnh duy nhất.

---

## 4. KHỐI 3: HỆ THỐNG ĐO LƯỜNG & XUẤT ARTIFACTS NGHIỆM THU

### 4.1. `metrics.py` — Trình Tính toán Độ đo & Thống kê Thời gian thực

* **Vị trí**: `src/adas_baselines/metrics.py` (52 dòng code).
* **Bản chất**: Module toán học phân tích hiệu năng vận hành và an toàn va chạm trên chuỗi khung hình video.
* **Chức năng kỹ thuật**:
  - Tính toán độ trễ trung bình ($\text{Mean Total Latency}$), thông lượng trung bình ($\text{Mean FPS}$) và bộ nhớ đồ họa đỉnh ($\text{Peak VRAM}$).
  - **Hàm `_percentile(values, 0.95)`**: Tính toán **Độ trễ phân vị 95 ($\text{p95 Latency}$)** bằng phương pháp nội suy tuyến tính chính xác, chứng minh $95\%$ khung hình phải xử lý dưới mức giới hạn an toàn.
  - Thống kê phân bố mức độ rủi ro va chạm (`safe`, `warning`, `critical`) và thời gian $TTC$ nhỏ nhất/trung bình.
* **Vai trò trong ADAS**: Cung cấp các con số thực nghiệm định lượng chính xác để lập Bảng so sánh Pareto Trade-off 4 chiều ở bước **TR-08**.

---

### 4.2. `artifacts.py` — Trình Xuất Dữ liệu Nghiệm thu Chuẩn hóa

* **Vị trí**: `src/adas_baselines/artifacts.py` (73 dòng code).
* **Bản chất**: Module chuyên trách ghi toàn bộ kết quả đo đạc ra 3 tệp định dạng chuẩn:
  1. `frames.jsonl`: Lưu trữ chi tiết từng frame dưới dạng JSON Line (tọa độ BBox, nhãn lớp, Track ID, độ sâu, rủi ro va chạm).
  2. `summary.json`: Tệp tóm tắt số liệu tổng hợp (tổng frame, tổng detection, p95 latency, FPS trung bình).
  3. `frames.csv`: Tệp bảng dữ liệu phẳng phục vụ việc vẽ đồ thị và phân tích thống kê trên Excel/Pandas.
* **Vai trò trong ADAS**: Đóng gói các sản phẩm bàn giao (Deliverables) theo chuẩn hợp đồng giao diện, phục vụ công tác nghiệm thu và chuyển giao cho Leader (Quân).

---

### 4.3. `manifests.py`, `cli.py` & `notebook_smoke.py` — Bộ Công cụ Tiện ích & Kiểm thử

* **`manifests.py`** (3.39 KB): Quản lý danh mục các tệp ảnh trong dataset, tính toán mã băm SHA-256 để niêm phong tính toàn vẹn của dữ liệu.
* **`cli.py`** (1.73 KB): Cung cấp giao diện dòng lệnh (Terminal CLI) cho phép chạy đánh giá nhanh qua lệnh:
  `python -m adas_baselines.cli --config configs/detection/screening.yaml`
* **`notebook_smoke.py`** (1.59 KB): Tập hợp các hàm kiểm tra nhanh (Smoke Tests) dùng trong các Jupyter Notebook trên Kaggle để phát hiện sớm lỗi thiếu package hoặc sai đường dẫn trước khi bắt đầu huấn luyện dài giờ.

---

## 5. KHỐI 4: CÁC PHÂN HỆ PHỐI HỢP ĐỒNG ĐỘI (`lane/` & `depth/`)

### 5.1. Phân hệ Phối hợp của Quân (`lane/`)
* **`canny_hough.py`**: Thuật toán phát hiện làn đường cổ điển bằng lọc biên Canny và biến đổi Hough Transform.
* **`culane.py`**: Trình nạp và chấm điểm $\text{F1-score}$ trên tập dữ liệu CULane.
* **`external.py`**: Adapter bọc mô hình học sâu **UFLDv2 (Ultra Fast Structure-aware Lane Detection)**.

### 5.2. Phân hệ Phối hợp của Khang (`depth/`)
* **`kitti.py` & `carla.py`**: Nạp ground-truth độ sâu LiDAR từ KITTI và ảnh mô phỏng CARLA.
* **`external.py`**: Adapter nạp mô hình đơn ảnh **Depth Anything V2**.
* **`ttc.py`**: Thuật toán tính toán vector vận tốc tương đối $\vec{v}_{\text{rel}}$ và thời gian va chạm $TTC = \frac{Z}{v_z}$ để phát tín hiệu cảnh báo đâm va (FCW).
* **`metrics.py`**: Tính sai số đo khoảng cách ($\text{AbsRel}$, $\text{RMSE}$).

---

## 6. BẢNG TỔNG HỢP MA TRẬN ĐÓNG GÓP CỦA TỪNG FILE TRONG LỘ TRÌNH TR-01 ──► TR-12

| Tệp Mã nguồn | Đơn vị Phụ trách | Chức năng Chính | Vị trí Đóng góp trong Lộ trình TR-01 ──► TR-12 |
| :--- | :---: | :--- | :--- |
| **`contracts.py`** | Chung (Triết/Quân/Khang) | Hợp đồng giao diện dữ liệu v1.0 | Xuyên suốt toàn bộ dự án |
| **`adapters.py`** | Chung (Triết/Quân/Khang) | Quản lý vòng đời mô hình (VRAM safe) | TR-04 ──► TR-11 |
| **`pipeline.py`** | Chung (Triết/Quân/Khang) | Tích hợp liên hoàn đa nhiệm | **TR-11 (Full Pipeline Replay)** |
| **`detection/config.py`** | Triết | Khóa tham số Screening/Confirmation | **TR-04, TR-05, TR-06, TR-09** |
| **`detection/bdd100k.py`** | Triết | Xử lý dữ liệu BDD100K 10 classes | **TR-01, TR-02, TR-03** |
| **`detection/external.py`** | Triết | Bọc YOLOv10 & ByteTrack | **TR-07, TR-08, TR-10, TR-11** |
| **`metrics.py`** | Chung | Đo đạc p95 Latency, FPS, TTC | **TR-07, TR-08, TR-11** |
| **`artifacts.py`** | Chung | Xuất file nghiệm thu JSONL/CSV | **TR-07, TR-11, TR-12** |
| **`manifests.py`** | Chung | Xác thực SHA-256 & Manifest | **TR-02, TR-12** |
| **`notebook_smoke.py`** | Chung | Smoke test môi trường Kernel | **TR-04, TR-05, TR-06, TR-07** |

---

## 🎯 KẾT LUẬN
Toàn bộ mã nguồn trong `Phân chia/Triết/src` là một kiến trúc module hóa hoàn chỉnh, đáp ứng đầy đủ các tiêu chuẩn kỹ thuật phần mềm hiện đại và các nguyên tắc nghiên cứu khoa học nghiêm ngặt. Đây là nền tảng vững chắc để thực thi thành công từ khâu tiền xử lý dữ liệu (TR-01), huấn luyện sàng lọc (TR-04 ──► TR-06), đánh giá Pareto (TR-07, TR-08) đến bước tích hợp toàn diện trên máy trạm cục bộ (TR-11).
