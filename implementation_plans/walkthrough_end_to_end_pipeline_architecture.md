# Walkthrough: Xây dựng End-to-End AI Pipeline Architecture Chiều Ngang Tương tác

## 1. Mục tiêu đã hoàn thành
Đã tạo thành công trang kiến trúc trực quan tương tác chiều ngang toàn màn hình (Panoramic Landscape):
- [adas_pipeline_architecture.html](file:///e:/KLTN-ADAS/reference/adas_pipeline_architecture.html)

Và tích hợp liên kết mở 1 click từ **Slide 03** của cả hai bản thuyết trình:
- [adas_review_1_presentation.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation.html)
- [adas_review_1_presentation_en.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html)

---

## 2. Chi tiết Kiến trúc Hệ thống 6 Giai đoạn (Từ Trái sang Phải)

```
[STAGE 1: CAMERA INGESTION] ➔ [STAGE 2: PREPROCESSING] ➔ [STAGE 3: 3 PARALLEL BASELINE TRACKS] ➔ [STAGE 4: CONTRACT FUSION] ➔ [STAGE 5: DECISION LOGIC] ➔ [STAGE 6: AR HUD & TELEMETRY]
```

1. **Stage 1 - Camera Ingestion**:
   - 01 Monocular CMOS RGB Camera gắn kính lái sau gương chiếu hậu.
   - Luồng video 720p (1280x720) @ 30 FPS qua giao tiếp V4L2/OpenCV VideoCapture với monotonic nanosecond timestamping.
2. **Stage 2 - Preprocessing & Zero-copy Dispatcher**:
   - Chuẩn hóa tensor $[1 \times 3 \times 720 \times 1280]$ về $[0.0, 1.0]$.
   - Bộ nhớ chia sẻ Page-locked Pinned Memory, bọc bộ quản lý ngữ cảnh `with torch.no_grad():` phân phối cho 3 workers.
3. **Stage 3 - Parallel Multi-Track Inference Engine (Bộ 3 Luồng Baseline Độc lập)**:
   - **Track 1 (Quân) - Lane Perception**: UFLDv2 ResNet-18 ➔ Phân loại neo hàng $72 \text{ dòng} \times 100 \text{ cột}$ trên CULane ➔ Khớp B-Spline chống rung giật ➔ Xuất đa giác làn trái/phải và độ lệch tâm (offset).
   - **Track 2 (Triết) - Object Detection & Tracking**: YOLOv10s NMS-Free (Dual Label One-to-One Head) trên BDD100K 10 lớp ADAS ➔ Tiết kiệm $2.5 \sim 4.0\text{ ms}$ NMS ➔ ByteTrack 2 tầng (hộp $\ge 0.25$ và hộp $0.1 \le \text{conf} < 0.25$) ➔ Duy trì Track ID bất biến và vector chuyển động.
   - **Track 3 (Khang) - Monocular Depth & TTC**: Foundation Model Depth Anything V2 ViT-S ➔ Căn chỉnh Metric Depth $Z$ (mét) ➔ Trích xuất độ sâu trung vị $Z_{\text{obj}} = \text{median}(Z[\text{bbox}])$ ➔ Lọc vận tốc tiếp cận $v_z = dZ/dt$ ➔ Tính thời gian va chạm $TTC = Z_{\text{obj}} / v_z$.
4. **Stage 4 - Immutable Contract Fusion Layer**:
   - Gom dữ liệu của 3 luồng thành một cấu trúc bất biến duy nhất **`FrameRecord contract v1.0`**.
   - Kích hoạt `torch.cuda.empty_cache()` định kỳ sau mỗi chu kỳ merge, khóa cứng trần **Peak VRAM < 2.5 GB**.
5. **Stage 5 - Safety Decision Engine (ISO 15623)**:
   - Phân cấp rủi ro va chạm FCW 3 mức:
     - 🟢 **SAFE**: $TTC > 3.0\text{s}$ hoặc $Z > 30\text{m}$.
     - 🟡 **WARNING**: $1.5\text{s} < TTC \le 3.0\text{s}$ (Âm thanh bíp + viền vàng).
     - 🔴 **CRITICAL**: $TTC \le 1.5\text{s}$ (Cảnh báo phanh khẩn cấp đỏ nhấp nháy).
   - Logic cảnh báo lệch làn (LDW): Kích hoạt khi độ lệch tâm $> 0.45\text{m}$ không bật xi-nhan.
6. **Stage 6 - Real-time AR Cockpit HUD Visualizer & Telemetry**:
   - Giao diện lái xe thời gian thực: Làn đường Neon B-Spline, BBox 3D, thẻ số đo khoảng cách và TTC.
   - Đồng hồ đo Telemetry kiểm soát chuẩn công nghiệp: Throughput $\ge 30\text{ FPS}$ và độ trễ $p95 < 33.3\text{ ms}$ trên Kit nhúng NVIDIA Jetson Orin Nano ($< \$800$).

---

## 3. Các Tinh Chỉnh Tối Ưu Cho Buổi Thuyết Trình (Presentation Mode)
- **Chuẩn hóa Bố cục Cân xứng Hoàn hảo & Dịch Trái Chống Che khuất Cột 6**:
  - Tái cân đối hệ thống 6 cột Grid về tỷ lệ cân bằng thực tế: `1fr 1fr 1.65fr 1fr 1fr 1fr` với `gap: 24px` và `max-width: calc(100vw - 48px); margin: 0 auto;`.
  - Khắc phục triệt để hiện tượng lệch trọng tâm (do bên phải có 3 cột: Contract, Decision, HUD trong khi bên trái chỉ có 2 cột: Camera, Preproc). Toàn bộ hệ thống được kéo dịch sang trái đều đặn, tạo khoảng đệm cân xứng hai bên (~24px - 32px).
  - **Cột 6 (`Cockpit HUD`) lùi sâu vào trong vùng an toàn của màn hình, hoàn toàn triệt tiêu tình trạng bị che khuất hay lẹm viền phải**.
  - Khoảng cách 24px giữa các cột vừa vặn, giúp các đường mũi tên và xung tín hiệu neon di chuyển từ Preproc ➔ 3 Khối AI ➔ Contract Fusion vươn dài thanh thoát, đường cong mềm mại và xung photon phát sáng rõ nét.
- **Rút gọn Tiêu đề & Tăng thêm 1 Hàng Chiều dọc cho 3 Khối AI**:
  - Bỏ từ "Track" trong tiêu đề 3 khối: trở thành `🛣️ Lane Perception`, `🚗 Detection & Tracking`, `📏 Monocular Depth & TTC`.
  - Bố trí mỗi khối thành **4 hàng chuẩn mực** (1 hàng Header chứa Title + Model Badge và **3 hàng nhãn thông số `spec-tag` xếp dọc thẳng đều**).
  - Chiều dọc toàn khối `INTEGRATED AI ENGINE` (~419px) nằm gọn gàng ở trung tâm màn hình, cách biên trên và biên dưới hơn 90px, tuyệt đối không bị che khuất hay đè lên Footer.
- **Trục Tín Hiệu Xương Sống Nằm Ngang 180° Thẳng Tắp (Straight Backbone Signal Bus)**:
  - Cố định cao độ trục chính $Y = \text{spineY}$ chạy thẳng xuyên tâm qua: Camera Ingestion ➔ Preproc & Dispatch ➔ Detection & Tracking (Khối giữa) ➔ Contract Fusion ➔ Safety Decision ➔ Cockpit HUD.
  - Phân nhánh lên trên (Lane Perception) và xuống dưới (Monocular Depth & TTC), sau đó hội tụ lại đối xứng hoàn hảo vào Contract Fusion.
  - Lớp SVG overlay nổi phía trước container `INTEGRATED AI ENGINE` (`z-index: 5`) với `pointer-events: none` đảm bảo đường tín hiệu luôn hiển thị rõ ràng.
- **Tái Cấu Trúc Thanh Footer HUD Đối Xứng Tuyệt Đối (True-Center `1fr auto 1fr`)**:
  - Cột giữa (Telemetry): Cố định gọn gàng `440px` và nằm ở **chính tâm 50% của toàn bộ thanh Footer**.
  - Cột trái (Guide): Chiếm trọn `1fr` bên trái, văn bản hướng dẫn rút ngắn tinh gọn (`"Click stage to inspect specs"`), tích hợp chống tràn chữ (`overflow: hidden; text-overflow: ellipsis; max-width: 100%`) tuyệt đối không bị đè lấn sang thẻ Telemetry ở giữa.
  - Cột phải (Legend): Chiếm trọn `1fr` bên phải, dock sát lề phải (`justify-self: end;`) và nội bộ canh lề chuẩn (`align-items: flex-start;`), giúp 3 dấu chấm tròn màu (bullet dots) thẳng hàng dọc tắp, danh sách 3 hàng vuông vắn chuẩn mực.
  - Tối ưu rút gọn tên module nguồn: Cắt bỏ các tiền tố rườm rà, hiển thị trực diện tên file ngắn gọn (ví dụ: `Source: depth_anything_v2 & ttc.py`, `Source: yolov10_bytetrack.py`).
- **Đồng Bộ Kích Thước Chữ Nội Dung To Rõ Khi Trình Chiếu (High Legibility)**:
  - Tiêu đề khối giữ cân đối tinh gọn (~11.5px Orbitron 800 Bold, 1 dòng duy nhất).
  - Tăng kích thước chữ nội dung toàn bộ các thẻ (`spec-tag`, `alert-pill`, `node-subtitle`, `track-model-badge`) lên đồng bộ `11.5px - 12px` (JetBrains Mono 700 Bold), tương phản cao, dễ nhìn từ xa khi chiếu slide.
- **Quốc Tế Hóa 100% Sang Tiếng Anh (Full English Localization)**:
  - Toàn bộ giao diện (Header, Controls, 6 Khối pipeline, Footer HUD, Legend) và từ điển kỹ thuật `componentSpecs` được chuyển ngữ sang tiếng Anh chuyên ngành ADAS/Automotive chuẩn quốc tế.
  - Loại bỏ hoàn toàn tên thành viên và trường "phụ trách", tập trung 100% vào bản chất kỹ thuật và chuẩn công nghiệp (ISO 15623, BDD100K, CULane, KITTI).
- **Hộp thoại Kỹ thuật (Inspector Modal) Tinh Gọn**:
  - Lược bỏ đoạn code rườm rà, tập trung hiển thị trực diện đường dẫn module nguồn và bảng lưới 2 cột thông số kỹ thuật then chốt, không bị cuộn trang.
- **Nâng Cấp Khối Safety Decision (Stage 5) & Cân Đối Chiều Dọc**:
  - Bổ sung 2 thẻ quyết định kỹ thuật: `🎯 Lead Target: Min TTC` (lọc mục tiêu nguy hiểm nhất) và `🛣️ LDW: |Offset| > 0.45m` (cảnh báo chệch làn).
  - Chiều cao khối Safety Decision đạt ~220px, cân xứng hoàn hảo với Contract Fusion (Stage 4) và Cockpit HUD (Stage 6).
  - Tích hợp thông số chi tiết vào Inspector Modal: Cơ chế chọn xe dẫn đầu (Lead Vehicle Selection), xếp hạng cự ly đa vật thể (16m, 40m, 63m, 90m), tính toán khoảng cách phanh an toàn động theo vận tốc xe $v_{\text{ego}}$ ($d_{\text{safe}} = v \cdot t + \frac{v^2}{2\mu g}$).
- **Đồng Bộ Chuyên Sâu Toàn Bộ Speaker Notes (Slide 3 & Báo cáo Học thuật) bằng Ký tự Unicode**:
  - Chuẩn hóa toàn bộ công thức và chỉ số trong kịch bản thuyết trình Slide 3 thành ký tự Unicode thuần tự nhiên (`d_safe = v_ego × t_react + v_ego² / (2μg)`, `1.5s < TTC ≤ 3.0s`, `|y_offset| > 0.45m`), loại bỏ triệt để hiện tượng lỗi ký tự thoát chuỗi (`\t`, `\f`) do trình duyệt không render được LaTeX trong Drawer.
  - Cập nhật đồng bộ trên cả [adas_review_1_presentation.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation.html), [adas_review_1_presentation_en.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html) và Mục 2.3 trong [NOI_DUNG_SLIDE_REVIEW_1_CAPSTONE_PROJECT.md](file:///e:/KLTN-ADAS/reference/NOI_DUNG_SLIDE_REVIEW_1_CAPSTONE_PROJECT.md).
- **Cân Bằng Đối Xứng & Triệt Tiêu Che Khuất Cột 6 Bằng Dịch Trái 30px**:
  - Thiết lập `transform: translateX(-30px);` cho toàn bộ `.pipeline-track`, đưa các khối về trung tâm đối xứng thị giác lý tưởng.
  - Khối Cột 6 (`Cockpit HUD`) lùi trọn vẹn vào trong màn hình với lề an toàn (~15px - 20px), khoảng đệm 2 bên trái/phải cân xứng hoàn hảo. Toàn bộ các đường nối SVG và xung tín hiệu tự động thích ứng chuẩn xác nhờ hàm tính tọa độ động `getAnchor()`.
- **Cải tiến Trực quan Slide 03 Trong Bài Thuyết trình (Presentation Slide 03 Visual Redesign)**:
  1. Đổi tiêu đề khối thành `⚡ ADAS Pipeline Architecture`.
  2. Nút bấm mở rộng chuyển lên cùng hàng với tiêu đề, canh lề phải, đổi tên thành `🔗 Click to Expand Full ↗` với hiệu ứng viền phát sáng cyan neon nổi bật (`btn-expand-full`).
  3. Đổi tên khối đầu vào thành `📹 INPUT STREAM (Camera)`.
  4. Đổi tên khối tích hợp thành `⚡ INTEGRATED AI PIPELINE` (loại bỏ chú thích code rườm rà).
  5. Đổi tên luồng làn đường thành `🛣️ Lane Perception`.
  6. Loại bỏ viền trên đậm màu ở cả 3 khối luồng AI (`Lane Perception`, `Detection & Track`, `Depth & TTC`), bỏ toàn bộ tên Model và kết quả chi tiết để thẻ đồng dạng tinh giản; thu hẹp kích thước chiều ngang và tăng khoảng cách giãn cách giữa 3 khối lên `gap: 22px`.
  7. Đẩy khối `🎬 REAL-TIME HUD & ALERTS` xuống sát cạnh dưới của thẻ container thông qua flexbox layout (`justify-content: space-between`).
  8. Bổ sung các đường nối SVG trực quan mô phỏng luồng dữ liệu: Bus phân nhánh 1 ➔ 3 (Split Bus) từ Camera Ingestion đến 3 luồng AI và Bus hội tụ 3 ➔ 1 (Merge Bus) từ 3 luồng AI vào khối `Immutable Contract Merge`.
- **Hoàn thiện Tinh chỉnh Bố cục Slide 03 Theo Phản hồi Trực quan**:
  1. **Nút "Click to Expand Full"**: Tăng mạnh kích thước chữ lên `12.5px`, padding `7px 16px`, hiệu ứng viền neon xung kép và hover `scale(1.05)` để thu hút sự chú ý.
  2. **Tiêu đề INTEGRATED AI PIPELINE**: Đưa xuống chân khối (footer) ngay dưới khối Contract Merge cùng nhãn `PARALLEL / SYNC ↗` với đường phân cách nét đứt tinh tế; viền bao của toàn bộ khối tích hợp đổi thành nét đứt `border: 1.8px dashed rgba(0, 229, 255, 0.5)` phân biệt rạch ròi vùng biên logic.
  3. **Tăng mạnh kích thước 3 thẻ AI**: Thiết lập `min-height: 58px`, padding `10px 8px`, bố trí 2 tầng Icon lớn phía trên (`18px`) và tên thẻ phía dưới (`11.5px`), tạo hình dáng thẻ bề thế, vững chãi.
  4. **Dịch chuyển khối xuống dưới & Cân đối nhịp điệu dọc**: Tăng khoảng cách các thành phần trong khối, thêm bus nối từ Camera vào đỉnh khối, phân bổ đều khoảng trống theo phương thẳng đứng.
  5. **Mũi tên đâm trực tiếp vào 3 thẻ AI**: Đưa bus phân nhánh SVG vào đỉnh khối tích hợp, điều chỉnh tọa độ 3 mũi tên phân nhánh đâm thẳng tắp và chạm sát mép trên của 3 thẻ `Lane Perception`, `Detection & Track`, `Depth & TTC`.
- **Đồng Bộ Màu Sắc & Luồng Tín Hiệu Xuyên Thấu Không Ngắt Quãng (Continuous Signal Flow & Vibrant Aesthetic)**:
  1. **Màu sắc và viền 3 thẻ AI con**: Thay thế nền tối chìm bằng nền phát quang nhẹ đồng bộ theme (`rgba(56,189,248,0.12)`, `rgba(16,185,129,0.12)`, `rgba(245,158,11,0.12)`), viền nét liền sáng rực 1.5px tương ứng màu tín hiệu, đổ bóng neon mềm mại.
  2. **Viền thẻ Immutable Contract Merge**: Chuyển thành viền nét liền `1.5px solid var(--purple-accent)` với nền tím phát quang nhẹ, đồng dạng với các khối chức năng.
  3. **Mở rộng chiều dọc khối tích hợp & Mũi tên chạm HUD**: Tăng padding dọc lên `14px 14px 12px 14px`, tăng khoảng cách bên trong `gap: 11px`, kéo dài mũi tên xuất dữ liệu xuống chạm thẳng đỉnh nhọn `polygon` vào mép trên của khối `REAL-TIME HUD & ALERTS`.
  4. **Giãn rộng khoảng cách các khối**: Tăng `min-height: 64px` cho 3 thẻ AI con, tạo không gian thoáng đãng, cân xứng hài hòa với toàn khung Slide.
  5. **Đường tín hiệu liên tục không ngắt quãng**: Trục tín hiệu chính màu cyan bắt đầu thẳng từ đáy khối Camera xuyên thấu qua ranh giới nét đứt vào bus ngang rồi rẽ 3 nhánh đâm trực tiếp vào 3 thẻ AI con; không dùng các đoạn nối phụ ngắt quãng bên ngoài viền.
  6. **Khắc phục triệt để gốc mũi tên xuất dữ liệu (Immutable Contract Merge ➔ HUD)**: Mũi tên xanh ngọc xuất phát trực tiếp 100% từ mép đáy của khối `Immutable Contract Merge`, chạy dọc xuyên tâm qua không gian thoáng giữa chân khối và xuyên qua viền đứt, đâm thẳng đầu mũi tên cắm vào mép trên của khối `REAL-TIME HUD & ALERTS`; triệt tiêu hoàn toàn hiện tượng mũi tên bị ngắt quãng hoặc bắt đầu từ đường viền nét đứt bên ngoài.
- **Tối Giản Hóa Kiến Trúc Bằng Lưu Đồ Trực Tiếp Tự Nhiên & Khóa Cứng Tiếp Điểm 0px**:
  - Loại bỏ hoàn toàn đường viền nét đứt của khối bao ngoài để xóa bỏ mọi rào cản nhân tạo.
  - **Triệt tiêu tận gốc lỗi hẫng mũi tên HUD**: Xóa bỏ vĩnh viễn thuộc tính `margin-top: auto` trên khối `.pipeline-node.output-node` và thiết lập `gap: 0; justify-content: center;` trên `.pipeline-diagram`.
  - Khóa cứng toàn bộ 6 tiếp điểm theo tọa độ vector liên tục 0px:
    1. Đáy khối Camera ➔ Đỉnh trục `y = 0` của Bus phân nhánh 1 ➔ 3 (chạm khít 0px).
    2. Đỉnh 3 mũi tên phân nhánh `y = 37` ➔ Mép trên của 3 thẻ AI con (chạm khít 0px).
    3. Đáy 3 thẻ AI con ➔ Đỉnh 3 đường vào của Bus hội tụ 3 ➔ 1 `y = 0` (chạm khít 0px).
    4. Mũi nhọn bus hội tụ `y = 33` ➔ Mép trên của khối `Immutable Contract Merge` (chạm khít 0px).
    5. Đáy khối `Immutable Contract Merge` ➔ Gốc đường tín hiệu ra `y = 0` (chạm khít 0px).
    6. Đỉnh nhọn mũi tên xanh ngọc `y = 37` ➔ Mép trên của khối `REAL-TIME HUD & ALERTS` (chạm khít 0px).
  - **Loại bỏ nhãn thừa và nút phụ**: Xóa bỏ hoàn toàn dòng chữ `⚡ INTEGRATED AI PIPELINE` và nút `PARALLEL / SYNC ↗`, giúp không gian phân nhánh luồng từ Camera ➔ 3 thẻ AI trở nên thanh thoát, tinh gọn, thẩm mỹ công nghiệp tối giản và trực diện 100%.

---

## 4. Hướng dẫn Kiểm tra
1. Mở tệp [adas_pipeline_architecture.html](file:///e:/KLTN-ADAS/reference/adas_pipeline_architecture.html) trực tiếp hoặc thông qua Slide 03 trên [adas_review_1_presentation.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation.html) / [adas_review_1_presentation_en.html](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html).
2. Kiểm tra trực quan:
   - Toàn bộ 6 trạm hiển thị đồng thời, vừa vặn không hề có thanh trượt ngang hay dọc.
   - Cột 6 (`Cockpit HUD`) nằm an toàn hoàn toàn bên trong mép phải màn hình, cách lề phải hơn 24px, không còn bị che khuất.
   - Khoảng trống 2 bên trái/phải màn hình được căn đều đặn, cân đối tuyệt đẹp.
   - Trục chính chạy thẳng tắp 180° từ Camera qua Detection & Tracking đến HUD.
   - Thanh Footer chia 3 cột đối xứng gương `1fr auto 1fr`: cụm Telemetry nằm ở chính giữa tâm màn hình, câu hướng dẫn bên trái hiển thị đầy đủ, và 3 dòng Legend bên phải thẳng hàng.
   - Kích thước chữ nội dung to, rõ ràng, đồng bộ, chuẩn trình chiếu máy chiếu.
   - Toàn bộ giao diện và bảng Inspector hiển thị 100% bằng tiếng Anh chuyên ngành.
3. Bấm vào từng khối để mở bảng Inspector và kiểm tra các thông số kỹ thuật.
4. Bấm nút **Pause Flow** / **Toggle Specs** trên Header để kiểm tra tính năng tương tác.
