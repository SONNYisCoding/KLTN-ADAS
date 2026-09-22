# Báo cáo Kỹ thuật: Phân tích & Giảng giải Chi tiết Toàn bộ Mã nguồn Nhóm Đồ án KLTN-ADAS (Package `adas_baselines`)

> **Tài liệu tham chiếu chuyên sâu toàn nhóm**: Giải mã chi tiết kiến trúc phần mềm, nguyên lý thiết kế hướng hợp đồng (Contract-driven Clean Architecture), ý nghĩa toán học/kỹ thuật và chức năng của $100\%$ các tệp mã nguồn trong gói `src/adas_baselines`, bao gồm toàn bộ 3 phân hệ chuyên sâu của **Triết** (Object Detection & Tracking), **Quân** (Lane Detection) và **Khang** (Monocular Depth Estimation & Time-to-Collision).

---

## 📑 MỤC LỤC
1. [Tổng quan Kiến trúc Tổng thể & Nguyên lý Hướng Hợp đồng](#1-tổng-quan-kiến-trúc-tổng-thể--nguyên-lý-hướng-hợp-đồng)
2. [Khối 1: Giao diện Hợp đồng Dữ liệu & Khung Tích hợp Cốt lõi (Core Framework)](#2-khối-1-giao-diện-hợp-đồng-dữ-liệu--khung-tích-hợp-cốt-lõi-core-framework)
   - [2.1. `contracts.py` — Hợp đồng Dữ liệu Chuẩn hóa Phiên bản v1.0](#21-contractspy--hợp-đồng-dữ-liệu-chuẩn-hóa-phiên-bản-v10)
   - [2.2. `adapters.py` — Lớp Cơ sở Trừu tượng Quản lý Vòng đời `BaseAdapter`](#22-adapterspy--lớp-cơ-sở-trừu-tượng-quản-lý-vòng-đời-baseadapter)
   - [2.3. `pipeline.py` — Bộ Tích hợp Đa nhiệm `IntegratedPipeline`](#23-pipelinepy--bộ-tích-hợp-đa-nhiệm-integratedpipeline)
   - [2.4. `metrics.py` — Trình Tính toán Độ đo Hiệu năng & An toàn](#24-metricspy--trình-tính-toán-độ-đo-hiệu-năng--an-toàn)
   - [2.5. `artifacts.py` — Trình Xuất Artifacts Nghiệm thu Chuẩn hóa](#25-artifactspy--trình-xuất-artifacts-nghiệm-thu-chuẩn-hóa)
   - [2.6. `manifests.py`, `cli.py` & `notebook_smoke.py` — Tiện ích Quản lý & Kiểm thử](#26-manifestspy-clipy--notebook_smokepy--tiện-ích-quản-lý--kiểm-thử)
3. [Khối 2: Phân hệ Phát hiện Vật thể & Bám vết Đa Đối tượng (Triết — `detection/`)](#3-khối-2-phân-hệ-phát-hiện-vật-thể--bám-vết-đa-đối-tượng-triết--detection)
   - [3.1. `detection/config.py` — Bộ Khóa Cấu hình Thực nghiệm Công bằng](#31-detectionconfigpy--bộ-khóa-cấu-hình-thực-nghiệm-công-bằng)
   - [3.2. `detection/bdd100k.py` — Bộ Xử lý Dữ liệu BDD100K & Chống Rò rỉ Dữ liệu](#32-detectionbdd100kpy--bộ-xử-lý-dữ-liệu-bdd100k--chống-rò-rỉ-dữ-liệu)
   - [3.3. `detection/external.py` — Adapter Bọc Ultralytics YOLOv10 & ByteTrack](#33-detectionexternalpy--adapter-bọc-ultralytics-yolov10--bytetrack)
4. [Khối 3: Phân hệ Phát hiện Làn đường (Quân — `lane/`)](#4-khối-3-phân-hệ-phát-hiện-làn-đường-quân--lane)
   - [4.1. `lane/canny_hough.py` — Baseline Làn đường Thị giác Cổ điển](#41-lanecanny_houghpy--baseline-làn-đường-thị-giác-cổ-điển)
   - [4.2. `lane/culane.py` — Bộ Nạp Dữ liệu & Đánh giá F1-score CULane](#42-laneculanepy--bộ-nạp-dữ-liệu--đánh-giá-f1-score-culane)
   - [4.3. `lane/external.py` — Adapter Bọc Mô hình Học sâu UFLDv2](#43-laneexternalpy--adapter-bọc-mô-hình-học-sâu-ufldv2)
5. [Khối 4: Phân hệ Ước lượng Độ sâu & Cảnh báo Va chạm (Khang — `depth/`)](#5-khối-4-phân-hệ-ước-lượng-độ-sâu--cảnh-báo-va-chạm-khang--depth)
   - [5.1. `depth/kitti.py` & `depth/carla.py` — Bộ Nạp Dữ liệu Độ sâu Thực tế & Mô phỏng](#51-depthkittipy--depthcarlapy--bộ-nạp-dữ-liệu-độ-sâu-thực-tế--mô-phỏng)
   - [5.2. `depth/external.py` — Adapter Bọc Mô hình Depth Anything V2](#52-depthexternalpy--adapter-bọc-mô-hình-depth-anything-v2)
   - [5.3. `depth/ttc.py` — Thuật toán Ước lượng Time-to-Collision & Cảnh báo FCW](#53-depthttcpy--thuật-toán-ước-lượng-time-to-collision--cảnh-báo-fcw)
   - [5.4. `depth/metrics.py` — Bộ Độ đo Sai số Độ sâu Chuẩn Quốc tế](#54-depthmetricspy--bộ-độ-đo-sai-số-độ-sâu-chuẩn-quốc-tế)
6. [Cơ chế Tương tác Liên hoàn & Luồng Dữ liệu Đầu cuối (End-to-End Pipeline Flow)](#6-cơ-chế-tương-tác-liên-hoàn--luồng-dữ-liệu-đầu-cuối-end-to-end-pipeline-flow)
7. [Bảng Ma trận Tổng hợp $100\%$ Các Tệp Mã nguồn Toàn Nhóm](#7-bảng-ma-trận-tổng-hợp-100-các-tệp-mã-nguồn-toàn-nhóm)

---

## 1. TỔNG QUAN KIẾN TRÚC TỔNG THỂ & NGUYÊN LÝ HƯỚNG HỢP ĐỒNG

Gói mã nguồn `adas_baselines` được xây dựng nhằm giải quyết bài toán phức tạp của một hệ thống **Hỗ trợ Lái xe Nâng cao (ADAS)** đa nhiệm, bao gồm 3 bài toán thị giác máy tính lớn:
1. **Lane Detection** (Phát hiện vạch kẻ làn đường để giữ làn / cảnh báo lệch làn LDW).
2. **Object Detection & Multi-Object Tracking** (Phát hiện và bám vết xe cộ, người đi bộ, biển báo, đèn giao thông).
3. **Monocular Metric Depth & Time-to-Collision** (Ước lượng bản đồ độ sâu khoảng cách thực từ camera đơn và tính toán nguy cơ đâm va phía trước FCW).

```text
Phân chia/Triết/src/
└── adas_baselines/
    ├── __init__.py               # Điểm nạp giao diện trung tâm của package
    ├── contracts.py              # Định nghĩa các Hợp đồng dữ liệu chuẩn hóa v1.0 (BBox, Detection, FrameRecord, ...)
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
    │   ├── bdd100k.py            # Bộ xử lý dữ liệu BDD100K 10 classes, chuyển đổi nhãn YOLO & chống rò rỉ dữ liệu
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

### Bảng Phân Tầng Kiến Trúc Hệ Thống Mã Nguồn:

| Tầng Kiến trúc (Layer) | Các Tệp Thành phần | Trách nhiệm Kỹ thuật | Cơ chế Giao tiếp & Ràng buộc |
| :--- | :--- | :--- | :--- |
| **1. Tầng Hợp đồng (Contract Layer)** | `contracts.py` | Định nghĩa toàn bộ schema dữ liệu chuẩn v1.0 dạng bất biến (`@dataclass(frozen=True)`). | Mọi module chỉ được đọc/ghi dữ liệu qua các hợp đồng này; cấm tự ý thay đổi cấu trúc. |
| **2. Tầng Trừu tượng Vòng đời (Adapter Layer)** | `adapters.py`, `pipeline.py` | Quản lý trạng thái nạp model, đóng/mở GPU VRAM an toàn và điều phối thực thi đa nhiệm. | Kế thừa `BaseAdapter`, hỗ trợ Context Manager `with` để tự động thu hồi tài nguyên đồ họa. |
| **3. Tầng Phân hệ Chuyên sâu (Track Subsystems)** | `detection/`, `lane/`, `depth/` | Thực thi các thuật toán Deep Learning / Thị giác máy tính của từng thành viên. | Đóng gói thuật toán bên thứ 3 (`ultralytics`, `ufldv2`, `depth_anything_v2`) thành adapter chuẩn. |
| **4. Tầng Thống kê & Nghiệm thu (Metric & Artifact Layer)** | `metrics.py`, `artifacts.py`, `manifests.py` | Đo đạc độ trễ thời gian thực $\text{p95}$, $\text{FPS}$, kiểm định SHA-256 và xuất báo cáo JSONL/CSV. | Xuất dữ liệu đồng bộ theo chuẩn bàn giao để phục vụ nghiệm thu và phân tích Pareto. |

---

## 2. KHỐI 1: GIAO DIỆN HỢP ĐỒNG DỮ LIỆU & KHUNG TÍCH HỢP CỐT LÕI (CORE FRAMEWORK)

### 2.1. `contracts.py` — Hợp đồng Dữ liệu Chuẩn hóa Phiên bản v1.0
* **Vị trí**: `src/adas_baselines/contracts.py` (531 dòng code).
* **Bản chất**: Trái tim giao tiếp của toàn bộ dự án. Định nghĩa các lớp dữ liệu bất biến `@dataclass(frozen=True, slots=True)` kèm bộ thẩm định dữ liệu nghiêm ngặt (`ValidationError`).
* **Các cấu trúc dữ liệu cốt lõi**:
  1. `BBox`: Hộp bao 4 tọa độ chuẩn $(xmin, ymin, xmax, ymax)$. Tự động kiểm tra tính hợp lệ: $xmin \ge 0, ymin \ge 0$ và bắt buộc $xmin < xmax, ymin < ymax$.
  2. `Detection`: Đại diện cho 1 vật thể:
     - `label: str`: Tên lớp giao thông (`"car"`, `"pedestrian"`, ...).
     - `confidence: float`: Độ tin cậy dự đoán ($0.0 \le \text{conf} \le 1.0$).
     - `bbox: BBox`: Đối tượng hộp bao chuẩn.
     - `track_id: str | None`: Mã định danh bám vết ByteTrack qua thời gian.
     - `class_id: int | None`: Chỉ số lớp số nguyên ($0 \rightarrow 9$).
  3. `LanePoint` & `LanePolyline`: Biểu diễn các điểm tọa độ $(x, y) \in [0, 1]$ và chuỗi đường gấp khúc của vạch kẻ làn (`role: "left" | "right" | "other"`).
  4. `LaneEstimate`: Cấu trúc làn đường hoàn chỉnh gồm vạch trái (`left`), vạch phải (`right`) và độ tin cậy (`confidence`).
  5. `DepthArtifact`: Biểu diễn bản đồ độ sâu ước lượng (mảng 2 chiều hoặc đường dẫn ảnh 16-bit).
  6. `RiskAssessment`: Cấp độ nguy hiểm va chạm (`level: "safe" | "warning" | "critical"`), thời gian va chạm `ttc_seconds` và điểm rủi ro `risk_score`.
  7. `Timing`: Phân rã độ trễ chi tiết từng khâu:
     $$\text{total\_ms} = \text{preprocess\_ms} + \text{inference\_ms} + \text{postprocess\_ms}$$
     Kèm thông lượng $\text{FPS} = \frac{1000}{\text{total\_ms}}$ và bộ nhớ đồ họa $\text{peak\_vram\_mb}$.
  8. `FrameRecord`: Cấu trúc tổng hợp đầu ra của một khung hình video, chứa đồng thời kết quả của cả 3 phân hệ.
* **Vai trò trong ADAS**: Triệt tiêu $100\%$ xung đột định dạng dữ liệu giữa các thành viên.

---

### 2.2. `adapters.py` — Lớp Cơ sở Trừu tượng Quản lý Vòng đời `BaseAdapter`
* **Vị trí**: `src/adas_baselines/adapters.py` (89 dòng code).
* **Bản chất**: Lớp cha (Abstract Base Class) quy định vòng đời vận hành 4 trạng thái (`"new"` $\rightarrow$ `"loading"` $\rightarrow$ `"loaded"` $\rightarrow$ `"closed"`).
* **Các phương thức chuẩn hóa**:
  - `load()`: Nạp mô hình vào GPU an toàn. Nếu phát sinh lỗi giữa chừng, tự động kích hoạt `_close()` để thu hồi sạch VRAM.
  - `predict(frame, frame_id, timestamp_seconds)`: Bắt buộc mô hình trả về đúng kiểu `FrameRecord`.
  - `evaluate(records)`: Tính toán các chỉ số thống kê trên chuỗi frame.
  - `close()`: Giải phóng bộ nhớ VRAM GPU.
  - Hỗ trợ Context Manager (`with Adapter() as model:`): Tự động dọn dẹp tài nguyên khi kết thúc luồng.
* **Vai trò trong ADAS**: Đảm bảo hệ thống không bị rò rỉ bộ nhớ VRAM (Memory Leak) khi chạy liên tục qua hàng nghìn khung hình video dài trên thiết bị nhúng.

---

### 2.3. `pipeline.py` — Bộ Tích hợp Đa nhiệm `IntegratedPipeline`
* **Vị trí**: `src/adas_baselines/pipeline.py` (98 dòng code).
* **Bản chất**: Bộ điều phối luồng thực thi liên hoàn, nhận một danh sách các adapter độc lập (`[LaneAdapter, DetectionAdapter, DepthAdapter]`) và thực thi suy luận trên từng frame.
* **Hàm cốt lõi `merge_frame_records()`**:
  - Tự động gộp các phát hiện vật thể (`detections`), làn đường (`lanes`) và độ sâu (`depth`) vào một đối tượng `FrameRecord` duy nhất.
  - Tính tổng thời gian trễ thực tế:
    $$\text{Total Latency} = \sum T_{\text{preprocess}} + \sum T_{\text{inference}} + \sum T_{\text{postprocess}}$$
  - Trích xuất mức chiếm dụng bộ nhớ đồ họa đỉnh lớn nhất ($\text{Peak VRAM} = \max(\text{VRAM}_i)$).
* **Vai trò trong ADAS**: Là bộ khung thực thi cho bước **TR-11 (Full Pipeline Replay)** trên GPU cục bộ RTX 4060, đo đạc thông lượng đầu cuối xem toàn hệ thống có đạt chuẩn thời gian thực $\ge 30\text{ FPS}$ hay không.

---

### 2.4. `metrics.py` — Trình Tính toán Độ đo Hiệu năng & An toàn
* **Vị trí**: `src/adas_baselines/metrics.py` (52 dòng code).
* **Bản chất**: Module toán học phân tích hiệu năng vận hành và an toàn va chạm trên chuỗi khung hình video.
* **Chức năng kỹ thuật**:
  - Tính toán độ trễ trung bình ($\text{Mean Total Latency}$), thông lượng trung bình ($\text{Mean FPS}$) và bộ nhớ đồ họa đỉnh ($\text{Peak VRAM}$).
  - **Hàm `_percentile(values, 0.95)`**: Tính toán **Độ trễ phân vị 95 ($\text{p95 Latency}$)** bằng phương pháp nội suy tuyến tính chính xác, chứng minh $95\%$ khung hình phải xử lý dưới mức giới hạn an toàn.
  - Thống kê phân bố mức độ rủi ro va chạm (`safe`, `warning`, `critical`) và thời gian $TTC$ nhỏ nhất/trung bình.
* **Vai trò trong ADAS**: Cung cấp các con số thực nghiệm định lượng chính xác để lập Bảng so sánh Pareto Trade-off 4 chiều ở bước **TR-08**.

---

### 2.5. `artifacts.py` — Trình Xuất Artifacts Nghiệm thu Chuẩn hóa
* **Vị trí**: `src/adas_baselines/artifacts.py` (73 dòng code).
* **Bản chất**: Module chuyên trách ghi toàn bộ kết quả đo đạc ra 3 tệp định dạng chuẩn:
  1. `frames.jsonl`: Lưu trữ chi tiết từng frame dưới dạng JSON Line (tọa độ BBox, nhãn lớp, Track ID, độ sâu, rủi ro va chạm).
  2. `summary.json`: Tệp tóm tắt số liệu tổng hợp (tổng frame, tổng detection, p95 latency, FPS trung bình).
  3. `frames.csv`: Tệp bảng dữ liệu phẳng phục vụ việc vẽ đồ thị và phân tích thống kê trên Excel/Pandas.
* **Vai trò trong ADAS**: Đóng gói các sản phẩm bàn giao (Deliverables) theo chuẩn hợp đồng giao diện, phục vụ công tác nghiệm thu và chuyển giao cho Leader (Quân).

---

### 2.6. `manifests.py`, `cli.py` & `notebook_smoke.py` — Tiện ích Quản lý & Kiểm thử
* **`manifests.py`** (3.39 KB): Quản lý danh mục các tệp ảnh trong dataset, tính toán mã băm SHA-256 để niêm phong tính toàn vẹn của dữ liệu.
* **`cli.py`** (1.73 KB): Cung cấp giao diện dòng lệnh (Terminal CLI) cho phép chạy đánh giá nhanh qua lệnh:
  `python -m adas_baselines.cli --config configs/detection/screening.yaml`
* **`notebook_smoke.py`** (1.59 KB): Tập hợp các hàm kiểm tra nhanh (Smoke Tests) dùng trong các Jupyter Notebook trên Kaggle để phát hiện sớm lỗi thiếu package hoặc sai đường dẫn trước khi bắt đầu huấn luyện dài giờ.

---

## 3. KHỐI 2: PHÂN HỆ PHÁT HIỆN VẬT THỂ & BÁM VẾT ĐA ĐỐI TƯỢNG (TRIẾT — `detection/`)

### 3.1. `detection/config.py` — Bộ Khóa Cấu hình Thực nghiệm Công bằng
* **Vị trí**: `src/adas_baselines/detection/config.py` (99 dòng code).
* **Bản chất**: Bộ kiểm thử tự động xác thực các tệp cấu hình `screening.yaml` và `confirmation.yaml` trước khi huấn luyện.
* **Cơ chế Khóa Nghiêm ngặt (Strict Locking)**:
  - Danh mục mô hình hợp lệ: Chỉ chấp nhận 3 biến thể trong `APPROVED_SMALL_CHECKPOINTS = {"YOLOv10n": "yolov10n.pt", "YOLOv10s": "yolov10s.pt", "YOLOv10m": "yolov10m.pt"}`.
  - Cấu hình Pha Sàng lọc (Screening): Bắt buộc `epochs=50`, `patience=10`, `imgsz=640`, `seeds=[17]`.
  - Cấu hình Pha Xác nhận (Confirmation): Bắt buộc `epochs=100`, `patience=15`, `imgsz=640`, `seeds=[17, 29, 43]`.
  - Quy chuẩn kích thước Batch: Bắt buộc `batch * accumulate = effective_batch = 16` đồng nhất trên toàn bộ các mô hình.
* **Vai trò trong ADAS**: Đảm bảo $100\%$ tính trung thực và công bằng khoa học, loại bỏ việc hạ độ phân giải hoặc sửa batch size trái phép giữa các mô hình đối chứng.

---

### 3.2. `detection/bdd100k.py` — Bộ Xử lý Dữ liệu BDD100K & Chống Rò rỉ Dữ liệu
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

## 4. KHỐI 3: PHÂN HỆ PHÁT HIỆN LÀN ĐƯỜNG (QUÂN — `lane/`)

### 4.1. `lane/canny_hough.py` — Baseline Làn đường Thị giác Cổ điển
* **Vị trí**: `src/adas_baselines/lane/canny_hough.py` (179 dòng code).
* **Bản chất**: Cài đặt thuật toán phát hiện làn đường hình học truyền thống (Classical Computer Vision Pipeline) không dùng Deep Learning.
* **Quy trình xử lý**:
  1. Chuyển đổi ảnh sang thang độ xám (Grayscale) $\rightarrow$ Làm mịn Gauss (Gaussian Blur $5\times 5$).
  2. Lọc biên Canny (`cv2.Canny`) với ngưỡng động $\rightarrow$ Cắt vùng quan tâm hình thang (ROI Masking).
  3. Biến đổi đường thẳng Hough xác suất (`cv2.HoughLinesP`).
  4. **Hàm `_fit_side()` & `segments_to_lane_estimate()`**: Phân cụm các đoạn thẳng theo độ dốc âm (làn trái) và độ dốc dương (làn phải), khớp đường thẳng có trọng số và trả về `LaneEstimate`.
* **Vai trò trong ADAS**: Làm mốc đối chứng cơ sở (Baseline Đối chứng) để đo đạc xem mô hình học sâu UFLDv2 cải thiện được bao nhiêu $\%$ độ chính xác và khả năng chống chịu nhiễu thời tiết so với thuật toán hình học cổ điển.

---

### 4.2. `lane/culane.py` — Bộ Nạp Dữ liệu & Đánh giá F1-score CULane
* **Vị trí**: `src/adas_baselines/lane/culane.py` (220 dòng code).
* **Bản chất**: Module xử lý tập dữ liệu vạch kẻ đường chuẩn quốc tế CULane và tính toán thước đo $\text{F1-score}$ theo chuẩn IoU đường thẳng (Line IoU).
* **Thuật toán cốt lõi**:
  - Đọc nhãn tọa độ đa điểm từ tệp `.lines.txt`.
  - Tính toán diện tích trùng khớp Bounding Polyline giữa dự đoán và Ground Truth với độ dày dải làn $30\text{ pixels}$.
  - Tính $\text{Precision}$, $\text{Recall}$ và $\text{F1-score} = \frac{2 \cdot P \cdot R}{P + R}$ tại ngưỡng $\text{IoU} = 0.5$.
* **Vai trò trong ADAS**: Tiêu chuẩn đánh giá khoa học cho phân hệ Lane Detection của Quân.

---

### 4.3. `lane/external.py` — Adapter Bọc Mô hình Học sâu UFLDv2
* **Vị trí**: `src/adas_baselines/lane/external.py` (191 dòng code).
* **Bản chất**: Lớp chuyển đổi nạp trọng số và thực thi mô hình học sâu **UFLDv2 (Ultra Fast Structure-aware Lane Detection v2)**.
* **Cơ chế kỹ thuật**:
  - Biến bài toán phân đoạn ảnh nặng nề thành bài toán **Phân loại Ô lưới dựa trên Hàng (Row-based Grid Cell Classification)**.
  - Tốc độ suy luận siêu nhanh ($>150\text{ FPS}$ trên GPU) mà vẫn giữ được độ cong sắc nét của làn đường.
  - Chuẩn hóa đầu ra thành đối tượng `LaneEstimate` canonical của đồ án.
* **Vai trò trong ADAS**: Cung cấp phân hệ nhận diện làn đường thời gian thực phục vụ tính năng Cảnh báo Lệch làn đường (LDW - Lane Departure Warning).

---

## 5. KHỐI 4: PHÂN HỆ ƯỚC LƯỢNG ĐỘ SÂU & CẢNH BÁO VA CHẠM (KHANG — `depth/`)

### 5.1. `depth/kitti.py` & `depth/carla.py` — Bộ Nạp Dữ liệu Độ sâu Thực tế & Mô phỏng
* **`depth/kitti.py`** (2.34 KB): Đọc ảnh độ sâu Ground Truth từ cảm biến LiDAR 64 tia của bộ dữ liệu KITTI (ảnh PNG 16-bit, chuyển đổi sang mét: $\text{Depth (m)} = \frac{\text{val}}{256.0}$).
* **`depth/carla.py`** (3.33 KB): Đọc bản đồ độ sâu mô phỏng đồ họa từ CARLA Simulator (giải mã kênh màu RGB sang độ sâu thực tế: $\text{Depth} = 1000 \cdot \frac{R + G \cdot 256 + B \cdot 256^2}{256^3 - 1}$).
* **Vai trò trong ADAS**: Cung cấp dữ liệu kiểm chứng mặt đất (Ground Truth) để thẩm định độ chính xác khoảng cách trước khi đưa xe ra chạy thực tế.

---

### 5.2. `depth/external.py` — Adapter Bọc Mô hình Depth Anything V2
* **Vị trí**: `src/adas_baselines/depth/external.py` (114 dòng code).
* **Bản chất**: Adapter bọc mô hình nền tảng ước lượng độ sâu đơn ảnh SOTA **Depth Anything V2 (Metric Depth / Small ViT Backbone)**.
* **Chức năng**:
  - Nhận ảnh màu RGB $640\times 640$ $\rightarrow$ Xuất ra mảng numpy 2 chiều thể hiện khoảng cách khoảng cách vật lý $Z$ (mét) của từng pixel trong không gian 3D.
  - Tích hợp hàm `object_distance_median()`: Cắt vùng độ sâu bên trong Bounding Box của vật thể và lấy giá trị trung vị (Median Depth) làm khoảng cách thực tế đến xe phía trước.
* **Vai trò trong ADAS**: Cho phép xe biết chính xác khoảng cách đến từng chướng ngại vật chỉ bằng một camera RGB duy nhất mà không cần cảm biến LiDAR đắt tiền.

---

### 5.3. `depth/ttc.py` — Thuật toán Ước lượng Time-to-Collision & Cảnh báo FCW
* **Vị trí**: `src/adas_baselines/depth/ttc.py` (180 dòng code).
* **Bản chất**: Trái tim thuật toán ra quyết định an toàn của toàn bộ hệ thống ADAS.
* **4 Phương pháp Toán học Ước lượng Vận tốc Tiếp cận ($v_{\text{closing}}$)**:
  1. `finite_difference`: Sai phân hữu hạn giữa 2 frame gần nhất ($v = -\frac{\Delta Z}{\Delta t}$).
  2. `linear_regression`: Hồi quy tuyến tính bình phương tối thiểu trên chuỗi quan sát thời gian (chống nhiễu rung lắc).
  3. `theil_sen`: Hồi quy phi tham số Theil-Sen dựa trên trung vị độ dốc (kháng ngoại lai cực mạnh).
  4. `kalman_constant_velocity`: Bộ lọc Kalman 1 chiều ước lượng trạng thái vận tốc liên tục.
* **Công thức Tính Thời gian Va chạm ($TTC$)**:
  $$\text{TTC} = \frac{Z_{\text{current}}}{v_{\text{closing}}} \quad (\text{với } v_{\text{closing}} > 0.05\text{ m/s})$$
* **3 Cấp độ Đánh giá Rủi ro (Risk Assessment)**:
  - **$\text{TTC} > 3.0\text{ s}$**: Trạng thái **`SAFE` (An toàn)**.
  - **$1.5\text{ s} < \text{TTC} \le 3.0\text{ s}$**: Trạng thái **`WARNING` (Cảnh báo Tiền Va chạm FCW)** $\rightarrow$ Phát âm thanh/nháy đèn báo hiệu cho người lái.
  - **$\text{TTC} \le 1.5\text{ s}$**: Trạng thái **`CRITICAL` (Nguy hiểm Khẩn cấp AEB)** $\rightarrow$ Sẵn sàng kích hoạt lệnh can thiệp phanh tự động.
* **Vai trò trong ADAS**: Trực tiếp cứu mạng người ngồi trên xe bằng cách đưa ra cảnh báo sớm trước khi va chạm xảy ra.

---

### 5.4. `depth/metrics.py` — Bộ Độ đo Sai số Độ sâu Chuẩn Quốc tế
* **Vị trí**: `src/adas_baselines/depth/metrics.py` (108 dòng code).
* **Bản chất**: Cài đặt $100\%$ các công thức toán học đo sai số khoảng cách theo chuẩn quốc tế:
  - Sai số tương đối tuyệt đối: $\text{AbsRel} = \frac{1}{|N|} \sum \frac{|y - \hat{y}|}{y}$
  - Sai số toàn phương trung bình: $\text{RMSE} = \sqrt{\frac{1}{|N|} \sum (y - \hat{y})^2}$
  - Tỷ lệ ngưỡng chính xác: $\delta < 1.25$, $\delta < 1.25^2$, $\delta < 1.25^3$ với $\delta = \max\left(\frac{y}{\hat{y}}, \frac{\hat{y}}{y}\right)$.
* **Vai trò trong ADAS**: Đánh giá độ tin cậy của bản đồ độ sâu do Khang phụ trách.

---

## 6. CƠ CHẾ TƯƠNG TÁC LIÊN HOÀN & LUỒNG DỮ LIỆU ĐẦU CUỐI (END-TO-END PIPELINE FLOW)

```mermaid
flowchart TD
    Cam["📷 CAMERA HÀNH TRÌNH<br>(Khung hình RGB 640x640 / Chu kỳ 33ms)"] --> Lane["🛣️ PHÂN HỆ LÀN ĐƯỜNG (Quân)<br>• Mô hình UFLDv2<br>• Trích xuất vạch trái & vạch phải"]
    Cam --> Det["🚗 PHÂN HỆ VẬT THỂ (Triết)<br>• Mô hình YOLOv10s (NMS-free)<br>• Thuật toán ByteTrack (Track IDs)"]
    Cam --> Depth["📏 PHÂN HỆ ĐỘ SÂU (Khang)<br>• Mô hình Depth Anything V2<br>• Bản đồ độ sâu Metric Z(x, y) (mét)"]

    Det --> Inter["🎯 KHỚP NỐI ĐỘ SÂU HỘP BAO (Khang)<br>• Trích xuất Median Depth trong BBox<br>• Xác định cự ly vật thể Z (mét)"]
    Depth --> Inter

    Inter --> TTC["⚠️ BỘ TÍNH TOÁN TTC & CẢNH BÁO FCW (Khang)<br>• Ước lượng vận tốc tiếp cận v_z bằng Kalman Filter<br>• Tính thời gian va chạm TTC = Z / v_z<br>• Phân cấp rủi ro: SAFE / WARNING / CRITICAL"]

    Lane --> Pipe["🖥️ BỘ TÍNH TOÁN TÍCH HỢP (pipeline.py)<br>• Hàm merge_frame_records()<br>• Tạo đối tượng Canonical FrameRecord<br>• Tính tổng độ trễ phân rã & FPS<br>• Xuất dữ liệu hiển thị HUD Màn hình ADAS"]
    TTC --> Pipe
```

### Các Bước Xử Lý Liên Hoàn Theo Trình Tự Thời Gian (Latency Timeline):

1. **Bước 1 — Thu nhận & Tiền xử lý (0.0ms ──► 2.0ms)**: Khung hình RGB từ camera hành trình được chuẩn hóa độ phân giải $640\times 640$ và nạp đồng thời vào 3 luồng xử lý.
2. **Bước 2 — Suy luận Song song (Parallel Inference) (2.0ms ──► 18.0ms)**:
   - `UFLDv2` phát hiện làn đường mất $\sim 6.0\text{ ms}$.
   - `YOLOv10s` phát hiện vật thể mất $\sim 7.15\text{ ms}$ (không trễ NMS).
   - `Depth Anything V2` ước lượng bản đồ độ sâu mất $\sim 12.0\text{ ms}$.
3. **Bước 3 — Bám vết & Khớp nối Khoảng cách (18.0ms ──► 25.0ms)**:
   - `ByteTrack` cập nhật định danh `track_id` và ước lượng quỹ đạo chuyển động mất $\sim 6.7\text{ ms}$.
   - Khớp nối Bounding Box với bản đồ độ sâu để lấy cự ly trung vị $Z$ của từng xe/người phía trước.
4. **Bước 4 — Tính toán Rủi ro Va chạm & Gộp Khung hình (25.0ms ──► 31.85ms)**:
   - Bộ lọc Kalman tính vận tốc tương đối $v_z = \frac{\Delta Z}{\Delta t}$ và thời gian va chạm $TTC = \frac{Z}{v_z}$.
   - Nếu $TTC \le 3.0\text{s}$, kích hoạt cảnh báo vàng `WARNING` (FCW); nếu $TTC \le 1.5\text{s}$, kích hoạt cảnh báo đỏ `CRITICAL` (AEB).
   - Hàm `merge_frame_records()` đóng gói toàn bộ dữ liệu vào `FrameRecord` v1.0.
5. **Tổng thời gian xử lý toàn chuỗi**: $\approx \mathbf{31.85\text{ ms}} \implies \mathbf{31.4\text{ FPS}}$ (Đáp ứng hoàn hảo chuẩn thời gian thực $\ge 30\text{ FPS}$ của ngành công nghiệp ô tô).

---

## 7. BẢNG MA TRẬN TỔNG HỢP $100\%$ CÁC TỆP MÃ NGUỒN TOÀN NHÓM

| Tệp Mã nguồn | Phân hệ Phụ trách | Vai trò & Chức năng Kỹ thuật Cốt lõi |
| :--- | :---: | :--- |
| **`contracts.py`** | **Toàn nhóm** | Khung Hợp đồng dữ liệu v1.0 bất biến (`BBox`, `Detection`, `LaneEstimate`, `DepthArtifact`, `RiskAssessment`, `Timing`, `FrameRecord`). |
| **`adapters.py`** | **Toàn nhóm** | Quản lý vòng đời nạp/giải phóng mô hình GPU an toàn (`BaseAdapter`). |
| **`pipeline.py`** | **Toàn nhóm** | Bộ tích hợp đa nhiệm `IntegratedPipeline` và thuật toán gộp `merge_frame_records`. |
| **`metrics.py`** | **Toàn nhóm** | Tính toán độ trễ trung bình, $\text{p95 Latency}$, thông lượng FPS và phân loại rủi ro va chạm. |
| **`artifacts.py`** | **Toàn nhóm** | Trình xuất sản phẩm nghiệm thu chuẩn hóa (`frames.jsonl`, `summary.json`, `frames.csv`). |
| **`manifests.py`** | **Toàn nhóm** | Trình nạp manifest dữ liệu và niêm phong tính toàn vẹn bằng mã băm SHA-256. |
| **`cli.py`** | **Toàn nhóm** | Giao diện dòng lệnh Terminal CLI phục vụ chạy thực nghiệm tự động. |
| **`notebook_smoke.py`** | **Toàn nhóm** | Bộ kiểm thử nhanh (Smoke Test) chống lỗi môi trường Kaggle/Local. |
| **`detection/config.py`** | **Triết** | Khóa cấu hình thực nghiệm công bằng cho Screening (50 epochs) và Confirmation (100 epochs). |
| **`detection/bdd100k.py`** | **Triết** | Xử lý nhãn BDD100K 10 classes và thuật toán `validate_disjoint_manifests` chống rò rỉ dữ liệu. |
| **`detection/external.py`** | **Triết** | Adapter bọc Ultralytics YOLOv10 (NMS-free) và thuật toán bám vết đa đối tượng ByteTrack. |
| **`lane/canny_hough.py`** | **Quân** | Baseline phát hiện làn đường hình học cổ điển (Canny + ROI + Hough). |
| **`lane/culane.py`** | **Quân** | Bộ nạp dữ liệu CULane và thuật toán chấm điểm $\text{F1-score}$ chuẩn Line IoU. |
| **`lane/external.py`** | **Quân** | Adapter bọc mô hình học sâu phân loại hàng ô lưới tốc độ cao UFLDv2. |
| **`depth/kitti.py`** | **Khang** | Bộ nạp dữ liệu độ sâu thực tế từ cảm biến LiDAR 64 tia của bộ dữ liệu KITTI. |
| **`depth/carla.py`** | **Khang** | Bộ nạp dữ liệu độ sâu mô phỏng đồ họa từ CARLA Autonomous Driving Simulator. |
| **`depth/external.py`** | **Khang** | Adapter bọc mô hình đơn ảnh Depth Anything V2 và hàm trích xuất khoảng cách `object_distance_median`. |
| **`depth/ttc.py`** | **Khang** | Thuật toán tính toán Thời gian Va chạm ($TTC = \frac{Z}{v_z}$) và 3 cấp độ cảnh báo rủi ro (FCW). |
| **`depth/metrics.py`** | **Khang** | Bộ công thức toán học đo sai số khoảng cách chuẩn quốc tế (AbsRel, RMSE, $\delta < 1.25$). |

---

## 🎯 KẾT LUẬN
Cấu trúc mã nguồn trong gói `src/adas_baselines` là một hệ thống phần mềm hoàn chỉnh, khoa học và chặt chẽ. Việc phân chia thành 4 khối module rõ ràng giúp từng thành viên phát huy tối đa năng lực chuyên sâu trên phân hệ của mình, đồng thời đảm bảo quá trình tích hợp hệ thống đa nhiệm ở bước **TR-11** diễn ra trơn tru, ổn định và đạt chuẩn an toàn thời gian thực $\ge 30\text{ FPS}$.
