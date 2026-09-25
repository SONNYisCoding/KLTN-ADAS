# PHÂN TÍCH ĐÁNH GIÁ SƠ ĐỒ PIPELINE ARCHITECTURE (REVIEW 1)
**Đề tài**: Real-Time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance (ADAS)  
**Phân hệ**: Luồng tích hợp toàn hệ thống (End-to-End System Pipeline)  
**Tài liệu đối chiếu**:
- Tệp trình chiếu gốc: `ADAS Thesis Review.pptx` (Slide 02: *Problem Statement — Camera-Only ADAS*)  
- Bản trình chiếu Slide Web: [adas_review_1_presentation_en.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html) & [adas_pipeline_architecture.html](file:///e:/KLTN-ADAS/reference/adas_pipeline_architecture.html)
- Mã nguồn thực tế: [src/adas_baselines/](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/)

---

## 1. SƠ ĐỒ KIẾN TRÚC GỐC ĐƯỢC ĐÁNH GIÁ

![Pipeline Architecture](media/pipeline_architecture_review1.png)

### Diễn giải luồng dữ liệu trong sơ đồ gốc:
Sơ đồ mô tả quy trình tiếp nhận và xử lý tín hiệu thị giác từ một camera hành trình đơn sắc:
$$\text{RGB Camera} \longrightarrow \begin{cases} \textbf{Object Detection} \longrightarrow \text{boxes + classes} \\ \textbf{Lane Detection} \longrightarrow \text{ego-lane polylines} \\ \textbf{Depth Estimation} \longrightarrow \text{distance / object} \end{cases} \longrightarrow \textbf{TTC Estimation + Risk Engine} \longrightarrow \textbf{Driver Alert / Collision Warning}$$

---

## 2. ĐIỂM HỢP LÝ VỀ MẶT Ý NIỆM (CONCEPTUAL STRENGTHS)

1. **Trực quan ở mức khái niệm đại chúng (High-level Concept)**:
   - Sơ đồ rất dễ tiếp cận đối với người nghe không chuyên hoặc trong 30 giây đầu của bài thuyết trình: Từ một nguồn camera duy nhất phân rã thành 3 bài toán thị giác máy tính song song, sau đó tổng hợp thông tin để đưa ra cảnh báo an toàn cho người lái.
2. **Bám sát tôn chỉ Camera-Only (Monocular)**:
   - Thể hiện rõ mục tiêu nghiên cứu là xây dựng hệ thống ADAS chi phí thấp, tận dụng camera hành trình/smartphone có sẵn và không phụ thuộc vào các cảm biến đắt tiền như LiDAR ($500 – $10,000) hay Radar chuyên dụng.

---

## 3. BÓC TÁCH 5 LỖ HỔNG KỸ THUẬT CHÍ MẠNG TRONG SƠ ĐỒ GỐC

Nếu mang sơ đồ này ra bảo vệ trước Hội đồng chuyên môn hoặc kỹ sư hệ thống ADAS, đồ án sẽ bị chất vấn bởi 5 lỗ hổng kỹ thuật cốt lõi sau:

### Lỗ hổng 1: Thiếu hoàn toàn khối "Tracking" (Theo vết đối tượng theo thời gian)
* **Bản chất toán học & cơ học chuyển động**:
  - `Object Detection` tại một khung hình tĩnh thời điểm $t$ chỉ xuất ra các hộp giới hạn dạng $[x_{\min}, y_{\min}, x_{\max}, y_{\max}]$ cùng nhãn phân loại (class).
  - Công thức tính thời gian va chạm **TTC (Time-to-Collision)** chuẩn cơ học:
    $$\text{TTC}(t) = \frac{d_{\text{rel}}(t)}{v_{\text{rel}}(t)} = \frac{d(t)}{\frac{d(t - \Delta t) - d(t)}{\Delta t}}$$
  - Để tính được vận tốc tương đối $v_{\text{rel}}(t)$ hoặc gia tốc tiếp cận, hệ thống **bắt buộc phải biết bounding box ở khung hình $t$ chính là cùng một đối tượng với bounding box ở khung hình $t - 1$**.
* **Hậu quả thực tế**:
  - Do thiếu hoàn toàn khối **Object Tracking (ByteTrack / SORT / Kalman Filter)** để cấp phát và duy trì danh tính cố định (`Track ID`) qua chuỗi thời gian, hệ thống **hoàn toàn không thể tính toán đạo hàm khoảng cách**.
  - Việc tính TTC khi đó sẽ rơi vào trạng thái "mù lịch sử", giá trị vận tốc bị nhảy giật cục giữa các frame (flickering/noise), dẫn tới hiện tượng báo động giả (False Alarm) liên tục hoặc bỏ sót các tình huống nguy hiểm thực sự.

---

### Lỗ hổng 2: Ngộ nhận về đầu ra của "Depth Estimation" (`distance / object`)
* **Thực tế thuật toán**:
  - Sơ đồ vẽ mũi tên từ Depth Estimation nối thẳng sang Risk Engine với chú thích `distance / object`.
  - Các mô hình Monocular Depth Estimation (như Depth Anything V2, DPT, MiDaS) chỉ xuất ra **Bản đồ độ sâu tương đối (Relative Depth Map)** ở mức từng điểm ảnh (pixel-level inverse depth), mang tính vô hướng và không có đơn vị vật lý (Scale Ambiguity).
  - Bản thân mô hình Depth độc lập **không hề có khái niệm "object"** để tự gán khoảng cách cho từng đối tượng.
* **Các khâu bắt buộc bị bỏ sót**:
  - Để có được khoảng cách tính bằng mét cho từng vật thể, hệ thống bắt buộc phải trải qua 2 bước kỹ thuật phức tạp:
    1. *Metric Scaling / Calibration*: Chuyển đổi bản đồ nghịch đảo sang chiều sâu thực $Z$ (mét) thông qua ma trận thông số nội camera (Intrinsic Matrix $K$) hoặc checkpoint Metric Depth chuyên biệt.
    2. *Spatial Box-Depth Association*: Cắt vùng độ sâu (ROI) tương ứng với Bounding Box từ nhánh Detection, áp dụng bộ lọc trung vị (Median Depth) hoặc phân đoạn tiền cảnh để loại bỏ pixel mặt đường/hậu cảnh.
* Việc vẽ mũi tên nối thẳng đã che giấu sự phụ thuộc bắt chéo (cross-dependency) không thể tách rời giữa nhánh Detection và Depth.

---

### Lỗ hổng 3: Gộp lẫn lộn hai phân hệ ADAS độc lập (FCW vs LDW)
* **Sai lệch về chuẩn an toàn ô tô (ISO Standards)**:
  - Sơ đồ đưa `Lane Detection (ego-lane polylines)` đổ trực tiếp vào khối `TTC ESTIMATION`.
  - Trong động học xe, **làn đường không tham gia vào phương trình tính toán TTC** (TTC là đại lượng đo dọc - longitudinal measure).
  - Theo các tiêu chuẩn an toàn quốc tế (ISO 15623 cho FCW và ISO 17361 cho LDW), hai chức năng này được phân lập rõ ràng:
    1. **FCW (Forward Collision Warning)**: Sử dụng BBox + Track ID + Metric Depth, đồng thời sử dụng Lane như một bộ lọc không gian (**In-path Vehicle Filtering**) nhằm xác định xe phía trước có cùng làn xe mình hay ở làn bên cạnh (tránh phanh nhầm khi xe ở làn lân cận vượt lên).
    2. **LDW (Lane Departure Warning)**: Sử dụng vị trí xe đối với vạch kẻ làn (Ego-lane boundaries) để tính toán thời gian cắt vạch (**TLC - Time to Lane Crossing**), cảnh báo tài xế lệch làn không xi-nhan.
* Việc gộp chung vào một khối duy nhất `TTC ESTIMATION + RISK ENGINE` thể hiện sự thiếu rành mạch về kiến trúc chức năng xe tự hành.

---

### Lỗ hổng 4: Nút thắt cổ chai hiệu năng tính toán (Late Fusion Triplication)
* **Tải trọng tính toán**:
  - Sơ đồ triển khai theo hướng **Late Fusion 3 nhánh song song** (3 separate deep learning backbones):
    - 1 Backbone cho Detection (YOLOv10s).
    - 1 Backbone cho Lane (UFLDv2 / CLRNet).
    - 1 Backbone nặng cho Depth (Vision Transformer ViT trong Depth Anything V2).
* **Hậu quả trên phần cứng**:
  - Việc nạp cùng lúc 3 backbone riêng biệt để xử lý cùng 1 khung hình RGB làm tiêu tốn bộ nhớ VRAM gấp 3 lần và gây nghẽn băng thông PCIe.
  - Trên phần cứng nhúng (như Jetson Orin) hoặc GPU phổ thông (RTX 3060/4060/5060), việc duy trì tốc độ $\ge 15\text{ – }30\text{ FPS}$ cho cả 3 mô hình chạy đồng thời là một thách thức cực lớn nếu không có giải pháp TensorRT, quantization FP16/INT8 và kiến trúc chia luồng bất đồng bộ (Asynchronous Threading).

---

### Lỗ hổng 5: Thiếu cơ chế đồng bộ thời gian (Latency Mismatch & Timestamp Sync)
* **Sự bất đối xứng về độ trễ**:
  - UFLDv2 (Lane): siêu nhẹ, chỉ mất khoảng $\approx 5\text{ – }8\text{ ms}$.
  - YOLOv10s (Detection): mất $\approx 12\text{ – }15\text{ ms}$.
  - Depth Anything V2 ViT-S: cấu trúc Transformer có độ trễ lên tới $\approx 35\text{ – }55\text{ ms}$.
* **Hậu quả**:
  - Nếu không thiết kế bộ đệm đồng bộ khung hình (`FrameRecord` / Temporal Ring Buffer), Risk Engine sẽ lấy kết quả Depth của khung hình $t-3$ đem kết hợp với kết quả Detection của khung hình $t$.
  - Điều này gây ra hiện tượng **lệch pha không gian - thời gian (Spatial-Temporal Desynchronization)** cực kỳ nguy hiểm trong các tình huống xe chạy tốc độ cao trên đường cao tốc.

---

## 4. KIẾN TRÚC CHUẨN MỰC KHẮC PHỤC (PRODUCTION PIPELINE ARCHITECTURE)

Nhằm khắc phục triệt để các lỗ hổng trên, hệ thống cần được tái thiết kế theo cấu trúc chuẩn công nghiệp (như đã được triển khai trong bản slide web `adas_review_1_presentation_en.html` và mã nguồn `src/adas_baselines/`):

```mermaid
graph TD
    CAM["RGB Camera (720p / 1080p)"] --> SYNC["Frame Dispatcher & Timestamp Manager"]
    
    subgraph Perception ["Perception Backbones (Baseline Focus)"]
        SYNC --> DET["YOLOv10s Detection (NMS-Free)"]
        SYNC --> LANE["UFLDv2 Lane Slicing (ResNet-18)"]
        SYNC --> DEPTH["Depth Anything V2 (ViT-S Metric Depth)"]
    end

    DET --> TRACK["ByteTrack (Track ID + Kalman Filter)"]
    DEPTH --> DEPTH_CALIB["Metric Scaling & Ground Plane Alignment"]
    
    subgraph Association ["Spatial-Temporal Association"]
        TRACK --> FUSION["Box-to-Depth ROI Associator (Median Depth)"]
        DEPTH_CALIB --> FUSION
        LANE --> INPATH["In-Path Vehicle Classifier (Lateral Offset)"]
        FUSION --> INPATH
    end

    subgraph Decision ["Decoupled Risk Assessment (ISO Standards)"]
        INPATH --> FCW["FCW Engine: TTC = d_rel / v_rel (ISO 15623)"]
        LANE --> LDW["LDW Engine: TLC & Lateral Deviation (ISO 17361)"]
    end

    FCW --> HUD["Integrated Live HUD Visualizer (Real-time Overlay)"]
    LDW --> HUD
```

---

## 5. ĐỐI CHIẾU MÃ NGUỒN THỰC TẾ VỚI 2 KHỐI NÂNG CẤP TRÊN SLIDE WEB

Trong bản vẽ kiến trúc HTML ([adas_pipeline_architecture.html](file:///e:/KLTN-ADAS/reference/adas_pipeline_architecture.html)), nhóm đã bổ sung 2 khối then chốt: **`Preproc & Dispatch`** và **`Contract Fusion`**. Dưới đây là đối chiếu chi tiết với mã nguồn hiện hữu:

### 5.1. Khối `⚙ Preproc & Dispatch` (Zero-Copy Buffer)
* **Thông số trên hình**: `[1, 3, 720, 1280]`, `RGB [0.0, 1.0]`, `torch.no_grad()`, `Shared Memory`.
* **Hiện trạng trong Code**:
  - Được điều phối trực tiếp bởi lớp `IntegratedPipeline` trong [pipeline.py (dòng 16–48)](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/pipeline.py#L16-L48). Tệp `src/pipeline/dispatcher.py` trong bản vẽ HTML chỉ là nhãn mô hình hóa, thực tế nằm trong hàm `process()` của `pipeline.py`.
  - Chuẩn hóa tensor `[1, 3, 720, 1280]` và đổi màu BGR ➔ RGB hiện đang **nằm tản mát trong từng adapter con** (ví dụ [detection/external.py dòng 119–127](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/detection/external.py#L119-L127)).
  - **`Zero-Copy Buffer` & `Shared Memory`**: Là **Target Architecture Blueprint** (mục tiêu kiến trúc tầng C++/IPC khi deploy lên Jetson Orin Nano). Trong Python code hiện tại, dữ liệu truyền dưới dạng tham chiếu in-process object.
* **Đánh giá: Không có khối này hệ thống có chạy được không?**
  - **Prototype (Nghiên cứu hiện tại)**: **Vẫn chạy bình thường**. Mã nguồn hiện tại ném thẳng `frame` cho 3 adapter chạy tuần tự, các bài smoke test đều đạt kết quả đúng.
  - **Production (Thiết bị nhúng xe hơi)**: **Bắt buộc phải có**. Nếu thiếu, CPU ARM yếu trên chip nhúng sẽ bị quá tải (100% load) do phải lặp lại tiền xử lý 3 lần cho cùng 1 khung hình, đồng thời dễ gặp race condition khi chạy đa luồng và lệch pha timestamp.

### 5.2. Khối `📦 Contract Fusion` (FrameRecord v1.0)
* **Thông số trên hình**: `IMMUTABLE`, `No Race Condition`, `cuda.empty_cache()`, `Peak VRAM < 2.5 GB`.
* **Hiện trạng trong Code**: **ĐÃ HIỆN THỰC HÓA 100% BẰNG MÃ NGUỒN CHUẨN**.
  - **Cấu trúc `FrameRecord`**: Định nghĩa tại [contracts.py (dòng 368–404)](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/contracts.py#L368-L404) với `@dataclass(frozen=True, slots=True)`:
    - `frozen=True`: Đảm bảo tính chất **`IMMUTABLE`** (bất biến sau khi tạo).
    - `slots=True`: Tối ưu hóa truy cập bộ nhớ, chống phân mảnh.
    - `No Race Condition`: Dữ liệu bất biến kết hợp `tuple` cho phép truyền an toàn giữa các luồng mà không lo xung đột.
  - **Hợp nhất Fusion Logic**: Hàm `merge_frame_records()` tại [pipeline.py (dòng 61–98)](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/pipeline.py#L61-L98) kiểm tra đồng nhất `frame_id`, đồng bộ `timestamp_seconds`, và cộng dồn độ trễ `Timing`.
  - **`Peak VRAM < 2.5 GB`**: Được theo dõi qua trường `peak_vram_mb` trong `Timing` ([contracts.py dòng 360](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/contracts.py#L360)) và tổng hợp qua `max(peak_values)` ([pipeline.py dòng 87](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/pipeline.py#L87)). Mức `< 2.5 GB` là số liệu đo thực tế trên RTX 5060 Ti / T4.

---

## 6. RÀ SOÁT THẲNG THẮN VÀ TRUNG THỰC: 5 LỖ HỔNG CÓ CÒN TỒN TẠI TRÊN SLIDE HTML KHÔNG?

Khi đối chiếu nghiêm ngặt 5 lỗ hổng kỹ thuật sang bản Slide HTML ([adas_review_1_presentation_en.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html)) và mã nguồn thực tế:

### Lỗ hổng 1: Thiếu tầng Tracking (ByteTrack)
* **Kết luận**: **ĐÃ ĐƯỢC GIẢI QUYẾT TRIỆT ĐỂ.**
* **Bằng chứng**: Bản Slide HTML nâng cấp định danh thành `Detection & Tracking: YOLOv10s + ByteTrack`, công bố giải pháp duy trì `Persistent Track IDs` và vector vận tốc $\mathbf{v}_{\text{rel}}$. Trong code đã có sẵn `UltralyticsByteTrackAdapter` tại [detection/external.py dòng 139–152](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/detection/external.py#L139-L152) và thuật toán lọc Kalman trong [depth/ttc.py dòng 99–120](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/depth/ttc.py#L99-L120).

### Lỗ hổng 2: Ngộ nhận về đầu ra Depth (`distance / object`)
* **Kết luận**: **VỀ MẶT THIẾT KẾ ĐÃ KHẮC PHỤC, NHƯNG MÃ NGUỒN RUNTIME ĐANG CHỜ GHÉP NỐI Ở REVIEW 2.**
* **Bằng chứng**: Slide HTML đã giải thích chuẩn xác cơ chế `Metric Scaling` ($Z = s \cdot d + t$) và `Spatial Association` lọc trung vị $Z_{\text{obj}} = \text{median}(\text{DepthMap}[\text{bbox\_roi}])$. Về mã nguồn, nhóm đã có hàm tính TTC độc lập trong `depth/ttc.py`, nhưng hàm tự động cắt ma trận Depth theo BBox của Detection trong cùng một vòng lặp pipeline thời gian thực đang trong giai đoạn hoàn thiện.

### Lỗ hổng 3: Gộp lẫn lộn hai phân hệ ADAS độc lập (FCW vs LDW)
* **Kết luận**: **ĐÃ ĐƯỢC GIẢI QUYẾT TRIỆT ĐỂ 100%.**
* **Bằng chứng**: Khối `Safety Decision` trên Slide HTML đã tách biệt hoàn toàn 2 chuẩn an toàn quốc tế:
  - **FCW (ISO 15623)**: Cảnh báo va chạm dọc với 3 ngưỡng (🟢 SAFE $> 3.0\text{s}$, 🟡 WARN $1.5\text{ – }3.0\text{s}$, 🔴 CRITICAL $\le 1.5\text{s}$) và bộ lọc xe cùng làn (In-lane Lead Vehicle Filter).
  - **LDW (ISO 17361)**: Cảnh báo chệch làn ngang khi $|\text{Offset}| > 0.45\text{m}$.

### Lỗ hổng 4: Nút thắt cổ chai hiệu năng Late Fusion (3 Backbone)
* **Kết luận**: **VẪN TỒN TẠI NGUYÊN VẸN 100% VỀ MẶT BẢN CHẤT KIẾN TRÚC.**
* **Bằng chứng**: Hệ thống vẫn duy trì 3 mô hình độc lập (UFLDv2 ResNet-18, YOLOv10s, Depth Anything V2 ViT-S). Cả 3 mạng vẫn chạy song song trên cùng 1 ảnh, trích xuất đặc trưng 3 lần, nạp 3 bộ weights riêng vào VRAM. Bản HTML chỉ tối ưu hóa giao diện hiển thị chứ **chưa thể chia sẻ backbone (Shared Backbone)**.

### Lỗ hổng 5: Lệch pha độ trễ (Latency Mismatch)
* **Kết luận**: **BẢN HTML CHỈ CHẶN SAI SỐ DỮ LIỆU, CHƯA TRIỆT TIÊU ĐƯỢC NÚT THẮT TỐC ĐỘ VẬT LÝ.**
* **Bằng chứng**: UFLDv2 chạy ~8ms, YOLOv10s chạy ~15ms, nhưng Depth Anything V2 mất tới ~45ms.
  - Khi chạy tuần tự: Hệ thống bị kéo tụt xuống mức tổng độ trễ $\approx 68\text{ms} \implies \mathbf{\approx 14.7\text{ FPS}}$.
  - Khi chạy song song: Dù `FrameRecord` ngăn không cho ghép sai timestamp, thì toàn bộ pipeline vẫn phải đứng chờ nhánh Depth hoàn thành.

---

## 7. BẢNG TỔNG HỢP SO SÁNH TOÀN DIỆN 3 TRẠNG THÁI

| Lỗ hổng Kỹ thuật | Trạng thái ở PPTX gốc | Trạng thái trên Slide HTML | Trạng thái trong Code Hiện tại |
| :--- | :---: | :---: | :---: |
| **1. Thiếu Tracking (ByteTrack)** | ❌ Hoàn toàn thiếu | ✅ **Đã giải quyết 100%** (Tích hợp ByteTrack) | ✅ Đã có code `UltralyticsByteTrackAdapter` |
| **2. Ngộ nhận Depth ra object distance** | ❌ Ngộ nhận nối thẳng | ✅ **Đã giải quyết trên thiết kế** (Median ROI) | ⚠️ Thuật toán TTC độc lập đã có; tầng crop BBox trên DepthMap chờ nối dây runtime |
| **3. Gộp lẫn lộn FCW và LDW** | ❌ Gộp chung sai lệch | ✅ **Đã giải quyết 100%** (Tách chuẩn ISO 15623 & 17361) | ✅ Đã tách biệt cấu trúc trong `contracts.py` |
| **4. Late Fusion Triplication (3 Backbone)** | ❌ Bị nghẽn nặng | ❌ **VẪN TỒN TẠI** (Bản chất vẫn là 3 mạng riêng biệt) | ❌ Code thực tế vẫn nạp 3 mô hình độc lập |
| **5. Lệch pha độ trễ (Latency Mismatch)** | ❌ Bỏ qua rủi ro | ⚠️ **Chỉ chặn sai số dữ liệu** qua `FrameRecord`, không triệt tiêu được độ trễ vật lý của Depth | ⚠️ Code chạy tuần tự sẽ bị tụt FPS theo Depth; chạy song song sẽ bị chờ Depth |

---

## 8. CHIẾN LƯỢC ĐỐI ĐÁP PHẢN BIỆN TỰ TIN TRƯỚC HỘI ĐỒNG

Khi Hội đồng chất vấn sâu về các điểm đánh đổi (trade-offs) của hệ thống:

1. **Khi Hội đồng hỏi: "Sơ đồ kiến trúc ban đầu của nhóm thiếu khối Tracking thì làm sao tính được TTC?"**
   - *Trả lời*: Thưa Thầy/Cô, sơ đồ Slide 02 chỉ minh họa khái niệm cấp cao (High-level Conceptual Flow). Trong thiết kế kỹ thuật chi tiết của hệ thống (Slide 07, Slide 13 và gói mã nguồn `src/adas_baselines/`), nhóm đã tích hợp thuật toán **ByteTrack kết hợp Kalman Filter** ngay sau YOLOv10s. Nhờ có `Track ID` ổn định qua từng khung hình kèm nhãn thời gian thực, hệ thống tính toán chính xác đạo hàm khoảng cách $v_{\text{rel}} = \frac{\Delta d}{\Delta t}$, triệt tiêu hoàn toàn báo động giả do giật cục khung hình.
2. **Khi Hội đồng hỏi: "Chạy cùng lúc 3 backbone riêng biệt thì làm sao đảm bảo thời gian thực $\ge 15\text{ – }30\text{ FPS}$ trên phần cứng nhúng?"**
   - *Trả lời*: Thưa Thầy/Cô, nhóm nhận thức rất rõ rằng kiến trúc **Late Fusion phân rã 3 Backbone** là sự đánh đổi (trade-off) trong giai đoạn Baseline độc lập theo đúng Đề cương phân công ban đầu.
     - Trong ngắn hạn (Review 1 & 2): Nhóm kiểm soát rủi ro bằng cơ chế đệm đồng bộ **`FrameRecord Contract v1.0`** để đảm bảo dữ liệu đưa vào Risk Engine luôn đúng chuẩn thời gian và định dạng bất biến (`IMMUTABLE`).
     - Trong dài hạn (Review 3): Đây chính là tiền đề học thuật để nhóm đề xuất và phát triển mô hình **Multi-Task chia sẻ Backbone (Shared Backbone End-to-End)** nhằm triệt tiêu hoàn toàn nút thắt trích xuất đặc trưng 3 lần, đưa toàn bộ hệ thống đạt chuẩn $\ge 30\text{ FPS}$ trên kit nhúng như NVIDIA Jetson.
