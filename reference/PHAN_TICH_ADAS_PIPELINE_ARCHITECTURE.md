# PHÂN TÍCH CHUYÊN SÂU: KIẾN TRÚC DÒNG DỮ LIỆU (DATAFLOW) VÀ PHÂN TÁCH VẬT LÝ HỆ THỐNG ADAS PIPELINE
**Tài liệu kỹ thuật đối chiếu mã nguồn thực tế trong `Phân chia/` và chuẩn hóa lưu đồ hệ thống phục vụ bảo vệ đồ án**

* **Mã đề cương nghiên cứu**: FA26AI50  
* **Tên đề tài**: Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance  
* **Giảng viên hướng dẫn (Mentors)**: Thầy Nguyễn Xuân Huy & Thầy Nguyễn Quốc Trung  
* **Sinh viên thực hiện**: Nguyễn Trần Minh Quân (Leader), Nguyễn Minh Triết, Đỗ Khang  
* **Tài liệu căn cứ**:
  - Hồ sơ đề cương đăng ký: [FA26AI50...md](file:///e:/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md)
  - Quy ước phân chia nhiệm vụ và mã nguồn nội bộ: [Phân chia/README.md](file:///e:/KLTN-ADAS/Phân%20chia/README.md)
  - Giao thức tuyển chọn pipeline tích hợp: [Phân chia/integration_pipeline_selection_protocol.md](file:///e:/KLTN-ADAS/Phân%20chia/integration_pipeline_selection_protocol.md)
  - Trang trình chiếu tương tác: [adas_pipeline_architecture.html](file:///e:/KLTN-ADAS/reference/adas_pipeline_architecture.html)

---

## 1. ĐÁNH GIÁ MÂU THUẪN GIỮA SƠ ĐỒ SLIDE HTML CŨ VÀ LUỒNG DỮ LIỆU KỸ THUẬT CHUẨN

Khi đối chiếu giữa sơ đồ luồng dữ liệu kỹ thuật chuẩn (Hình 1) và sơ đồ giao diện trên slide HTML ban đầu (Hình 2), nhóm nhận diện rõ 4 điểm sai lệch nghiêm trọng về mặt bản chất kỹ thuật:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│              4 LỖ HỔNG SAI LỆCH LUỒNG DỮ LIỆU TRÊN SLIDE HTML BAN ĐẦU                  │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │
        ┌───────────────────────────────────┼───────────────────────────────────┐
        ▼                                   ▼                                   ▼
┌──────────────────────┐        ┌──────────────────────┐        ┌──────────────────────┐
│ 1. NHỒI TTC VÀO DAv2 │        │ 2. XÓA BỎ TẦNG GHÉP  │        │ 3. NHẬP NHẰNG ISO    │
│  (ẢO GIÁC TOÁN HỌC)  │        │  (SPATIAL-TEMPORAL)  │        │ (15623 vs 17361)     │
├──────────────────────┤        ├──────────────────────┤        ├──────────────────────┤
│HTML vẽ DAv2 tự tính  │        │HTML nhảy cóc từ AI   │        │HTML nhồi LDW vào     │
│TTC = dZ/dt. Nhưng    │        │sang Fusion, che giấu │        │ISO 15623 (chuẩn FCW),│
│không có Bbox & Track │        │hoàn toàn Box-to-Depth│        │trong khi LDW thuộc về│
│ID thì làm sao tính?  │        │và In-Path Filtering. │        │chuẩn riêng ISO 17361.│
└──────────────────────┘        └──────────────────────┘        └──────────────────────┘
```

1. **Ngộ nhận khi nhồi TTC vào khối Depth Anything V2**:
   - Depth Anything V2 là một mô hình học sâu chỉ sinh ra **bản đồ độ sâu điểm ảnh (Dense Depth Map)**. Bản thân nó hoàn toàn không có khái niệm vật thể hay danh tính.
   - Để tính vận tốc tương đối $v_z = \frac{dZ}{dt}$ và chỉ số $\text{TTC} = \frac{Z}{v_z}$, hệ thống **bắt buộc phải có Track ID từ ByteTrack** để theo dõi một chiếc xe qua chuỗi thời gian, kết hợp Bounding Box để trích xuất cự ly trung vị. Vẽ DAv2 tự tính TTC là sai lệch thứ tự phụ thuộc dữ liệu.
2. **Gộp nhầm ByteTrack vào chung khối với YOLOv10s**:
   - `YOLOv10s` thuộc tầng **Perception Backbone** (xử lý không gian tĩnh trên 1 frame ảnh).
   - `ByteTrack` thuộc tầng **Spatial-Temporal Association** (xử lý liên kết động học theo thời gian bằng bộ lọc Kalman).
3. **"Hộp đen hóa" bước liên kết không - thời gian**:
   - Slide cũ nhảy cóc từ 3 mô hình sang một khối tím `Contract Fusion (FrameRecord v1.0)`, che giấu hoàn toàn giải thuật then chốt: `Box-to-Depth ROI Associator` và `In-Path Vehicle Classifier`.
4. **Nhập nhằng tiêu chuẩn an toàn ô tô quốc tế**:
   - **ISO 15623** là tiêu chuẩn dành riêng cho **Cảnh báo Va chạm Phía trước (FCW)**.
   - **ISO 17361** là tiêu chuẩn độc lập dành cho **Cảnh báo Chệch Làn đường (LDW)**.
   - Nhánh Lane (UFLDv2) truyền thẳng tín hiệu sang LDW Engine một cách độc lập (Decoupled), không phụ thuộc vào xe cộ hay độ sâu.

---

## 2. SƠ ĐỒ LƯU ĐỒ KIẾN TRÚC MỚI (CHUẨN HOÁ 5 CỘT & PHÂN TÁCH VẬT LÝ ĐỘC LẬP)

Để thể hiện chính xác dòng dữ liệu thực tế, hệ thống được tinh chỉnh thành **5 cột ngang** tối ưu không gian hiển thị, loại bỏ thanh footer để mở rộng không gian, và sắp xếp vị trí các khối rủi ro (Risk Engines) chuẩn xác theo dòng thông tin:
* **Hàng trên cùng (Nhánh Làn & LDW)**: Tín hiệu từ `Lane Slicing (UFLDv2)` chạy **thẳng tắp qua hành lang trên cùng** sang `LDW Engine (ISO 17361)`, hoàn toàn độc lập, không cắt ngang qua bất kỳ khối vật thể hay độ sâu nào.
* **Hàng giữa & dưới (Nhánh Vật thể, Độ sâu & FCW)**: `FCW Engine (ISO 15623)` đặt ở dưới, đón nhận sự **hội tụ của cả 2 khối**:
  1. Cờ định danh làn `in_ego_path = True / False` từ khối `In-Path Filter` (để gạt bỏ xe làn ngoài).
  2. Khoảng cách metric $Z$, vận tốc tiếp cận $v_z$, và $TTC = \frac{-Z}{v_z}$ từ khối `ByteTrack + ROI Depth`.
  *(Khối `In-Path Filter` đơn thuần chỉ lọc hình học toạ độ làn, không có chiều sâu metric nên không thể tự tính toán cảnh báo FCW nếu thiếu `ByteTrack + ROI Depth`).*

```
[ CỘT 1: INGEST ]     [ CỘT 2: 3 MODELS ]          [ CỘT 3: SPATIAL-TEMPORAL ]        [ CỘT 4: RISK ENGINES ]       [ CỘT 5: HUD ]
┌───────────────┐     ┌──────────────────────┐
│ Camera Ingest │     │ 🛣️ Lane Slicing       │───(Tín hiệu vạch làn trực tiếp)───────►┌──────────────────────┐     ┌─────────────┐
└───────┬───────┘     │    (UFLDv2 R-18)     │────┐                                   │ 🛣️ LDW Engine        │────►│             │
        │             └──────────────────────┘    │                                   │    (ISO 17361)       │     │             │
        ▼                                         ▼                                   └──────────────────────┘     │             │
┌───────────────┐     ┌──────────────────────┐ ┌──────────────────────┐                                            │             │
│ Preproc & Disp│────►│ 🚗 Object Detect     │─┴►│ 🚘 In-Path Filter    │──(in_ego_path)──┐                        │ Cockpit HUD │
│ (Pinned Buffer│─┬──►│    (YOLOv10s)        │──┐│ (Lane/BBox Corridor) │                 │                        │ (Live Overlay│
└───────────────┘ │   └──────────────────────┘  │└──────────────────────┘                 ▼                        │  AR & Sound)│
                  │                             ▼                                     ┌──────────────────────┐     │             │
                  │   ┌──────────────────────┐ ┌──────────────────────┐               │ 🎯 FCW Engine        │────►│             │
                  └──►│ 📏 Metric Depth      │─┴►│ 🎯 ByteTrack + ROI   │──(TTC & Z)─────►│    (ISO 15623)       │     │             │
                      │    (DA-V2 Metric)    │  │ (ID + Depth + Speed) │               └──────────────────────┘     └─────────────┘
                      └──────────────────────┘  └──────────────────────┘
```

---

## 3. RÀ SOÁT ĐỐI CHIẾU THỰC TẾ 100% MÃ NGUỒN TRONG THƯ MỤC `Phân chia/`

Kiểm tra tỉ mỉ toàn bộ mã nguồn tại [Phân chia/Triết/src/adas_baselines/](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/) (dùng chung cho cả 3 thành viên theo quy ước tại [Phân chia/README.md](file:///e:/KLTN-ADAS/Phân%20chia/README.md)):

### 3.1. Khối `🛣️ UFLDv2 Lane Slicing` (Phân hệ của Quân)
* **Code của chính nó**:
  - `ExternalLaneAdapter` tại [lane/external.py (Dòng 105–170)](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/lane/external.py#L105-L170): Wrapper gọi inference UFLDv2 (ResNet-18) hoặc CLRNet trên CULane.
  - `CannyRoiHoughAdapter` tại [lane/canny_hough.py (Dòng 95–160)](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/lane/canny_hough.py#L95-L160): Baseline Canny-Hough nội bộ bằng OpenCV.
* **Code liên kết tín hiệu (Interfaces)**:
  - Tín hiệu **(A)** và **(B)** xuất ra contract `LaneEstimate` tại [contracts.py (Dòng 240–280)](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/contracts.py#L240-L280), bao gồm: mảng điểm `left`, `right`, và độ tin cậy `confidence`.

### 3.2. Khối `🚗 YOLOv10s Detection` (Phân hệ của Triết)
* **Code của chính nó**:
  - `UltralyticsDetectorAdapter` tại [detection/external.py (Dòng 73–138)](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/detection/external.py#L73-L138): Tích hợp engine `ultralytics`, nạp trọng số `yolov10s.pt`, thực thi NMS-Free detection trên 10 lớp BDD100K.
* **Code liên kết tín hiệu (Interfaces)**:
  - Tín hiệu **(C)** xuất ra danh sách các đối tượng contract `Detection` tại [contracts.py (Dòng 90–135)](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/contracts.py#L90-L135), bao gồm: `bbox` $[x_1, y_1, x_2, y_2]$, `class_id`, `label`, `confidence`.

### 3.3. Khối `📏 Depth Anything V2` (Phân hệ của Khang)
* **Code của chính nó**:
  - `ExternalDepthAdapter` tại [depth/external.py (Dòng 79–110)](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/depth/external.py#L79-L110): Wrapper thực thi mô hình Foundation Depth Anything V2 ViT-S Metric Depth.
* **Code liên kết tín hiệu (Interfaces)**:
  - Tín hiệu **(D)** xuất ra đối tượng contract `DepthArtifact` tại [contracts.py (Dòng 140–185)](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/contracts.py#L140-L185), lưu ma trận độ sâu điểm ảnh hệ mét (`.npy`/`.npz`) với thuộc tính `scale_type="metric"`, `units="m"`.

### 3.4. Khối `ByteTrack & Box-to-Depth ROI Associator` (Tầng Liên kết Không - Thời gian)
* **Code của chính nó**:
  - **Phần ByteTrack**: `UltralyticsByteTrackAdapter` tại [detection/external.py (Dòng 139–152)](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/detection/external.py#L139-L152): Gọi `model.track(..., tracker="bytetrack.yaml", persist=True)` để gán `track_id` duy nhất xuyên suốt thời gian.
  - **Phần Box-to-Depth**: Trong `notebooks/03_depth_ttc_baselines.ipynb` và unit test `test_pipeline.py`: Cắt vùng ma trận depth theo tọa độ BBox, áp dụng phép lấy trung vị `median()` để trích xuất cự ly mét ổn định `distance_m`.
* **Code liên kết tín hiệu**:
  - Ghép nối BBox từ **(C)** và Depth Map từ **(D)** để tạo thành danh sách đối tượng: `[Track_ID, BBox, Distance_Z]`.

### 3.5. Khối `In-Path Vehicle Filter` (Lọc Xe Mục Tiêu Trong Làn Xe Chủ - Phục vụ FCW)
* **Bản chất khoa học & Phạm vi trách nhiệm**:
  - Khối này kiểm tra: **XE MỤC TIÊU PHÍA TRƯỚC (TARGET OBSTACLE) có đang nằm trong hành lang di chuyển của xe mình hay không**.
  - **Đầu vào bắt buộc**: Cần đồng thời cả **Vạch kẻ làn (từ UFLDv2)** VÀ **Bounding Box của xe phía trước (từ YOLOv10s)**.
  - Thuật toán: So sánh điểm tiếp đất của BBox $[x_{bottom}, y_{bottom}]$ với toạ độ 2 vạch biên `left_polyline` và `right_polyline`.
  - **Đầu ra**: Gán cờ `in_ego_path = True / False` cho từng mục tiêu trong contract `RiskAssessment` ([contracts.py Dòng 306 & 321](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/contracts.py#L306-L321)).
  - **Mục đích duy nhất**: Làm điều kiện chặn (Gating Condition) cho `FCW Engine` ([depth/ttc.py Dòng 142](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/depth/ttc.py#L142)): Nếu `in_ego_path == False` (xe ở làn bên cạnh hoặc đi ngược chiều) $\rightarrow$ FCW trả về `"safe"`, tuyệt đối **không phanh oan**.
  - **Lưu ý tối quan trọng**: Khối này **KHÔNG đo đạc xe chủ có lệch làn hay không**, và không liên quan gì đến tính năng LDW.

### 3.6. Khối `🎯 FCW Engine (ISO 15623)` (Cảnh báo Va chạm Phía trước)
* **Code của chính nó**:
  - Đã được lập trình hoàn chỉnh $100\%$ trong tệp [depth/ttc.py](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/depth/ttc.py):
    1. Hàm `estimate_ttc()` ([Dòng 43–85](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/depth/ttc.py#L43-L85)): Hỗ trợ 4 phương pháp tính vận tốc tiếp cận $v_z$ và thời gian va chạm $\text{TTC} = \frac{Z}{v_z}$ (`finite_difference`, `linear_regression`, `theil_sen`, `kalman_constant_velocity`).
    2. Hàm `classify_warning()` ([Dòng 126–155](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/depth/ttc.py#L126-L155)): Phân loại cảnh báo chuẩn ISO 15623:
       - `safe`: Khi xe không nằm trong làn (`in_ego_path == False`) hoặc $\text{TTC} > 3.0\text{s}$.
       - `caution`: Khi $1.5\text{s} < \text{TTC} \le 3.0\text{s}$.
       - `warning` (Phanh khẩn): Khi $\text{TTC} \le 1.5\text{s}$ hoặc khoảng cách $Z \le 3.0\text{m}$.
* **Tín hiệu đầu ra (G)**: Xuất ra contract `RiskAssessment` gửi thẳng sang HUD để kích hoạt banner đỏ.

### 3.7. Khối `🛣️ LDW Engine (ISO 17361)` (Cảnh báo Chệch Làn đường của Xe Chủ)
* **Bản chất khoa học & Tính độc lập tuyệt đối (Decoupled)**:
  - Khối này kiểm tra: **CHÍNH CHIẾC XE MÌNH (EGO-VEHICLE) có đang lạng lái đè lên vạch làn hay không**.
  - **Đường truyền trực tiếp**: Nhận tín hiệu trực tiếp từ `Lane Slicing (UFLDv2)` qua đường cao tốc trên cao (Overhead Highway), hoàn toàn không qua Object Detection hay In-Path Vehicle Filter.
  - **Chứng minh thực tế**: Khi xe chạy một mình trên đường vắng không có xe phía trước (Zero Obstacles / BBoxes = []), hệ thống LDW vẫn phải cảnh báo bình thường nếu tài xế ngủ gật chệch làn. Nếu LDW phụ thuộc vào khối lọc xe thì khi đường vắng LDW sẽ tê liệt!
  - Thuật toán: Dựa trên khoảng cách từ tâm camera xe chủ $X_{center}$ đến 2 vạch làn để tính độ lệch tâm `lateral_offset_m` và thời gian cắt vạch `TLC`: khi $|Offset| > 0.45\text{m}$ hoặc $TLC < 1.0\text{s}$, kích hoạt cảnh báo chệch làn độc lập.
* **Tín hiệu đầu ra (H)**: Gửi trạng thái cảnh báo lệch làn sang HUD để nháy vệt làn và rung vô lăng.

### 3.8. Khối `Cockpit Live HUD & Bàn giao Artifacts` (Tích hợp & Nghiệm thu)
* **Code của chính nó**:
  - `IntegratedPipeline` và `merge_frame_records()` tại [pipeline.py (Dòng 16–98)](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/pipeline.py#L16-L98): Đóng gói toàn bộ kết quả thành `FrameRecord`.
  - `artifacts.py` ([src/adas_baselines/artifacts.py](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/artifacts.py)): Trích xuất trọn bộ `frames.jsonl`, `summary.json`, `frames.csv` phục vụ chấm điểm khóa luận.

---

### BẢNG TỔNG KẾT RÀ SOÁT MÃ NGUỒN TRONG `Phân chia/`:

| Khối trên Sơ đồ | Tệp mã nguồn thực tế trong `Phân chia/` | Hàm / Class đảm nhiệm chính | Trạng thái hiện tại trong Repo |
| :--- | :--- | :--- | :--- |
| **UFLDv2 Lane Slicing** | `src/adas_baselines/lane/external.py`<br>`lane/canny_hough.py` | `ExternalLaneAdapter`<br>`CannyRoiHoughAdapter` | Đã có adapter, chạy được baseline Canny nội bộ & command line wrapper. |
| **YOLOv10s Detection** | `src/adas_baselines/detection/external.py` | `UltralyticsDetectorAdapter` | Đã hoàn thiện 100%, tích hợp Ultralytics YOLOv10. |
| **Depth Anything V2** | `src/adas_baselines/depth/external.py` | `ExternalDepthAdapter` | Đã có adapter command line wrapper cho checkpoint metric. |
| **ByteTrack Tracking** | `src/adas_baselines/detection/external.py` | `UltralyticsByteTrackAdapter` | Đã hoàn thiện, gọi `bytetrack.yaml` gán `track_id`. |
| **Box-to-Depth ROI** | `src/adas_baselines/depth/ttc.py`<br>`notebooks/03_depth_ttc_baselines.ipynb` | `estimate.distance_m`, phép lấy `median()` trên depth crop | Đã có code giải thuật trong notebook & unit test. |
| **In-Path Filter** | `src/adas_baselines/contracts.py`<br>`src/adas_baselines/depth/ttc.py` | `RiskAssessment.in_ego_path`<br>Hàm `classify_warning(in_ego_path=...)` | Đã có trường contract và logic rẽ nhánh điều kiện. |
| **FCW Engine (ISO 15623)**| `src/adas_baselines/depth/ttc.py` | `estimate_ttc()`, `_kalman_velocity()`, `classify_warning()` | **Hoàn chỉnh 100%**, có đầy đủ công thức toán và 4 phương pháp tính. |
| **LDW Engine (ISO 17361)**| `src/adas_baselines/contracts.py` | `LaneEstimate.confidence`, `lateral_offset` | Đã có hợp đồng dữ liệu, chạy độc lập từ vạch làn. |
| **Tích hợp & Bàn giao** | `src/adas_baselines/pipeline.py`<br>`src/adas_baselines/artifacts.py` | `IntegratedPipeline`, `merge_frame_records()`, `export_artifacts()` | **Hoàn chỉnh 100%**, đã có unit test kiểm thử toàn diện. |

---

## 4. QUY CÁCH CHUYỂN ĐỔI BỐ CỤC LÊN SUB-PAGE `adas_pipeline_architecture.html`

1. **Phân tách vật lý các khối theo chiều dọc (Vertical Separation)**:
   - Cột 2 (Perception Backbones): Bỏ container bao quanh liền khối. Tách thành **3 card độc lập** (`cardLane`, `cardDetect`, `cardDepth`) với khoảng cách đệm `gap: 14px`.
   - Cột 3 (Spatial-Temporal Association): Gồm **2 card độc lập** (`cardInPath` và `cardBoxDepth`) với khoảng cách đệm `gap: 14px`.
   - Cột 4 (Risk Engines): Tách thành **2 card độc lập** (`cardFCW` chuẩn ISO 15623 và `cardLDW` chuẩn ISO 17361) với khoảng cách đệm `gap: 14px`.
2. **Hệ thống Dây Tín hiệu Động (SVG Connecting Bus Layer)**:
   - Đường tín hiệu `UFLDv2`: Rẽ 2 nhánh rõ ràng — 1 nhánh vào `In-Path Filter` và 1 nhánh chạy thẳng xuống `LDW Engine`.
   - Đường tín hiệu `YOLOv10s` và `Depth Anything V2`: Cùng hội tụ vào `ByteTrack & Box-to-Depth ROI`.
   - Đường tín hiệu `FCW` và `LDW`: Cùng hội tụ vào `Cockpit Live HUD`.
3. **Cập nhật Inspector Panel**:
   - Khi người dùng click vào bất kỳ card nào trên giao diện web, modal inspector bên phải sẽ hiển thị chính xác: đường dẫn tệp mã nguồn trong `Phân chia/`, tên class/hàm chịu trách nhiệm, thông số latency p95 và hợp đồng dữ liệu tương ứng.

---
*Tài liệu được lưu trữ làm căn cứ đối thoại kỹ thuật và chuẩn hóa kiến trúc hệ thống phục vụ các mốc đánh giá Review đồ án tốt nghiệp KLTN-ADAS.*
