# BÁO CÁO TIẾN ĐỘ & ĐỐI CHIẾU THỰC TRẠNG SOURCE CODE DỰ ÁN KLTN-ADAS
> **Thời điểm đánh giá**: Ngày 16/09/2026  
> **Tài liệu đối chiếu**: File `Tiến độ.xlsx` và toàn bộ mã nguồn trong thư mục `Phân chia/` (`Khang/`, `Quân/`, `Triết/`).  
> **Mục tiêu**: Đánh giá tính khớp nối giữa kế hoạch nghiên cứu và trạng thái triển khai kỹ thuật thực tế; nhận định rủi ro và định hướng các bước thực thi tiếp theo.

---

## 1. TỔNG QUAN TIẾN ĐỘ THEO KẾ HOẠCH (`Tiến độ.xlsx`)

### 1.1. Bảng số liệu thống kê tổng thể
- **Tổng số công việc**: `54` nhiệm vụ (Mốc thời gian: 15/09/2026 – 10/10/2026).
- **Đã hoàn thành (Done)**: `4` nhiệm vụ (~`7.41%`).
- **Đang thực hiện (In Progress)**: `0` nhiệm vụ.
- **Chưa thực hiện (Not Yet)**: `50` nhiệm vụ (~`92.59%`).

### 1.2. Phân bổ trách nhiệm và cấu hình phần cứng
| Thành viên | Mã công việc | Vai trò nghiên cứu chính | Môi trường / Phần cứng | Khối lượng việc | Trạng thái hiện tại |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **Cả nhóm (Shared)** | `SH-01` → `SH-15` | Khóa hợp đồng dữ liệu, dataset và tích hợp pipeline chung | Đa môi trường | 15 việc | 4 Done / 11 Not yet |
| **Triết** | `TR-01` → `TR-12` | Detection & Multi-Object Tracking (YOLOv10 + ByteTrack) | Kaggle Free GPU | 12 việc | 0 Done / 12 Not yet |
| **Quân** | `QU-01` → `QU-14` | Lane Detection (CULane 5 baselines) & Final Integration | GPU RTX 5060 Ti / RTX 4060 | 14 việc | 0 Done / 14 Not yet |
| **Khang** | `KH-01` → `KH-13` | Metric Depth & TTC / Cảnh báo nguy cơ va chạm | GPU RTX 5060 Ti | 13 việc | 0 Done / 13 Not yet |

---

## 2. BẢNG ĐỐI CHIẾU CHI TIẾT TỪNG NHIỆM VỤ VỚI MÃ NGUỒN THỰC TẾ

### 2.1. Giai đoạn 1: Khóa nền tảng (Foundation Freeze: 15/09 – 17/09)
*Mục tiêu: Thiết lập toàn bộ khung xương mã nguồn, hợp đồng dữ liệu bất biến và phân chia workspace.*

| Mã việc | Nội dung kế hoạch | Trạng thái Excel | Đối chiếu thực tế mã nguồn (`Phân chia/`) | Đánh giá |
| :---: | :--- | :---: | :--- | :---: |
| **SH-01** | Xác minh canonical data root, split, provenance và hash manifests. | **Done** | Đã thiết lập `DATASET_PATHS.md` ở cả 3 folder, biến môi trường `ADAS_DATA_ROOT` chuẩn hóa; dữ liệu tách biệt khỏi code. | **Khớp 100%** |
| **SH-02** | Khóa `FrameRecord contract v1`, units, coordinates, null semantics. | **Done** | File `src/adas_baselines/contracts.py` (23 KB, 531 dòng) đã định nghĩa đầy đủ schema; test suite `tests/test_contracts.py` pass 100%. | **Khớp 100%** |
| **SH-03** | Chuẩn hóa ba member bundles (`Khang`, `Quân`, `Triết`), README, configs, notebooks. | **Done** | Cả 3 folder đã được scaffold đồng nhất với 76 shared files, 4 notebooks demo và bộ test đầy đủ. | **Khớp 100%** |
| **SH-04** | Khóa Integration dev/val/test và protocol tuyển chọn pipeline. | **Done** | File `integration_pipeline_selection_protocol.md` đã có mặt đầy đủ trong thư mục gốc và các bundle. | **Khớp 100%** |

---

