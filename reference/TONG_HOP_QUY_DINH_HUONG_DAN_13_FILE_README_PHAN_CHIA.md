# TỔNG HỢP TOÀN BỘ HƯỚNG DẪN, YÊU CẦU VÀ QUY ĐỊNH KỸ THUẬT TRONG 13 TỆP README.MD THUỘC THƯ MỤC `PHÂN CHIA/`

> **Dự án**: Hệ thống hỗ trợ lái xe thời gian thực dựa trên thị giác máy tính: nhận diện làn đường, vật cản và cảnh báo va chạm (FA26AI50 / FA26AI71).  
> **Phạm vi tài liệu**: Tổng kết, phân loại và hệ thống hóa toàn bộ các quy định, giao ước và ràng buộc kỹ thuật tại 13 tệp `README.md` cùng tệp giao thức lựa chọn tích hợp [`Phân chia/integration_pipeline_selection_protocol.md`](file:///e:/KLTN-ADAS/Phân%20chia/integration_pipeline_selection_protocol.md).  
> **Ngày lập tài liệu**: 01/10/2026.

---

## MỤC LỤC

1. [Danh Mục Kiểm Kê 13 Tệp README.md và Tài Liệu Giao Thức](#1-danh-mục-kiểm-kê-13-tệp-readmemd-và-tài-liệu-giao-thức)
2. [Phần 1: Quy Định Chung Toàn Nhóm (Phân chia/README.md)](#2-phần-1-quy-định-chung-toàn-nhóm-phân-chiareadmemd)
3. [Phần 2: Giao Thức Lựa Chọn Pipeline Tích Hợp Cuối Cùng (integration_pipeline_selection_protocol.md)](#3-phần-2-giao-thức-lựa-chọn-pipeline-tích-hợp-cuối-cùng-integration_pipeline_selection_protocolmd)
4. [Phần 3: Quy Định Chuyên Sâu Từng Track (Triết, Quân, Khang)](#4-phần-3-quy-định-chuyên-sâu-từng-track-triết-quân-khang)
   - [4.1. Nhánh Triết (Object Detection & Tracking)](#41-nhánh-triết-object-detection--tracking)
   - [4.2. Nhánh Quân (Lane Perception & Architecture)](#42-nhánh-quân-lane-perception--architecture)
   - [4.3. Nhánh Khang (Metric Depth & TTC)](#43-nhánh-khang-metric-depth--ttc)
5. [Phần 4: Cơ Chế Quản Lý Môi Trường Conda & Repositories Ngoài (envs/ & external/)](#5-phần-4-cơ-chế-quản-lý-môi-trường-conda--repositories-ngoài-envs--external)
6. [Phần 5: Giải Mã Trạng Thái "Blocked" và Quy Trình Chuyển Đổi Từ Smoke Mode Sang Thực Nghiệm Thật](#6-phần-5-giải-mã-trạng-thái-blocked-và-quy-trình-chuyển-đổi-từ-smoke-mode-sang-thực-nghiệm-thật)
7. [Phần 6: Ý Nghĩa Phương Pháp Luận Đối Với Đồ Án Tốt Nghiệp](#7-phần-6-ý-nghĩa-phương-pháp-luận-đối-với-đồ-án-tốt-nghiệp)

---

## 1. DANH MỤC KIỂM KÊ 13 TỆP README.MD VÀ TÀI LIỆU GIAO THỨC

Hệ thống mã nguồn tại [`e:\KLTN-ADAS\Phân chia`](file:///e:/KLTN-ADAS/Phân%20chia) được tổ chức theo kiến trúc module hóa độc lập, gồm 13 file `README.md` và 1 file giao thức chuẩn:

| STT | Đường dẫn tệp tin | Dung lượng | Phạm vi áp dụng | Nội dung cốt lõi |
| :---: | :--- | :---: | :--- | :--- |
| 1 | [`Phân chia/README.md`](file:///e:/KLTN-ADAS/Phân%20chia/README.md) | 3.959 B | **Toàn bộ dự án** | Mục tiêu 3 full pipelines, Frozen Reference Stack, Shared files bất biến, Definition of Done. |
| 2 | [`Phân chia/integration_pipeline_selection_protocol.md`](file:///e:/KLTN-ADAS/Phân%20chia/integration_pipeline_selection_protocol.md) | 9.632 B | **Toàn bộ dự án** | Triết lý UniAD, quy trình handoff, ghép 45 tổ hợp offline, hàm mục tiêu tối ưu trên RTX 4060. |
| 3 | [`Phân chia/Triết/README.md`](file:///e:/KLTN-ADAS/Phân%20chia/Triết/README.md) | 5.176 B | **Nhánh Triết** | Lộ trình screening 50ep, confirmation 100ep, tách riêng metric Detector vs ByteTrack. |
| 4 | [`Phân chia/Triết/configs/detection/README.md`](file:///e:/KLTN-ADAS/Phân%20chia/Triết/configs/detection/README.md) | 965 B | **Nhánh Triết** | Cấu hình BDD100K 640x640, batch 16, cấm auto-download, kiểm soát data leakage. |
| 5 | [`Phân chia/Triết/envs/README.md`](file:///e:/KLTN-ADAS/Phân%20chia/Triết/envs/README.md) | 711 B | **Nhánh Triết** | Tách riêng môi trường `detection.yml`, `lane.yml`, `depth.yml`, cấm gộp repo cũ vào 1 env. |
| 6 | [`Phân chia/Triết/external/README.md`](file:///e:/KLTN-ADAS/Phân%20chia/Triết/external/README.md) | 280 B | **Nhánh Triết** | Quy định clone official repos, ghi commit hash/license, cấm commit weights vào git. |
| 7 | [`Phân chia/Quân/README.md`](file:///e:/KLTN-ADAS/Phân%20chia/Quân/README.md) | 4.849 B | **Nhánh Quân** | Nghiên cứu sâu 5 mô hình Lane trên CULane 9 scenarios, B-Spline, bảo vệ contract v1. |
| 8 | [`Phân chia/Quân/configs/detection/README.md`](file:///e:/KLTN-ADAS/Phân%20chia/Quân/configs/detection/README.md) | 965 B | **Nhánh Quân** | Bộ cọc đối chuẩn Detection reference cố định. |
| 9 | [`Phân chia/Quân/envs/README.md`](file:///e:/KLTN-ADAS/Phân%20chia/Quân/envs/README.md) | 711 B | **Nhánh Quân** | Tách riêng môi trường `lane.yml` phục vụ UFLD/LaneATT/RESA/CLRNet. |
| 10 | [`Phân chia/Quân/external/README.md`](file:///e:/KLTN-ADAS/Phân%20chia/Quân/external/README.md) | 280 B | **Nhánh Quân** | Cấm commit upstream lane checkpoints vào bundle. |
| 11 | [`Phân chia/Khang/README.md`](file:///e:/KLTN-ADAS/Phân%20chia/Khang/README.md) | 5.123 B | **Nhánh Khang** | Đánh giá 3 Depth x 4 TTC, KITTI 0 training pair $\rightarrow$ CẤM TUYÊN BỐ FINE-TUNING trước 10/10. |
| 12 | [`Phân chia/Khang/configs/detection/README.md`](file:///e:/KLTN-ADAS/Phân%20chia/Khang/configs/detection/README.md) | 965 B | **Nhánh Khang** | Bộ cọc đối chuẩn Detection reference cố định. |
| 13 | [`Phân chia/Khang/envs/README.md`](file:///e:/KLTN-ADAS/Phân%20chia/Khang/envs/README.md) | 711 B | **Nhánh Khang** | Môi trường `depth.yml` phục vụ Depth Anything V2/Metric3D/UniDepth. |
| 14 | [`Phân chia/Khang/external/README.md`](file:///e:/KLTN-ADAS/Phân%20chia/Khang/external/README.md) | 280 B | **Nhánh Khang** | Cấm commit upstream depth checkpoints vào bundle. |

---

## 2. PHẦN 1: QUY ĐỊNH CHUNG TOÀN NHÓM (`Phân chia/README.md`)

Tệp [`Phân chia/README.md`](file:///e:/KLTN-ADAS/Phân%20chia/README.md) đóng vai trò là "Hiến pháp kỹ thuật" của dự án, thiết lập các nguyên tắc vận hành tối cao:

### 2.1. Mục Tiêu Đã Chốt: Chuỗi Xử Lý End-to-End
Mỗi thành viên khi tốt nghiệp phải chạy được một pipeline hoàn chỉnh:
$$\text{Video/Image} \longrightarrow \text{Lane} \longrightarrow \text{Detection} \longrightarrow \text{Tracking} \longrightarrow \text{Metric Depth} \longrightarrow \text{TTC/Risk} \longrightarrow \text{Visualization/Artifacts}$$

### 2.2. Phân Công Chuyên Sâu & Định Nghĩa Frozen Reference Stack
- Mỗi người chỉ nghiên cứu sâu và huấn luyện/tinh chỉnh **MỘT** thành phần chuyên môn.
- Hai thành phần còn lại **bắt buộc dùng bộ cọc đối chuẩn tham chiếu đã khóa (Frozen Reference Stack)**:

| Thành viên | Thành phần chuyên sâu | Mô hình Baseline bắt buộc | Vai trò của Frozen Reference Stack |
| :--- | :--- | :--- | :--- |
| **Triết** | Detection / Tracking | `YOLOv10n`, `YOLOv10s`, `YOLOv10m` + `ByteTrack` | Dùng cố định: UFLD-R18 (Lane) + Depth Anything V2 (Depth) + Temporal TTC. |
| **Quân** | Lane Detection & Integration | `Canny-Hough`, `UFLD-R18`, `LaneATT`, `RESA`, `CLRNet` | Dùng cố định: YOLOv10s/ByteTrack + Depth Anything V2 + Temporal TTC. |
| **Khang** | Metric Depth / TTC | `Depth Anything V2`, `Metric3D`, `UniDepth` $\times$ 4 TTC methods | Dùng cố định: UFLD-R18 (Lane) + YOLOv10s/ByteTrack (Detection). |

> **Nguyên tắc bất biến**: Tuyệt đối **không được ghi đè** cấu hình hoặc checkpoint của Reference Stack khi đang thử nghiệm cải tiến module cá nhân.

### 2.3. Danh Mục Tệp Chung Bị Khóa (Cấm Tự Ý Sửa)
Các tệp và quy ước sau đây thuộc diện **bảo vệ nghiêm ngặt (Protected Files)**, một cá nhân không được tự ý sửa đổi:
- `src/adas_baselines/contracts.py` và `pipeline.py`.
- Các tập phân chia chính thức (Official Split), thứ tự lớp đối tượng, quy ước tọa độ, đơn vị đo lường và công thức của bộ đánh giá (Evaluator).
- Các cấu hình baseline đã dùng trong bảng đối chứng.
- Các cell kiểm tra contract ở đầu notebook.
- *Quy trình thay đổi*: Chỉ Quân (Lead) mới được mở đề xuất thay đổi, kèm lý do kỹ thuật, migration note và regression test; chỉ merge khi cả 3 bundle được cập nhật đồng thời.

### 2.4. Nguyên Lý Kiến Trúc: "Prediction Chuẩn Hóa Mới Là Interface"
Trích dẫn nguyên văn Mục "Output và cách ghép":
> *"Mỗi adapter trả `FrameRecord` contract v1. Ghép theo `frame_id`, timestamp, coordinates, units và null semantics. **Checkpoint không phải interface; prediction chuẩn hóa mới là interface.**"*

```text
LaneEstimate -----------------------\
Detections + track_id ---------------+--> IntegratedPipeline --> TTC/Risk --> Demo
Metric Depth -----------------------/
```
- **Ý nghĩa kỹ thuật**: Hệ thống không ép buộc 3 mô hình phải nạp cùng lúc trong cùng một process PyTorch khi làm nghiên cứu. Thay vào đó, mỗi mô hình chạy suy luận độc lập và xuất bản log chuẩn bất biến `FrameRecord v1.0` vào `artifacts/<component>/<model>/<run_id>/`. Sau đó, `IntegratedPipeline` đọc các bản ghi này để tính toán rủi ro.

### 2.5. Tiêu Chuẩn Nghiệm Thu Chung (Definition of Done - DoD)
1. Môi trường tái tạo được 100%, notebook "Restart-and-Run-All" thành công không lỗi.
2. Thí nghiệm phải chạy lại được bằng CLI/Config, không chấp nhận kết quả chỉ có ảnh chụp màn hình.
3. Có đầy đủ SHA-256 hash của manifest, random seed, commit revision, cấu hình phần cứng và dependency snapshot.
4. Báo cáo đồng thời: Accuracy ($F_1$, $mAP$, $AbsRel$), Tốc độ FPS, Độ trễ phân vị 95 ($p95\text{ latency}$), và Mức chiếm dụng VRAM đỉnh ($Peak\text{ VRAM}$).
5. Full pipeline replay xuất video và file `frames.jsonl` tự động, không can thiệp thủ công.

---

## 3. PHẦN 2: GIAO THỨC LỰA CHỌN PIPELINE TÍCH HỢP CUỐI CÙNG (`integration_pipeline_selection_protocol.md`)

Tệp giao thức này giải quyết bài toán cốt lõi: **Làm sao chọn ra được bộ ba mô hình tốt nhất cho toàn hệ thống?**

### 3.1. Triết Lý UniAD: "Standalone Winner Chưa Chắc Là System Winner"
- Một mô hình đứng đầu khi chạy độc lập chưa chắc ghép lại đã tạo nên hệ thống an toàn nhất:
  - Detector có $mAP$ cao nhưng Bounding Box bị rung lắc (jitter) theo thời gian sẽ phá hỏng việc tính đạo hàm vận tốc tương đối $v_{rel}$ của module TTC.
  - Depth model có $AbsRel$ tổng thể tốt nhưng sai số lớn ở cự ly gần ($< 15\text{ m}$) sẽ làm mất khả năng phanh khẩn cấp.
  - Lane model có $F_1$ cao nhưng nhận nhầm làn của xe mình (Ego-lane) sẽ kích hoạt phanh ma cho xe ở làn bên cạnh.
  - Mô hình quá nặng làm tụt FPS sẽ triệt tiêu thời gian phản ứng an toàn (Warning Lead Time).
- Vì vậy, bài toán tích hợp phải giải quyết hiện tượng **tích lũy sai số (accumulative errors)** và đánh giá theo mục tiêu cảnh báo va chạm thực tế.

### 3.2. Đánh Giá Pareto Frontier (Shortlist Ứng Viên)
Mỗi track sàng lọc ra 2 – 3 ứng viên tiêu biểu:
- **`Accurate`**: Mô hình có độ chính xác cao nhất (CLRNet / YOLOv10m / Metric3D).
- **`Fast`**: Mô hình có tốc độ cao nhất (UFLDv2 / YOLOv10n / Depth Anything V2 Small).
- **`Balanced`**: Mô hình nằm trên điểm ngọt đường biên Pareto (LaneATT / YOLOv10s / Depth Anything V2 Small).

### 3.3. Cơ Chế Ghép 45 Tổ Hợp Offline (Offline Combination Matrix)
- Toàn bộ baseline tạo ra tối đa:
  $$\mathbf{5 \text{ Lane models} \times 3 \text{ Detectors} \times 3 \text{ Depth models} = 45 \text{ tổ hợp}}$$
- **Giải pháp tiết kiệm tài nguyên GPU**: Mỗi mô hình chỉ cần chạy suy luận đúng **1 LẦN** trên tập `00_SHARED_INTEGRATION` và xuất file dự đoán chuẩn hóa. Sau đó, bộ đánh giá tích hợp (Integration Evaluator) sẽ đọc các file JSONL này và chạy thuật toán TTC/Risk ngoại tuyến (offline) để quét hết 45 tổ hợp mà không cần tốn thêm 1 giây GPU nào!

### 3.4. Hàm Mục Tiêu Tối Ưu Hóa Hệ Thống
Pipeline "tốt nhất" được lựa chọn dựa trên bài toán tối ưu có ràng buộc:
$$\begin{aligned}
\text{Maximize:} \quad & \text{Dangerous-Event Recall (Tỷ lệ phát hiện tình huống nguy hiểm)} \\
\text{Subject to:} \quad & \text{False Alarms per minute} \le \text{Ngưỡng cho phép} \\
& p95 \text{ End-to-End Latency} \le \text{Ngân sách chu kỳ khung hình} \\
& \text{Peak VRAM} \le 8.0 \text{ GB (trên laptop RTX 4060)}
\end{aligned}$$

---

## 4. PHẦN 3: QUY ĐỊNH CHUYÊN SÂU TỪNG TRACK (TRIẾT, QUÂN, KHANG)

### 4.1. Nhánh Triết (Object Detection & Tracking)
- **Tệp quy định**: [`Phân chia/Triết/README.md`](file:///e:/KLTN-ADAS/Phân%20chia/Triết/README.md) & [`configs/detection/README.md`](file:///e:/KLTN-ADAS/Phân%20chia/Triết/configs/detection/README.md).
- **Quy định huấn luyện**:
  - Giai đoạn `Screening`: YOLOv10n/s/m trên BDD100K, kích thước ảnh $640 \times 640$, effective batch 16, tối đa **50 epochs**, `patience: 10`, `seed: 17`.
  - Giai đoạn `Confirmation`: 2 ứng viên xuất sắc nhất, tối đa **100 epochs**, `patience: 15`, seeds `17/29/43`.
- **Ràng buộc kiểm soát**:
  - Tách bạch chỉ số: Báo cáo chỉ số Detector ($mAP_{50}$, $mAP_{50-95}$, class recall) riêng trước khi bật ByteTrack.
  - Chỉ số Tracking: Báo cáo $HOTA$, $IDF_1$, $MOTA$, và phân tích hiện tượng nhảy ID (ID switches).
  - Nghiêm cấm lấy benchmark từ blog, cấm auto-download weights; checkpoint phải lưu local có hash SHA-256.

### 4.2. Nhánh Quân (Lane Perception & Master Architecture)
- **Tệp quy định**: [`Phân chia/Quân/README.md`](file:///e:/KLTN-ADAS/Phân%20chia/Quân/README.md).
- **Quy định nghiên cứu**:
  - Đánh giá 5 mô hình: `Canny-ROI-Hough` (sanity baseline, không train), `UFLD-R18` (reference), `LaneATT`, `RESA`, `CLRNet`.
  - Tuân thủ nghiêm ngặt giao thức CULane chính thức: 88.880 ảnh train, 9.675 ảnh val, 34.680 ảnh test qua **9 kịch bản** (Normal, Crowd, Night, No line, Crossroad, Shadow, Arrow, Highlight, Curve).
  - Cấm tự ý chia lại tập dữ liệu (random-resplit) hoặc thay đổi kích thước ảnh không scale tọa độ.
- **Ràng buộc tích hợp**:
  - Chuyển đổi đầu ra sang `LaneEstimate` phục vụ trích xuất Ego-path.
  - Triển khai thuật toán làm mịn **B-Spline curve smoothing** và cảnh báo lệch làn **LDW ISO 17361**.
  - Đảm bảo toàn bộ Master Pipeline chạy ổn định dưới $2.5\text{ GB}$ VRAM.

### 4.3. Nhánh Khang (Metric Depth & TTC)
- **Tệp quy định**: [`Phân chia/Khang/README.md`](file:///e:/KLTN-ADAS/Phân%20chia/Khang/README.md).
- **Quy định nghiên cứu & Ràng buộc cấm kỵ**:
  - Bộ dữ liệu KITTI Depth hiện có: 1.000 labeled validation, 500 test unlabeled, **0 training pairs**.
  - ⛔ **QUY ĐỊNH CẤM KỴ TUYỆT ĐỐI**: *"Trước 10/10, dùng official pretrained depth checkpoints. **Không tuyên bố fine-tuning nếu training pairs chưa được bổ sung và kiểm định.**"*
  - Đánh giá đủ **ma trận 12 tổ hợp**: 3 Depth models (`Depth Anything V2`, `Metric3D`, `UniDepth`) $\times$ 4 TTC methods (`finite_difference`, `linear_regression`, `theil_sen`, `kalman_constant_velocity`).
- **Ràng buộc an toàn**:
  - Không được trộn lẫn giữa Metric Depth (mét) và Relative Depth ($[0, 1]$).
  - Phải tính độ sâu vật thể theo giá trị trung vị: $d_{obj} = \text{median}(Z[bbox])$.
  - Khi xe không tiếp cận ($v_{rel} \le 0$), trường `ttc_seconds` phải trả về `null` và có mã `reason` giải thích hợp lệ theo contract.

---

## 5. PHẦN 4: CƠ CHẾ QUẢN LÝ MÔI TRƯỜNG CONDA & REPOSITORIES NGOÀI (`envs/` & `external/`)

Các file `envs/README.md` và `external/README.md` trong cả 3 nhánh giải thích rõ cách cô lập phụ thuộc:

### 5.1. Quy Định Môi Trường Conda (`envs/README.md`)
- **Nguyên tắc cô lập**: Dự án không cố gộp tất cả các thư viện của các nghiên cứu cũ vào một môi trường Python duy nhất vì sẽ gây xung đột phiên bản CUDA/PyTorch nghiêm trọng.
- **Phân tách 4 môi trường riêng biệt**:
  ```bash
  conda env create -f envs/lane.yml       # Dành cho UFLD, LaneATT, CLRNet
  conda env create -f envs/detection.yml  # Dành cho YOLOv10 và ByteTrack
  conda env create -f envs/depth.yml      # Dành cho Depth Anything V2, Metric3D
  conda env create -f envs/carla-windows.yml # Dành cho giả lập CARLA trên Windows
  ```
- Sau khi kích hoạt môi trường tương ứng, cài đặt gói lõi bằng lệnh:
  ```bash
  python -m pip install -e .
  ```

### 5.2. Quy Định Quản Lý Mã Nguồn Ngoài (`external/README.md`)
- **Quy tắc bảo vệ Repository**:
  > *"Clone repository chính thức vào đây, ghi exact commit/tag, license, checkpoint SHA-256 và command đã kiểm chứng. Không dùng fork hoặc notebook bên thứ ba làm research evidence. **Không commit upstream source/checkpoint vào bundle.**"*
- **Mục đích**:
  - Giữ cho kho mã nguồn đồ án luôn gọn nhẹ ($< 50\text{ MB}$), không bị phình to bởi hàng Gigabyte trọng số nơ-ron.
  - Đảm bảo tính minh bạch học thuật (Academic Integrity): Mọi mô hình bên ngoài đều phải dẫn chiếu đúng mã commit gốc từ tác giả bài báo (Paper author).

---

## 6. PHẦN 5: GIẢI MÃ TRẠNG THÁI "BLOCKED" VÀ QUY TRÌNH CHUYỂN ĐỔI TỪ SMOKE MODE SANG THỰC NGHIỆM THẬT

Khi mở các tệp cấu hình YAML trong `Phân chia/`:
- `ufld.yaml`: `"readiness": {"status": "blocked", "reason": "Pin a reviewed revision and configure local repository, checkpoint, and command values."}`
- `depth_anything_v2_metric.yaml`: `"revision": "PIN_BEFORE_TRAINING"`, `"command": []`
- `02_detection_baselines.ipynb`: `SMOKE_ONLY = True`, `checkpoint_ready: False`.

### Nguyên Nhân Kỹ Thuật:
Thư mục `Phân chia/` được thiết kế dưới dạng **Khung dự án sạch (Clean Architecture Template / Fail-Closed System)**:
- Hệ thống áp dụng cơ chế **Fail-Closed**: Nếu một thành viên chưa chuẩn bị trọng số hoặc chưa kiểm định đường dẫn dữ liệu, code sẽ tự động chặn lại (blocked) hoặc chuyển sang chế độ Smoke test với dữ liệu giả lập để kiểm tra cú pháp, ngăn chặn việc code tự động tải linh tinh từ internet hoặc chạy ra số liệu sai lệch mà không hay biết.

### Quy Trình 4 Bước Chuẩn Hóa Để Chuyển Sang Chạy Thật (Unblock):
Để chuyển từ Smoke Test sang chạy thực nghiệm thật mang đầy đủ giá trị khoa học, mỗi thành viên thực hiện đúng 4 bước:

```mermaid
graph LR
    B1["Bước 1: Chuẩn bị Weights<br>(Tải file .pt / .pth local có SHA-256)"] --> B2["Bước 2: Sửa file YAML<br>(Điền đường dẫn và commit hash)"]
    B2 --> B3["Bước 3: Unblock Config<br>(Đổi status: configured, tắt SMOKE_ONLY)"]
    B3 --> B4["Bước 4: Chạy Thực Nghiệm<br>(Nạp GPU, xuất frames.jsonl thật)"]
```

1. **Bước 1 (Chuẩn bị Checkpoint)**: Tải file trọng số thật đặt vào thư mục cục bộ (ví dụ: `weights/yolov10s.pt`, `weights/ufldv2_r18.pth`, `checkpoints/depth_anything_v2_metric_outdoor_small.pth`).
2. **Bước 2 (Cập nhật Config YAML)**: Điền đường dẫn file trọng số thật và commit hash của official repo vào file YAML tương ứng.
3. **Bước 3 (Tháo gỡ trạng thái Blocked)**:
   - Sửa `"readiness": {"status": "configured"}`.
   - Trong notebook: Đặt `SMOKE_ONLY = False` để kích hoạt việc nạp weights vào bộ nhớ GPU.
4. **Bước 4 (Xuất bản Artifacts)**: Chạy pipeline trên chuỗi ảnh thật, xuất log `frames.jsonl` vào thư mục `artifacts/<component>/<model>/<run_id>/`.

---

## 7. PHẦN 6: Ý NGHĨA PHƯƠNG PHÁP LUẬN ĐỐI VỚI ĐỒ ÁN TỐT NGHIỆP

Toàn bộ 13 tệp `README.md` này chứng minh đồ án được xây dựng dựa trên các tiêu chuẩn kỹ thuật cực kỳ chặt chẽ:

1. **Tính Tái Lập Tuyệt Đối (100% Reproducibility)**:
   Bất kỳ ai (từ Giảng viên phản biện đến sinh viên khóa sau) khi clone repo về, chỉ cần làm đúng theo `README.md`, cài đúng file môi trường `.yml`, kiểm tra đúng mã băm SHA-256 của dataset và checkpoint thì đều chạy ra kết quả số liệu giống hệt 100%.
2. **Chống Rò Rỉ Dữ Liệu Học Thuật (Zero Data Leakage)**:
   Quy định cấm dùng tập test để tinh chỉnh siêu tham số, cấm xáo trộn dữ liệu tự do giữa train/val/test, giúp kết quả báo cáo có giá trị khoa học thực sự, không phải "học vẹt".
3. **Phân Định Công Bằng Trong Đánh Giá (Fair Comparison Protocol)**:
   Tất cả các mô hình trong cùng một track đều bị ép buộc phải chạy trên cùng một kích thước ảnh, cùng một ngân sách phần cứng và cùng một bộ đánh giá (Evaluator) thống nhất.
4. **Cơ Sở Vững Chắc Cho Master Pipeline**:
   Nhờ có 13 file README này chuẩn hóa toàn bộ đầu vào/đầu ra qua `FrameRecord v1.0`, việc ghép nối Master Pipeline ở giai đoạn cuối sẽ diễn ra trơn tru mà không bao giờ gặp lỗi xung đột định dạng dữ liệu giữa các thành viên.