### 2.2. Giai đoạn 2: Khởi động Reference Stack & Smoke Test (18/09 – 20/09)
*Mục tiêu: Dựng môi trường Conda, nạp checkpoint chính thức và chạy smoke test pipeline tham chiếu.*

| Mã việc | Nội dung kế hoạch | Phụ trách | Đối chiếu thực tế mã nguồn | Đánh giá |
| :---: | :--- | :---: | :--- | :---: |
| **SH-05** | Pin nguồn gốc (provenance), revision, commit và SHA-256 checkpoints. | Cả nhóm | Bảng paper-based evidence và commit hash đã được định nghĩa trong `README.md` của từng nhánh. Đang chờ điền hash sau khi tải weights. | Chuẩn bị xong khung |
| **SH-06** | Chạy real-checkpoint reference pipeline (`UFLD-R18` + `YOLOv10s` + `ByteTrack` + `DAV2 Metric Small` + `Robust TTC`). | Cả nhóm | Pipeline điều phối `src/adas_baselines/pipeline.py` đã sẵn sàng. Gói dữ liệu chuẩn [`00_SHARED_INTEGRATION`](file:///e:/KLTN-ADAS/reference/CAU_TRUC_VA_MA_NGUON_GOI_00_SHARED_INTEGRATION.md) (5.32 GiB, 18 sequences, 6.551 frames kèm calib và label 3D) đã hoàn chỉnh 100% để chạy kiểm thử trên dữ liệu đường phố thật. | Đã sẵn sàng dữ liệu thật |
| **TR-01..03** | Môi trường Kaggle, nạp BDD100K 10 classes, chạy test detection notebook. | Triết | Module `detection/bdd100k.py`, `detection/config.py` và `notebooks/02_detection_baselines.ipynb` đã hoàn tất cú pháp. | Sẵn sàng chạy |
| **QU-01..03** | Môi trường CULane, xác minh evaluator 9 scenarios, chạy lane notebook. | Quân | Module `lane/culane.py`, `lane/canny_hough.py` và manifests CULane đã tích hợp sẵn trong folder `Quân/manifests/`. | Sẵn sàng chạy |
| **KH-01..03** | Môi trường Depth, xác minh KITTI pairs và chạy depth/TTC notebook. | Khang | Module `depth/kitti.py`, `depth/carla.py`, `depth/ttc.py` đã cài đặt đủ 4 công thức toán học. | Sẵn sàng chạy |

---

### 2.3. Giai đoạn 3: Thực nghiệm Sàng lọc (Screening: 20/09 – 27/09)
*Mục tiêu: Huấn luyện và đánh giá sơ bộ các mô hình chuyên sâu của từng thành viên.*

| Nhánh | Kế hoạch trong `Tiến độ.xlsx` | Tình trạng chuẩn bị trong Source Code |
| :--- | :--- | :--- |
| **Triết (Detection)** | • `TR-04`: Screening YOLOv10n (50 epochs, seed 17).<br>• `TR-05`: Screening YOLOv10s (50 epochs, seed 17).<br>• `TR-06`: Screening YOLOv10m (50 epochs, seed 17).<br>• `TR-07`: Bắt cặp ByteTrack trên KITTI Tracking. | File cấu hình `configs/detection/screening.yaml` đã cố định resolution 640x640, learning rate và fairness controls. |
| **Quân (Lane)** | • `QU-04`: Classical Canny-ROI-Hough.<br>• `QU-05`: UFLD-R18 train/eval.<br>• `QU-06`: LaneATT train/eval.<br>• `QU-07`: RESA spatial aggregation.<br>• `QU-08`: CLRNet cross-layer refinement. | Toàn bộ 5 configs tương ứng đã sẵn sàng trong `configs/lane/` (`ufld.yaml`, `laneatt.yaml`, `resa.yaml`, `clrnet.yaml`). |
| **Khang (Depth & TTC)** | • `KH-04..06`: Benchmark Depth Anything V2, Metric3D, UniDepth.<br>• `KH-07`: Khóa timebase, lọc ID switch và non-closing objects.<br>• `KH-08`: Chạy ma trận **12 tổ hợp** (3 Depth × 4 TTC). | Cấu hình `configs/depth/ttc_methods.yaml` đã khóa 4 phương pháp: `finite_difference`, `linear_regression`, `theil_sen`, `kalman_constant_velocity`. |

---

### 2.4. Giai đoạn 4 & 5: Confirmation, Tích hợp & Đóng gói (28/09 – 10/10)
- **Confirmation (28/09 – 02/10)**: Lập bảng Pareto trade-off; chạy 3 seeds (17, 29, 43) cho Top-2 candidates của mỗi thành viên (`TR-08..09`, `QU-09..10`).
- **Ablation Study (02/10 – 03/10)**: Thí nghiệm bóc tách thành phần (`baseline vs proposed`) không làm phá vỡ contract chung (`TR-10`, `QU-11`, `KH-10`).
- **Final Integration & Freeze (04/10 – 10/10)**: Chạy 3 pipeline hoàn chỉnh trên tập `Integration val`, nghiệm thu chéo (`QU-13`), clean rerun (`SH-08`) và khóa toàn bộ báo cáo vào ngày **10/10/2026**.

---

## 3. NHẬN ĐỊNH CHUYÊN SÂU & ĐÁNH GIÁ TRUNG THỰC

### 3.1. Điểm mạnh vượt trội (Strengths)
1. **Kiến trúc đạt chuẩn kỹ thuật cao**: Mã nguồn được tổ chức theo tiêu chuẩn production/research nghiêm ngặt: tách biệt data layer (`manifests.py`), contract layer (`contracts.py`), adapter layer (`adapters.py`) và integration layer (`pipeline.py`).
2. **Tính Liêm chính Học thuật (Academic Integrity)**:
   - Bản tiến độ và code cùng thống nhất nguyên tắc: Không gian lận resize ảnh để tăng FPS ảo; không tự ý resplit dataset; KITTI Depth chỉ dùng cho `evaluation-only` (không có nhãn train nên không tuyên bố fine-tuning).
   - Xử lý giá trị rủi ro va chạm rõ ràng: Vật thể đi cùng chiều/không tiến lại gần thì `TTC = null` (không dùng số âm hay giá trị vô cực `-1`, `inf` làm sai lệch thống kê).
3. **Khả năng kiểm thử tự động (Verification)**: Bộ script `verify.ps1` và `verify.sh` cho phép kiểm tra cú pháp, validate JSON/YAML và chạy smoke test notebook chỉ bằng một lệnh duy nhất.

### 3.2. Điểm nghẽn kỹ thuật & Rủi ro thực tế (Risks & Bottlenecks)
1. **Khối lượng tính toán (GPU Compute) dồn vào Giai đoạn 3-4 là cực lớn**:
   - `50 / 54 công việc còn lại` phụ thuộc hoàn toàn vào thời gian huấn luyện mô hình.
   - **Nhánh Triết**: Quota 30h GPU/tuần trên Kaggle Free có thể bị nghẽn khi chạy YOLOv10m hoặc chạy 3 seeds cho confirmation. Cần bám sát quy tắc trong `TR-06`: Nếu thiếu quota phải ghi nhận rõ *Compute-limited failure report* thay vì bỏ dở hoặc chỉnh thông số sai lệch.
   - **Nhánh Khang**: Metric3D và UniDepth rất nhạy cảm với camera intrinsics; nếu calibration không chuẩn, sai số depth sẽ khuếch đại lên sai số TTC rất lớn.
   - **Nhánh Quân**: CULane là tập dữ liệu rất nặng (~88.880 ảnh train); việc chạy 4 mô hình deep learning cần quản lý tốt VRAM và dung lượng ổ cứng.

### 3.3. CHIẾN LƯỢC TOÀN DIỆN MỞ RỘNG QUOTA CHO NHÁNH TRIẾT (MULTI-ACCOUNT KAGGLE STRATEGY)

#### 3.3.1. Tính Khả thi và Cơ sở Thực tế
- **Giới hạn của Kaggle Free**: Cung cấp **30 giờ GPU/tuần** cho mỗi tài khoản và tối đa **12 giờ cho một phiên chạy (session timeout)**. Nếu chỉ dùng 01 tài khoản, Triết chắc chắn sẽ bị thiếu hụt thời gian GPU để hoàn thành đầy đủ:
  - 3 bài toán Screening (YOLOv10n/s/m × 50 epochs).
  - Đánh giá Tracking ByteTrack trên tập KITTI.
  - Chạy Confirmation Top-2 candidates với 3 seeds độc lập (17, 29, 43 × 100 epochs).
  - Thực hiện Ablation study.
- **Giải pháp**: Mượn thêm **3 tài khoản Kaggle** kết hợp với tài khoản chính (tổng cộng **4 tài khoản**), nâng tổng quỹ thời gian lên **120 giờ GPU/tuần** ($4 \times 30\text{h}$).

---

#### 3.3.2. Chiến lược Phân bổ Hạ tầng 2 Giai đoạn Chuẩn kiến trúc (Khuyên dùng - Tối ưu 100%)

Chiến lược triển khai được chia làm 2 giai đoạn rõ ràng: **Song song ở bước duy nhất có thể song song (Screening)** và **Tuần tự 100% trên Account chính cho các bước còn lại** để đảm bảo tính mượt mà và tập trung dữ liệu:

##### GIAI ĐOẠN 1: SÀNG LỌC SONG SONG (PARALLEL SCREENING TRÊN 3 ACCOUNTS)
Ba bài train Screening (50 epochs) hoàn toàn độc lập được bật nổ máy đồng thời trên 3 tài khoản Kaggle từ phút đầu tiên. Giúp cả 3 mô hình hoàn thành cùng lúc chỉ sau **~4.5 – 5.5 tiếng** (tiết kiệm 66% thời gian chờ đợi):

| Tài khoản | Mã nhiệm vụ | Nội dung thực nghiệm chi tiết | Cấu hình tham số bắt buộc | Sản phẩm bàn giao (Deliverables) |
| :--- | :---: | :--- | :--- | :--- |
| **Account 1** *(Triết chính)* | `TR-04` | • Screening **YOLOv10n** (50 epochs) | • BDD100K 10 classes, `imgsz=640`<br>• Batch: `16`, Patience: `10`, Seed: `17` | Checkpoint (`yolov10n_best.pt`), train/val loss curves, mAP50-95, mAP50. |
| **Account 2** *(Mượn 1)* | `TR-05` | • Screening **YOLOv10s** (50 epochs) | • Cùng protocol TR-04 (`seed=17`) | Checkpoint (`yolov10s_best.pt`), train/val loss curves, mAP50-95, mAP50. |
| **Account 3** *(Mượn 2)* | `TR-06` | • Screening **YOLOv10m** (50 epochs) | • Cùng protocol TR-04 (`seed=17`) | Checkpoint (`yolov10m_best.pt`), train/val loss curves, mAP50-95, mAP50. |

##### GIAI ĐOẠN 2: ĐÁNH GIÁ & XÁC NHẬN TUẦN TỰ (SEQUENTIAL EXECUTION TRÊN ACCOUNT 1)
Sau khi Giai đoạn 1 hoàn thành, tập trung 3 file weights (`yolov10n_best.pt`, `yolov10s_best.pt`, `yolov10m_best.pt`) về **Tài khoản chính (Account 1)** để thực hiện tuần tự các bước phụ thuộc:

| Trình tự | Mã nhiệm vụ | Nội dung thực thi chi tiết | Điều kiện đầu vào (Prerequisites) | Sản phẩm bàn giao (Deliverables) |
| :---: | :---: | :--- | :--- | :--- |
| **B1** | `TR-07` | • Đánh giá bám vết **ByteTrack** trên KITTI Tracking cho cả 3 mô hình | Cần đủ 3 weights `best.pt` từ `TR-04`, `TR-05`, `TR-06` | Bảng đánh giá HOTA, IDF1, MOTA, thống kê ID switches. |
| **B2** | `TR-08` | • Lập bảng Pareto Trade-off 4 chiều<br>• Tuyển chọn **Top-2 Candidates** | Cần kết quả mAP/FPS từ TR-04/05/06 + HOTA từ TR-07 | Bảng Pareto Trade-off & Quyết định chọn Top-2 mô hình (VD: Nano & Small). |
| **B3** | `TR-09` | • Huấn luyện Confirmation **100 epochs** cho Top-2 candidates trên 3 seeds (`17`, `29`, `43`) | Cần danh tính Top-2 mô hình đã chốt ở TR-08 | Checkpoints per-seed, bảng giá trị trung bình $Mean \pm Std$ của mAP/Latency. |
| **B4** | `TR-10` | • Thí nghiệm bóc tách **Ablation Study** (Baseline vs Proposed) | Cần kết quả Baseline chuẩn đã chốt ở TR-09 | Bảng so sánh đối chứng Baseline vs Proposed, Failure gallery. |
| **B5** | `TR-11`<br>`TR-12` | • Tải weights chiến thắng về máy Local (GPU **RTX 4060/5060 Ti**) để đo Benchmark toàn nhóm<br>• Đóng gói báo cáo & bàn giao | Cần trọng số `best.pt` cuối cùng từ TR-09/10 | Bảng End-to-End Latency/FPS/VRAM trên đĩa Local, báo cáo KLTN hoàn chỉnh. |

---

#### 3.3.3. Phương án Triển khai 2: Huấn luyện Nối tiếp qua Checkpoint Resume (`--resume`)
Áp dụng cho các mô hình dung lượng lớn (như `YOLOv10m` 100 epochs) khi thời gian chạy vượt quá giới hạn **12 giờ/session** của Kaggle:

1. **Giai đoạn 1 (Chạy trên Account A)**:
   - Huấn luyện từ **Epoch 1 đến Epoch 40** (thời lượng ~10-11 tiếng).
   - Trước khi session kết thúc, tải hoặc export thư mục `runs/detect/train/weights/last.pt` thành một Kaggle Private Dataset (ví dụ: `yolov10m-checkpoint-ep40`).
   - Tính toán mã băm kiểm tra: `certutil -hashfile last.pt SHA256` (hoặc `sha256sum last.pt`) và ghi nhận vào log.
2. **Giai đoạn 2 (Chuyển tiếp sang Account B)**:
   - Tạo Notebook mới trên Account B, add Dataset `yolov10m-checkpoint-ep40` vào thư mục `/kaggle/input/`.
   - Sao chép `last.pt` vào thư mục làm việc và kích hoạt lệnh resume:
     ```python
     from ultralytics import YOLO
     # Nạp checkpoint cũ và tiếp tục huấn luyện liền mạch
     model = YOLO('/kaggle/input/yolov10m-checkpoint-ep40/last.pt')
     model.train(resume=True)
     ```
   - Huấn luyện tiếp tục từ **Epoch 41 đến Epoch 80**.
   - Xuất tiếp `last.pt` (tại epoch 80) thành Dataset `yolov10m-checkpoint-ep80`.
3. **Giai đoạn 3 (Hoàn thiện trên Account C)**:
   - Nạp checkpoint epoch 80 và chạy nối tiếp từ **Epoch 81 đến Epoch 100** để thu được mô hình hội tụ cuối cùng `best.pt`.

---

### 3.4. ĐÁNH GIÁ TÍNH TƯƠNG THÍCH DỊ THỂ PHẦN CỨNG (CROSS-HARDWARE COMPATIBILITY)

Một câu hỏi cốt tử được đặt ra: **"Triết dùng GPU NVIDIA T4 trên Cloud, trong khi Khang và Quân làm việc trên GPU cá nhân RTX 5060 Ti / RTX 4060 thì có bị xung đột không?"**

#### 3.4.1. Khẳng định về Tính Tương thích Trọng số (Model Weights & Accuracy)
- **HOÀN TOÀN KHÔNG XUNG ĐỘT**: File trọng số (`.pt`, `.pth`, ONNX) sau khi huấn luyện xong hoàn toàn độc lập với thiết bị phần cứng.
- Mô hình YOLOv10 do Triết train trên GPU NVIDIA T4 (Kaggle) khi nạp vào máy của Quân/Khang (chạy RTX 5060 Ti / RTX 4060) vẫn cho ra kết quả dự đoán bounding boxes, class và confidence score **chính xác 100% về mặt toán học**.
- Các chỉ số đo lường độ chính xác (Accuracy Metrics) như **mAP50, mAP50-95 (Detection)**, **F1-score (Lane)**, **AbsRel, RMSE (Depth)** chỉ phụ thuộc vào thuật toán và tập dữ liệu, hoàn toàn không bị ảnh hưởng bởi loại GPU.

#### 3.4.2. Rủi ro Lệch chuẩn khi Đo Hiệu năng Thời gian thực (FPS / Latency)
- **Vấn đề**: GPU **NVIDIA T4** (kiến trúc Turing dành cho Data Center/Cloud) có cấu trúc vi kiến trúc, số lượng CUDA cores và băng thông bộ nhớ khác biệt rất lớn so với **RTX 5060 Ti / RTX 4060** (kiến trúc Ada Lovelace / Blackwell thế hệ mới cho máy trạm cá nhân).
- **Rủi ro Khoa học**: Nếu lấy kết quả suy luận của Triết trên T4 cộng với kết quả của Quân/Khang trên RTX 5060 Ti để tính *"Độ trễ toàn trình (End-to-End Latency) của Full Pipeline"*, con số đó sẽ bị **vô nghĩa và thiếu chuẩn mực khoa học** vì không cùng một hệ quy chiếu phần cứng.

#### 3.4.3. Cơ chế Giải quyết Đã Chuẩn hóa trong Đồ án (Cơ chế 2 Giai đoạn):
Nhóm giải quyết triệt để vấn đề này thông qua cơ chế phân tách 2 giai đoạn đã được định nghĩa tại nhiệm vụ **`TR-11`** và **`SH-07`**:

```
[GIAI ĐOẠN 1: HUẤN LUYỆN ĐỘC LẬP (18/09 – 03/10)]
  • Triết: Train YOLOv10 trên 4 tài khoản Kaggle (GPU T4) ───► Xuất file best.pt
  • Quân:  Train CULane trên GPU Local (RTX 5060 Ti)      ───► Xuất checkpoint Lane
  • Khang: Đánh giá Depth/TTC trên GPU Local (RTX 5060 Ti)───► Xuất checkpoint Depth
                                    │
                                    ▼ (Bàn giao Checkpoints)
[GIAI ĐOẠN 2: CHUẨN HÓA BENCHMARK TẬP TRUNG (04/10 – 06/10)]
  • Gom toàn bộ Checkpoints chiến thắng về 01 MÁY LOCAL DUY NHẤT (RTX 4060 / 5060 Ti)
  • Chạy Replay đồng thời 3 thành phần trên cùng tập "Integration val"
  • Xuất Bảng Đo Benchmark: FPS, p95 Latency, Peak VRAM trên CÙNG MỘT HỆ QUY CHIẾU PHẦN CỨNG!
---

### 3.5. PHÂN TÍCH MỐI QUAN HỆ PHỤ THUỘC GIỮA CÁC THÀNH VIÊN (INTER-MEMBER DEPENDENCY ANALYSIS)

Một vấn đề quản trị dự án quan trọng: **"Quân có cần kết quả của Triết mới làm tiếp được không? Hay Khang có cần kết quả của Quân/Triết mới thực hiện được không?"**

Dưới đây là câu trả lời thẳng thắn, chi tiết theo từng giai đoạn và cơ chế kỹ thuật đã được thiết lập:

#### 3.5.1. Bức tranh Tổng quan theo 2 Pha Thực hiện

| Giai đoạn | Thời gian | Mức độ phụ thuộc | Bản chất vận hành |
| :--- | :---: | :---: | :--- |
| **Pha 1 & 2: Nghiên cứu & Huấn luyện riêng biệt** | **18/09 – 03/10** *(16 ngày)* | **ĐỘC LẬP 100% (Fully Decoupled)** | **Không ai phải chờ ai.** Mỗi người chạy độc lập trên tập dữ liệu và nhánh nghiên cứu riêng của mình. |
| **Pha 3: Tích hợp hệ thống & Báo cáo tổng hợp** | **04/10 – 10/10** *(7 ngày)* | **PHỤ THUỘC TÍCH HỢP (Coupled Integration)** | Quân (Lead) nhận Checkpoints tốt nhất của Triết và Khang để ráp nối vào Full Pipeline và chạy Benchmark chung. |

---

#### 3.5.2. Tại sao các thành viên hoàn toàn ĐỘC LẬP trong 16 ngày đầu (18/09 – 03/10)?

Sở dĩ 3 thành viên có thể làm việc song song mà không bị "nghẽn cổ chai" (bottleneck) là nhờ **3 cơ chế kỹ thuật then chốt**:

1. **Bộ khung chuẩn đóng băng (Frozen Reference Stack Baseline)**:
   - Ngay từ mốc **18/09 – 20/09 (`SH-05`, `SH-06`)**, cả nhóm đã thống nhất một bộ mô hình chuẩn có sẵn:
     * *Lane Detection*: `UFLD-ResNet18` (pre-trained).
     * *Object Detection & Tracking*: `YOLOv10s` + `ByteTrack` (pre-trained official).
     * *Depth & TTC*: `Depth Anything V2 Metric Small` + `Robust Temporal TTC`.
   - Vì đã có sẵn các mô hình nền này, không ai cần chờ người khác train xong thì mình mới có cái để chạy thử.

2. **Chuẩn giao tiếp dữ liệu cố định (`FrameRecord Contract v1`)**:
   - Mọi module đều xuất/nhập dữ liệu theo chuẩn JSONL/Parquet thống nhất:
     ```json
     {
       "frame_id": 1024,
       "timestamp_seconds": 34.133,
       "lane_detection": { "lanes": [[{"x": 100, "y": 720}]], "departure_warning": false },
       "object_tracking": { "tracks": [{"track_id": 5, "bbox": [540, 320, 680, 490], "class_name": "car", "confidence": 0.91}] },
       "depth_ttc": { "ttc_seconds": 2.45, "primary_lead_distance_m": 18.2, "fcw_alert_level": "WARNING" }
     }
     ```
   - Nhờ Contract này, việc ghép nối sau này chỉ là việc "cắm và chạy" (plug-and-play).

3. **Phân tách Track dữ liệu độc lập (Isolated Data & Task Tracks)**:
   - **Triết (Track 2 - Detection & Tracking)**:
     * *Đầu vào*: Chỉ cần ảnh/video thô từ BDD100K / KITTI / Cityscapes.
     * *Độc lập*: Hoàn toàn không cần biết Quân vẽ làn xe ra sao, cũng không cần biết Khang tính khoảng cách hay TTC thế nào.
     * *Mục tiêu*: Tối ưu mAP50, mAP50-95, MOTA, IDF1 và độ trễ của riêng cụm Detection/Tracking.
   - **Khang (Track 3 - Monocular Depth & TTC Estimation)**:
     * *Đầu vào*: Ảnh RGB và Bounding Boxes.
     * *Độc lập*: Trong quá trình nghiên cứu thuật toán TTC, Khang sử dụng **Bounding Boxes từ Ground Truth** hoặc từ **YOLOv10s Reference Baseline** đã có sẵn. Khang **KHÔNG CẦN CHỜ** Triết huấn luyện xong model mới mới bắt đầu làm được.
     * *Mục tiêu*: Đánh giá sai số AbsRel, RMSE, MAE TTC và tỷ lệ cảnh báo sớm/muộn (Early/Late Alarms).
   - **Quân (Track 1 & Kiến trúc Hệ thống)**:
     * *Đầu vào*: Dữ liệu vạch kẻ đường CULane / TuSimple.
     * *Độc lập*: Tự phát triển nhánh Lane Detection và hoàn thiện khung tích hợp `IntegratedPipeline` với các Mock/Reference Adapters.

---

#### 3.5.3. Ma trận Phụ thuộc & Điểm Bàn giao (Handoff Points)

```
[18/09 - 03/10] SONG SONG HOÀN TOÀN:
  Triết (Track 2)  ─────── [Kaggle GPU T4] ───────► Tối ưu YOLOv10 / ByteTrack
  Khang (Track 3)  ─────── [Local RTX 5060 Ti] ───► Tối ưu Depth Anything V2 / TTC
  Quân  (Track 1)  ─────── [Local RTX 5060 Ti] ───► Tối ưu Lane UFLD & Pipeline Framework
                                                          │
                                                          ▼ (BÀN GIAO MÔ HÌNH: 03/10)
[04/10 - 06/10] TÍCH HỢP BẮT BUỘC:
  Triết bàn giao: best_yolo.pt ─────────┐
  Khang bàn giao: best_ttc_config.yaml ──┼──► Quân ráp vào Full IntegratedPipeline
  Quân bàn giao:  best_lane.pth ────────┘     & Chạy Benchmark chung trên 1 GPU Local
```

*Chi tiết các điểm bàn giao (Handoffs) vào ngày 03/10:*
- **Triết bàn giao cho Quân (`TR-11`)**: File trọng số `best_yolo.pt`, file cấu hình ByteTrack `tracker_config.yaml`, log kết quả screening/confirmation độc lập.
- **Khang bàn giao cho Quân (`KH-12`)**: File checkpoint/adapter Depth `best_depth.pth`, cấu hình ngưỡng lọc TTC `ttc_config.yaml`, thuật toán gán tracking-to-depth.
- **Quân nhận bàn giao (`QU-12`, `SH-07`)**: Thay thế các Reference Adapters bằng các mô hình chiến thắng của Triết và Khang, kích hoạt chạy tích hợp `IntegratedPipeline` trên tập `Integration val` (1.000 frames).

---

#### 3.5.4. Kế hoạch Phòng ngừa Rủi ro Chuyền trễ (Contingency & Fallback Strategy)

Nếu xảy ra tình huống rủi ro: **"Một thành viên bị trễ hạn, không kịp nộp mô hình tối ưu vào ngày 03/10 thì toàn bộ đồ án có bị dừng lại không?"**

- **Câu trả lời**: **KHÔNG BỊ TẮC NGHẼN.**
- **Cơ chế Fallback an toàn**:
  * Nếu Triết chưa nộp kịp `best_yolo.pt` ➔ Pipeline tích hợp của Quân tự động sử dụng **`YOLOv10s Baseline`** để tiếp tục đo lường và hoàn thành báo cáo hệ thống.
  * Nếu Khang chưa nộp kịp thuật toán Depth mới ➔ Pipeline tự động fallback về **`Depth Anything V2 Metric Small + Simple TTC`**.
  * Thành viên nộp trễ sẽ chỉ bị chấm điểm thấp ở phần nghiên cứu chuyên sâu cá nhân, nhưng **toàn bộ đồ án chung và tiến độ của các thành viên khác không bao giờ bị đình trệ.**

---

## 4. BẢNG THEO DÕI HÀNH ĐỘNG TIẾP THEO (ACTION ITEMS)

| Mốc thời gian | Hành động ưu tiên | Người phụ trách | Tiêu chí nghiệm thu (DoD) |
| :--- | :--- | :---: | :--- |
| **18/09 – 19/09** | • Tải weights pre-trained chính thức; ghi commit hash và SHA-256 vào `README.md`.<br>• Thiết lập môi trường và cấu hình 4 tài khoản Kaggle cho nhánh Detection. | Cả nhóm (`SH-05`)<br>Triết (`TR-01`) | Không sử dụng checkpoint không rõ nguồn gốc; kiểm tra GPU T4 đồng nhất trên cả 4 account. |
| **19/09 – 20/09** | Chạy kiểm thử Reference Pipeline hoàn chỉnh với real checkpoints (`UFLD-R18` + `YOLOv10s` + `ByteTrack` + `DAV2 Metric Small` + `Robust TTC`). | Cả nhóm (`SH-06`) | Xuất ra file JSONL, video demo và bảng timing latency thực tế đúng chuẩn Contract v1. |
| **21/09 – 27/09** | Đồng loạt triển khai Screening cho cả 3 nhánh chuyên sâu (Triết áp dụng Multi-Account chạy song song 3 variants). | Triết, Quân, Khang | Có đầy đủ log huấn luyện, đồ thị hàm mất mát, bảng metric sơ bộ theo đúng seed 17. |
| **28/09 – 03/10** | Triển khai Confirmation (3 seeds) và Ablation Study cho các mô hình ứng viên chiến thắng. | Triết, Quân, Khang | Bảng Pareto Trade-off, bảng sai số Mean ± Std và báo cáo bóc tách Baseline vs Proposed. |
| **04/10 – 06/10** | **Tích hợp Benchmark tập trung**: Gom checkpoint của 3 thành viên về cùng 1 GPU local (RTX 4060 / 5060 Ti) để đo toàn bộ End-to-End Latency/FPS/VRAM. | Cả nhóm (`SH-07`, `TR-11`, `QU-12`, `KH-12`) | Không so sánh khập khiễng GPU Cloud vs Local; toàn bộ bảng kết quả Full Pipeline nằm trên cùng hệ quy chiếu phần cứng. |



