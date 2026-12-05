# Cẩm Nang Đọc Hiểu Chi Tiết Bài Báo & Dự Án MonoClothoid-ADAS (Bản Giảng Giải Tiếng Việt)

> **Bài báo gốc**: *MonoClothoid-ADAS: Decoupled Monocular Perception and 3D Clothoid Fusion for Collision and Lane Warning*  
> **Tác giả**: Minh-Triet Nguyen — AiTA Lab, Department of Artificial Intelligence, FPT University, Ho Chi Minh City, Vietnam  
> **Tệp bản thảo đối chiếu**: `Research_paper/sn-article.tex` (chuẩn Springer Nature `sn-jnl`, mục tiêu *Journal of Real-Time Image Processing — JRTIP*)  
> **Đối tượng độc giả**: Sinh viên Công nghệ Thông tin / Trí tuệ Nhân tạo / Thị giác Máy tính tại Việt Nam và người nghiên cứu muốn nắm trọn tư duy kỹ thuật, toán học và thực nghiệm của toàn bộ dự án.

---

## Cách sử dụng tài liệu này

Tài liệu này **không phải bản dịch máy từng câu** của bài báo tiếng Anh. Thay vào đó, mỗi mục trong bài báo (từ Abstract đến Section 7, toàn bộ **10 Bảng** và **10 Hình**) đều được giảng giải theo cấu trúc 3 tầng tư duy:

1. **Bài toán & trực giác cốt lõi**: Điều gì đang xảy ra ngoài đời thực trên đường phố và mô hình cần giải quyết cái gì?
2. **Giải mã chi tiết kỹ thuật / công thức / bảng / hình**: Ý nghĩa vật lý của từng biến số, từng cột bảng và từng đường cong trên đồ thị.
3. **Góc nhìn phản biện ("Vì sao tác giả chọn cách này?")**: Lý do kỹ thuật, sự đánh đổi Pareto và cách trả lời các câu hỏi hóc búa từ hội đồng hoặc phản biện quốc tế.

---

## Mục Lục

- [Phần 0: Bức Tranh Tổng Thể & Giải Mã Abstract](#phần-0-bức-tranh-tổng-thể--giải-mã-abstract)
- [Phần 1: Introduction — Bối Cảnh, Thế Gọng Kìm 2 Chiều & 3 Đóng Góp](#phần-1-introduction--bối-cảnh-thế-gọng-kìm-2-chiều--3-đóng-góp)
- [Phần 2: Related Work — Bản Đồ Các Công Trình Liên Quan](#phần-2-related-work--bản-đồ-các-công-trình-liên-quan)
- [Phần 3: Benchmark Datasets & Curation Protocol — 4 Bộ Dữ Liệu & Chống Rò Rỉ](#phần-3-benchmark-datasets--curation-protocol--4-bộ-dữ-liệu--chống-rò-rỉ)
- [Phần 4: Proposed Methodology — Kiến Trúc 1 → 3 → 2 → 4 & Toán Học 3D Clothoid](#phần-4-proposed-methodology--kiến-trúc-1--3--2--4--toán-học-3d-clothoid)
- [Phần 5 (Phần A): Thực Nghiệm Phân Hệ 1–3 & Tối Ưu Runtime (Table 1–6, Fig. 2–7)](#phần-5-phần-a-thực-nghiệm-phân-hệ-13--tối-ưu-runtime-table-16-fig-27)
- [Phần 5 (Phần B): Kiểm Chứng OXTS, Ablation, 11 Cổng An Toàn & Đối Chứng Hệ Thống (Table 7–10, Fig. 8–9)](#phần-5-phần-b-kiểm-chứng-oxts-ablation-11-cổng-an-toàn--đối-chứng-hệ-thống-table-710-fig-89)
- [Phần 6: Failure Analysis, Scope Boundaries & Discussion (Fig. 10)](#phần-6-failure-analysis-scope-boundaries--discussion-fig-10)
- [Phần 7: Conclusion, Future Work & Declarations](#phần-7-conclusion-future-work--declarations)
- [Phụ Lục A: Bảng Tra Cứu Nhanh Thuật Ngữ ADAS & Thị Giác 3D](#phụ-lục-a-bảng-tra-cứu-nhanh-thuật-ngữ-adas--thị-giác-3d)
- [Phụ Lục B: 10 Câu Hỏi Phản Biện & Bảo Vệ Kinh Điển](#phụ-lục-b-10-câu-hỏi-phản-biện--bảo-vệ-kinh-điển)

---

## Phần 0: Bức Tranh Tổng Thể & Giải Mã Abstract

### 0.1. Bài toán của dự án là gì? (Nói một cách đời thường)
Hãy tưởng tượng bạn gắn **duy nhất một chiếc camera hành trình (RGB đơn mục)** lên kính lái ô tô — không có LiDAR đắt tiền, không có Radar sóng milimet, không có camera kép (Stereo), thậm chí không đọc dữ liệu góc lái hay tốc độ từ cổng CAN-bus của xe. Từ luồng video 2D đó, hệ thống phải liên tục trả lời **3 câu hỏi sống còn theo thời gian thực** (ít nhất 30 khung hình/giây, tức mỗi khung xử lý xong trong ≤ 35.0 ms, và dùng < 2.0 GB VRAM):

1. **Có ai/xe nào ở phía trước không, và họ đang ở làn của mình hay làn bên cạnh?**
2. **Họ cách mũi xe mình chính xác bao nhiêu mét và còn bao nhiêu giây nữa thì va chạm (TTC — Time-to-Collision)?** → Phục vụ **FCW** (*Forward Collision Warning*, tham chiếu chuẩn **ISO 15623**).
3. **Xe mình có đang bị trôi lệch khỏi làn đường không?** → Phục vụ **LDW** (*Lane Departure Warning*, tham chiếu chuẩn **ISO 17361**).

### 0.2. Giải mã từng câu trong Abstract (~198 từ chuẩn JRTIP)
Tóm tắt (Abstract) của bài báo được cô đọng đúng 5 nhịp logic mà biên tập viên tạp chí quốc tế luôn tìm kiếm:

- **Nhịp 1 — Ràng buộc cứng & Bài toán khó**:
  - ADAS chỉ dùng camera phải đạt độ trễ **≤ 35.0 ms (≥ 30 FPS)** và bộ nhớ **< 2.0 GB VRAM**, đồng thời phải vượt qua 3 chướng ngại: *(i)* nhập nhằng tỷ lệ độ sâu đơn mục (ảnh 2D không biết vật ở xa hay vật nhỏ), *(ii)* nhiễu gradient khi ép nhiều tác vụ học chung 1 xương sống (multi-task gradient interference), và *(iii)* báo động giả từ xe ở làn kế cận khi xe vào cua.
- **Nhịp 2 — Thế gọng kìm của các phương pháp cũ**:
  - Các mạng toàn cảnh 2D (panoptic networks như YOLOPv2, HybridNets, YOLOPX) bỏ qua độ sâu chuẩn mét nên không tính được TTC.
  - Ngược lại, các mô hình transformer dự đoán độ sâu chuẩn mét độc lập lại quá nặng, vượt xa ngân sách tính toán thiết bị biên.
- **Nhịp 3 — Giải pháp đề xuất (`MonoClothoid-ADAS`)**:
  - Một kiến trúc đơn mục **tách rời 4 giai đoạn** (*decoupled four-stage*): tách riêng 3 mạng chuyên biệt (**YOLOv10s** không cần NMS + bám vết Kalman–IoU, **UFLDv2-ResNet18** neo lai, và **Depth Anything V2 ViT-S** đã hiệu chuẩn mét), sau đó hợp nhất hình học trong không gian 3D bằng **động cơ đường cong Clothoid bậc 3** tích hợp đo chuyển động thị giác có mặt nạ vật thể (object-masked KLT VO), tổng hợp lề ảo (`VL2`) và hiệu chuẩn góc chúc/ngẩng camera trực tuyến (`Auto-FOE`).
- **Nhịp 4 — Kết quả thực nghiệm trên toàn bộ 21 chuỗi KITTI (8.008 khung hình, NVIDIA Tesla T4)**:
  - Tốc độ & bộ nhớ: **25.98 ms** độ trễ trung bình (**38.50 FPS**), đỉnh VRAM **1.70 GB**.
  - Độ chính xác tự hành & độ sâu: sai số tốc độ góc quay thân xe (OXTS yaw-rate MAE) **0.0186 rad/s** (tương quan Pearson **r = 0.960**), sai số độ sâu vùng gần trên dữ liệu hoàn toàn chưa từng thấy (unseen near-field MAE) **1.44 m**, và **triệt tiêu 98.73% báo động va chạm giả từ làn bên cạnh**.
- **Nhịp 5 — Đối chứng cùng GPU & Giới hạn trung thực**:
  - So sánh sòng phẳng trên cùng GPU Tesla T4 với `YOLOPv2`, `HybridNets`, `YOLOPX` (được gắn thêm đúng bộ tracking và depth giống hệt nhau): tăng **3D FCW F1 gấp 3.25×–3.77×** (đạt **65.99%**), tăng **Car MOTA thêm +8.71% đến +22.98%** (đạt **58.57%**), và tăng **2-class MOTA thêm +17.48% đến +27.87%**.
  - Chốt lại trung thực: thử nghiệm nhiệt độ/công suất trên phần cứng nhúng vật lý và chứng nhận ISO trên đường thử khép kín thuộc hướng phát triển tiếp theo.

> **Mẹo cho sinh viên**: Hãy chú ý cách tác giả viết Abstract — **không nhồi siêu tham số cài đặt** (như ngưỡng `0.30` hay kích thước `154×518`), **không lặp lại cùng một con số ở 2 câu liên tiếp**, và luôn **chốt rõ giới hạn nghiên cứu** ở câu cuối để tạo thiện cảm về sự khách quan khoa học.

---

## Phần 1: Introduction — Bối Cảnh, Thế Gọng Kìm 2 Chiều & 3 Đóng Góp

### 1.1. Bối cảnh thực tế (Đoạn 1)
- Theo Tổ chức Y tế Thế giới (WHO 2023), tai nạn giao thông cướp đi khoảng **1.19 triệu sinh mạng mỗi năm** trên toàn cầu, phần lớn do tài xế mất tập trung chốc lát, phanh trễ hoặc lệch làn ngoài ý muốn.
- Hai chức năng an toàn chủ động tiêu chuẩn là **FCW (ISO 15623)** và **LDW (ISO 17361)** giúp giảm mức độ nghiêm trọng của va chạm bằng cách giám sát liên tục hành lang di chuyển phía trước xe (ego driving corridor).
- Xe hạng sang dùng kết hợp Radar + LiDAR + Stereo, nhưng tổ hợp đa cảm biến đội chi phí linh kiện (BOM), tốn công hiệu chuẩn lại sau va quệt và tiêu thụ điện năng cao — gây khó khăn cho xe phổ thông hoặc thiết bị lắp thêm (aftermarket retrofit). Do đó, bài toán **ADAS chỉ dùng 1 camera RGB** có ý nghĩa thực tiễn rất lớn.

### 1.2. Thế gọng kìm kỹ thuật 2 chiều (Đoạn 2)
Đây là đoạn xương sống giải thích **tại sao bài toán này vẫn chưa được giải quyết trọn vẹn**:

| Nhánh tiếp cận hiện có | Đại diện tiêu biểu | Điểm mạnh | Hạn chế chí mạng trong ADAS |
| :--- | :--- | :--- | :--- |
| **1. Mạng đa nhiệm 2D dùng chung backbone (Panoptic)** | YOLOP, HybridNets, YOLOPv2, YOLOPX | Tốc độ khung hình 2D cao, VRAM thấp | Bỏ qua người đi bộ (VRU = 0%), không dự đoán độ sâu chuẩn mét để tính TTC, mặt nạ vùng lái 2D phẳng dễ tràn sang làn kế cận khi vào cua |
| **2. Hồi quy khoảng cách theo khung hộp (Box Regressor)** | Dist-YOLO, DECADE | Ước lượng nhanh một con số khoảng cách cho mỗi bbox | Không nhìn thấy độ cao mặt đường, lề đường hay độ cong làn xe → báo động giả liên tục với xe đỗ ven đường hoặc xe làn bên ở khúc cua |
| **3. Mô hình nền tảng độ sâu chuẩn mét (Depth Foundation)** | ZoeDepth, Metric3D v2, UniDepth, Depth Pro | Độ sâu chuẩn mét zero-shot rất tốt | Quá nặng: tốn **2.8–5.2 GB VRAM** và **45–76 ms/khung hình** → phá vỡ trần thời gian thực (≤ 35 ms) và bộ nhớ biên (< 2.0 GB) |

Ngoài ra, bài báo chỉ ra một lỗ hổng lớn về **phương pháp đánh giá** ở nhiều nghiên cứu trước: chỉ đo các chỉ số độc lập từng khung hình (`mAP`, `F1`, `AbsRel`) mà bỏ qua **sự mất ổn định động học theo thời gian** như hiện tượng *vẫy đuôi hành lang* (corridor tail-wagging), *trễ trả lái khi thoát cua* (curve-exit unwind lag), và *trôi quỹ đạo khi xe đứng yên* (stationary trajectory drift).

### 1.3. Giả thuyết trung tâm & 3 đóng góp cốt lõi (Đoạn 3)
**Giả thuyết trung tâm (Central Hypothesis)**:
> *Tách rời (decouple) ba tác vụ bám vết vật thể, phát hiện làn neo lai và ước lượng độ sâu chuẩn mét nén trong pha trích xuất đặc trưng, nhưng ghép nối chặt chẽ chúng về mặt hình học trong không gian 3D góc nhìn từ trên xuống (BEV) thông qua đo chuyển động thị giác có mặt nạ vật thể và lọc hành lang đường cong Clothoid bậc 3 — sẽ đạt độ ổn định bám vết cao hơn, tỷ lệ báo động giả thấp hơn, và chạy ổn định dưới 35 ms trong trần bộ nhớ biên 2.0 GB.*

Ba đóng góp chính được chứng minh xuyên suốt bài báo:
1. **Kiến trúc `MonoClothoid-ADAS` (`1 → 3 → 2 → 4`) + Cổng Tối Ưu Runtime**: Điều khiển bởi cổng kiểm định tương đương số học (Numerical Parity Gate) và cổng tốc độ (Speed Gate) cho Mixed-FP16 ONNX/TensorRT, đạt **25.98 ms** (**38.50 FPS**, **P95 = 29.52 ms**), **1,738.88 MB** VRAM trên 8.008 khung hình KITTI và vượt trội **3.25×–3.77×** về 3D FCW F1 so với các baseline panoptic cùng GPU.
2. **Giao thức hiệu chuẩn độ sâu không rò rỉ (Zero-Leakage) + Bộ lọc TTC động học**: Dùng hồi quy tuyến tính có trọng số Huber trên độ sâu nén `154×518` kết hợp `1D Adaptive Kalman` và công thức Optical Looming đã hiệu chỉnh (`TTC = 2A / A'`), hạ sai số vùng gần (1.5–15 m) trên 16 chuỗi OOD hoàn toàn mới từ **5.36 m xuống 1.44 m** (**13.94% AbsRel**).
3. **Động cơ hợp nhất Clothoid 3D không cần CAN-bus**: Kết hợp KLT VO che mặt nạ vật thể động, máy trạng thái 4 pha đánh lái, tổng hợp lề phải ảo (`VL2`) từ độ sâu và tự hiệu chuẩn đường chân trời (`Auto-FOE`), đạt **0.0186 rad/s** yaw-rate MAE (**r = 0.960**), **97.41%** khóa đứng yên trên dữ liệu GPS/IMU OXTS thật và **triệt tiêu 98.73% báo động giả làn kế cận** (`2,905 → 37`).

---

## Phần 2: Related Work — Bản Đồ Các Công Trình Liên Quan

Phần 2 chia các nghiên cứu liên quan thành đúng **3 nhánh tương ứng với 3 phân hệ** của hệ thống để dẫn dắt trực tiếp vào lý do chọn mô hình ở Phần 4:

### 2.1. Phát hiện vật thể & Bám vết đa đối tượng thời gian thực (Detection & MOT)
- **Vì sao chọn YOLOv10s thay vì YOLOv8s / YOLO11s?**
  - `YOLOv8` và `YOLO11` vẫn dùng gán nhãn một-nhiều (one-to-many) nên bắt buộc phải chạy hậu xử lý **NMS (Non-Maximum Suppression)** ở pha suy luận. NMS gây ra độ trễ biến thiên theo mật độ đám đông và làm hộp giới hạn (bbox) nhảy giật khi vật thể bị che khuất một phần.
  - `YOLOv10` giải quyết triệt để bằng cơ chế *gán nhãn kép nhất quán* (consistent dual assignments): lúc huấn luyện học đồng thời đầu một-nhiều (giàu tín hiệu gradient) và đầu một-một, nhưng lúc triển khai **chỉ giữ đầu một-một**, bỏ hẳn NMS (NMS-free).
- **Vì sao chọn ByteTrack thuần NumPy thay vì StrongSORT / BoT-SORT?**
  - `StrongSORT` và `BoT-SORT` phải cắt ảnh từng vật thể (per-crop) rồi chạy thêm mạng trích xuất đặc trưng nhận diện lại (**ReID**). Khi xe đi vào ngã tư đông có 20–30 xe, thời gian chạy ReID tăng tuyến tính theo số vật thể, làm vỡ ngân sách 35 ms.
  - `ByteTrack` và `OC-SORT` chỉ dựa vào chuyển động (Kalman + IoU), không tốn chi phí ReID. Tuy nhiên bản cài đặt gốc của ByteTrack phụ thuộc thư viện biên dịch Cython bên ngoài (khó đóng gói đa nền tảng) và rất nhạy với ngưỡng thứ cấp `track_low_thresh` — bài báo giải quyết bằng bản cài đặt **thuần NumPy** cộng thực nghiệm tìm điểm tối ưu `track_low_thresh = 0.30`.

### 2.2. Phát hiện làn đường dưới điều kiện che khuất (Lane Detection)
- **Nhóm truyền thông điệp theo từng pixel (`SCNN`, `RESA`)**: Học tốt ngữ cảnh toàn cục khi đường bị đổ bóng hoặc che khuất, nhưng bộ giải mã tích chập dày đặc tốn **28–133 ms/khung** — riêng một mình tác vụ làn đã "ăn hết" toàn bộ ngân sách 35 ms của cả hệ thống ADAS.
- **Nhóm neo đường thẳng (`LaneATT`, `CLRNet`)**: Đạt CULane F1 rất cao (**76.5%–80.5%**), nhưng vẫn tốn **20–25 ms**, không còn đủ quỹ thời gian GPU cho Detection và Depth chạy song song.
- **Nhóm phân loại thứ tự theo hàng/cột siêu nhanh (`UFLD`, `UFLDv2`)**: Rút ngắn suy luận xuống **< 5 ms** nhờ cơ chế **neo lai** (hybrid anchors: dùng neo ngang theo hàng cho 2 làn trung tâm, và neo dọc theo cột cho 2 làn ngoài có độ nghiêng lớn). Điểm yếu duy nhất của `UFLDv2` là nó chỉ nhìn hình ảnh 2D nên sẽ "im lặng" khi gặp đường đô thị không kẻ vạch sơn mà chỉ có bó vỉa bê tông → đây chính là lý do tác giả thiết kế thêm cơ chế **lề ảo `VL2` từ độ sâu 3D** ở Giai đoạn 4.

### 2.3. Độ sâu đơn mục chuẩn mét & Hệ thống lái hợp nhất (Metric Depth & Panoptic)
- **Camera Stereo (`StereoSGBM`)**: Đòi hỏi hai camera giữ khoảng cách đáy (baseline) cứng tuyệt đối; chỉ cần rung lắc nhiệt làm lệch vài phần mười độ là sai số khoảng cách ở xa tăng vọt.
- **Mô hình nền tảng độ sâu chuẩn mét (`ZoeDepth`, `Metric3D v2`, `UniDepth`, `Depth Pro`)**: Giải quyết tốt bài toán nhập nhằng tiêu cự nhờ kiến trúc ViT lớn (**110M–300M+ tham số**), nhưng cần **45–76 ms** và **> 2.8 GB VRAM**.
- **`Depth Anything V2 Metric ViT-Small`**: Chưng cất tri thức hình học từ mạng thầy huấn luyện trên dữ liệu tổng hợp sang mạng trò nhẹ chỉ **24.8M tham số** (fine-tune trên Virtual KITTI). Khi nén đầu vào xuống `154×518`, tốc độ chạy rơi xuống dưới 10 ms. Tuy nhiên, việc nén độ phân giải tạo ra **độ trôi tỷ lệ độ sâu có hệ thống (systematic metric scale drift)** — chưa được kiểm định bài bản dưới điều kiện tách tập hoàn toàn không trùng chuỗi (strict OOD). Bài báo điền chính xác khoảng trống này.

---

## Phần 3: Benchmark Datasets & Curation Protocol — 4 Bộ Dữ Liệu & Chống Rò Rỉ

### 3.1. Bộ 4 dữ liệu chuẩn (Không cắt xén khung hình heuristic)
Để tránh hiện tượng "tự huấn luyện rồi tự chấm trên cùng một bộ dữ liệu", mỗi phân hệ được kiểm định độc lập trên bộ dữ liệu chuẩn mực của chính miền đó trước khi ghép lại thành hệ thống hoàn chỉnh — và **tuyệt đối không cắt bớt khung hình** trong pha đánh giá:

1. **BDD100K (10 lớp giao thông)** — dùng cho **Phân hệ 1 (Detection)**:
   - **100.000 ảnh** lái xe đô thị (`70k` train, `10k` val, `20k` test, độ phân giải `1280×720`) gồm 10 lớp: `car`, `truck`, `bus`, `train`, `rider`, `motorcycle`, `bicycle`, `pedestrian`, `traffic sign`, `traffic light`.
   - **Điểm kỹ thuật đáng chú ý**: Trong bộ nhãn gốc BDD100K có các tên gọi biến thể/đồng nghĩa dễ bị bỏ sót khi chuyển sang định dạng YOLO. Bước chuẩn hóa tên lớp (*Category alias rectification*) đã khôi phục lại **755.927 nhãn** ở nhóm đối tượng dễ tổn thương (**91.405** người đi bộ, **7.225** xe đạp, **3.002** xe máy).
2. **CULane (9 kịch bản đường thực tế)** — dùng cho **Phân hệ 2 (Lane Detection)**:
   - Gồm 9 kịch bản ở độ phân giải `1640×590`: `Normal`, `Crowded`, `Night`, `No line`, `Shadow`, `Arrow`, `Dazzle` (chói đèn), `Curve` (cua), `Crossroad` (ngã tư).
3. **KITTI Depth & 64-Beam Velodyne LiDAR** — dùng cho **Phân hệ 3 (Hiệu chuẩn độ sâu gốc)**:
   - Gồm **1.000 ảnh** đánh giá độ sâu dày đặc độc lập + **4.294 cặp điểm khớp** giữa vật thể và quét LiDAR 64 tia (`1242×375`) để kiểm định hiệu chuẩn OLS ở độ phân giải gốc.
4. **KITTI Tracking + Dữ liệu GPS/IMU OXTS chính thức** — dùng cho **Toàn hệ thống (MOT, Depth OOD, VO, FCW, Ablation)**:
   - Toàn bộ **21 chuỗi chính thức** (**8.008 khung hình liên tục** ở tần số **10.0 Hz**, Δt = 0.10 s), có đủ hộp 3D định hướng (`label_02`) và cảm biến gia tốc/tốc độ góc/vận tốc thật của xe (`oxts`).

### 3.2. Thiết kế chống rò rỉ dữ liệu cực chặt: Virtual-KITTI-Overlap vs. Strict OOD
> **Đây là một trong những điểm cộng lớn nhất về liêm chính khoa học của bài báo mà sinh viên nên học hỏi!**

- **Vấn đề tiềm ẩn (Data Leakage)**: Trọng số công khai `Depth Anything V2 Metric` vốn được nhóm tác giả gốc fine-tune trên bộ dữ liệu tổng hợp **Virtual KITTI** — mà Virtual KITTI lại được dựng mô phỏng từ chính **5 chuỗi của KITTI Tracking** là `0001`, `0002`, `0006`, `0018`, và `0020`!
- Nếu đem toàn bộ 21 chuỗi KITTI ra đo gộp một cục, phản biện sẽ bắt bẻ: *"Mô hình đã từng 'nhìn thấy' 5 chuỗi đó trong lúc huấn luyện rồi, con số sai số bị lạc quan giả tạo!"*
- **Cách xử lý minh bạch của bài báo**: Tách rạch ròi 21 chuỗi thành 2 tập không giao nhau:
  - **Virtual-KITTI-Overlap**: 5 chuỗi (`0001, 0002, 0006, 0018, 0020`) — **2.126 khung hình**.
  - **Strict Held-Out Out-of-Domain (Strict OOD)**: 16 chuỗi còn lại hoàn toàn mới — **5.882 khung hình**.
  - Khi hiệu chuẩn độ sâu, bài báo khớp tham số `(α, β)` **chỉ trên 5 chuỗi overlap** rồi đem chấm điểm "mù" hoàn toàn trên **16 chuỗi Strict OOD**!
- Ngoài ra, cho các thực nghiệm bóc tách module (9 biến thể Ablation trên GPU) và kiểm định 11 cổng động học, bài báo soi kỹ thêm tập chuẩn **3 chuỗi (`0000`, `0001`, `0002` — 834 khung hình)** vì 3 chuỗi này hội tụ đủ các kịch bản biên khó nhất: cua gắt, hành lang xe đỗ hai bên và xe dừng hẳn.

### 3.3. Xử lý mất cân bằng lớp & Tiền xử lý đầu vào (Mục 3.2)
- **Mất cân bằng lớp cực đoan trên BDD100K**: Tỷ lệ giữa `car` (**713.206** mẫu) và `train` (**156** mẫu) lên tới **4.571,83 : 1**.
  - Giải pháp: Kết hợp **CSAS (Class × Scale-Aware Sampler)** + **Focal Loss (γ = 2.0)**, tăng tần suất lấy mẫu các lớp hiếm lên **1.8×–3.5×** *chỉ trong tập train* sau khi đã chia tách chuỗi chuẩn (không bao giờ chạm vào tập val/test).
- **Kích thước tensor đầu vào cho 3 mạng**:
  - `YOLOv10s`: `640 × 640` (letterbox giữ nguyên tỷ lệ khung hình).
  - `UFLDv2-R18`: `320 × 1600` (cắt giữ 60% phần mặt đường phía dưới ảnh).
  - `Depth Anything V2`: `154 × 518` (`max_edge = 518`, cả 154 và 518 đều chia hết cho kích thước patch `14` của Vision Transformer: `154 = 11 × 14`, `518 = 37 × 14`).
- **Active Driving ROI Band cho camera hành trình 16:9 (`1920 × 1080`)**: Ảnh KITTI có tỷ lệ siêu rộng (~3.3:1) còn camera hành trình dân dụng là 16:9 (~1.78:1). Thay vì bóp méo hình hay phải huấn luyện lại trọng số, hệ thống cắt bỏ dải trời tĩnh phía trên và nắp capo tĩnh phía dưới trước khi đưa vào lưới `154 × 518`, giữ nguyên tỷ lệ hình học vật thể.

---

## Phần 4: Proposed Methodology — Kiến Trúc `1 → 3 → 2 → 4` & Toán Học 3D Clothoid

Phần 4 là "trái tim kỹ thuật" của toàn bộ dự án. Để dễ hình dung, hãy đọc song song với **Hình 1 (`Fig. 1`)** trong bài báo.

### 4.1. Kiến trúc tách rời có điều chuẩn chéo (`1 → 3 → 2 → 4`) và Giải mã Hình 1 (`Fig. 1`)
- **Tại sao thứ tự thực thi là `1 → 3 → 2 → 4` mà không phải chạy song song mù (`1 || 2 || 3 → 4`)?**
  - Nếu chạy song song độc lập hoàn toàn (naive parallel ensemble), các phân hệ không tận dụng được thông tin của nhau.
  - Ở `MonoClothoid-ADAS`, **Giai đoạn 1 (Phát hiện & Bám vết vật thể động)** chạy đầu tiên (chỉ mất 3.46 ms trên TensorRT FP16) để tạo ra **tập hộp giới hạn (2D boxes) và mặt nạ vật thể động (dynamic object masks)** — biểu diễn bằng **mũi tên nét đứt trên Hình 1**.
  - Mặt nạ vật thể động này đóng vai trò *điều chuẩn chéo* (cross-regularization) cho 2 giai đoạn phía sau:
    1. **Nuôi Giai đoạn 3 (Độ sâu & TTC)**: Chỉ trích xuất độ sâu bên trong vùng lõi an toàn của từng hộp vật thể đã bám vết, đồng thời chạy bám vết ByteTrack trên CPU **chồng lấp bất đồng bộ** với GPU.
    2. **Nuôi Giai đoạn 4 (Hợp nhất Clothoid 3D)**: Che sạch xe cộ và người đi bộ khỏi mặt đường trước khi tính luồng quang học KLT (Optical Flow) và ước lượng mặt phẳng đường 3D. Nhờ vậy, một chiếc xe buýt chạy ngang qua mặt camera **không bao giờ làm nhiễu** tốc độ hay góc quay thân xe của chính mình!

- **Giải mã các khối trên Hình 1 (`Fig. 1`)**:
  - **Khối 0 (`Monocular Input`)**: Luồng ảnh RGB đơn (USB / CSI / KITTI), cắt vùng lái chủ động (`Active Driving ROI Band`) và đi qua bộ đệm ghi đè 1 khe (`maxsize = 1`, triệt tiêu hoàn toàn độ trễ xếp hàng khung hình).
  - **Khối 1 (`Detection & MOT`)**: `YOLOv10s` (TensorRT FP16: `3.46 ms`) + `Pure-NumPy ByteTrack (low=0.30)` (`0.90 ms`, `58.6% Car MOTA`).
  - **Khối 3 (`Metric Depth & TTC`)**: `Depth Anything V2 ViT-S (518 px)` (ORT-CUDA Mixed-FP16: `6.90 ms`) + `LiDAR OLS + ROI 20% Inset` + `1D Kalman + Looming` (`0.76 ms`).
  - **Khối 2 (`Hybrid-Anchor Lane`)**: `UFLDv2 ResNet-18 {0, 1, 2, 3}` (PyTorch FP16 do Speed Gate giữ lại: `8.86 ms`) + `B-Spline + EMA (-71.4% Jitter)` → xuất vạch làn vật lý `L1, L2`.
  - **Khối 4 (`Clothoid 3D Geometry Fusion`)**: Hợp nhất tất cả trong `5.27 ms` (đạt `11/11 PASS`) gồm KLT VO che vật thể, mặt phẳng đường 3D (`Free-Space 97.1%`, lề ảo `VL2`), 5 làn Clothoid bậc 3 (`-93.8%` rung điểm ảnh, `0` khung trễ thoát cua), hiệu chuẩn chân trời `Auto-FOE`, và bộ lọc làn nghiêm ngặt (`98.7%` triệt tiêu báo động giả làn kế cận).
  - **Khối 5A (`ISO Safety Engine`)**: Quy tắc cảnh báo `ISO 15623 FCW` (`Critical 1.6s / Caution 2.7s`), `ISO 17361 LDW` (`Offset 0.70m / 0.40s`), `0` lần vẽ đè che khuất người đi bộ (`0 VRU Draw-Over`).
  - **Khối 5B (`Edge Runtime`)**: Kiến trúc 5 luồng tách rời, schema bất biến giữa các luồng, ghi nhật ký `SHA-256` chống chỉnh sửa, đóng gói runtime ONNX/TRT khả chuyển (`Portable ONNX/TRT Runtime`).

---

### 4.2. Giai đoạn 1: Phát hiện không NMS (`YOLOv10s`) & Bám vết `ByteTrack` thuần NumPy
- **Phát hiện (`YOLOv10s`)**: Không cần hậu xử lý NMS vì đầu suy luận một-một tự xuất ra danh sách khung hộp không trùng lặp → độ trễ ổn định dù đường vắng hay đông xe.
- **Bám vết (`Pure-NumPy ByteTrack`)**:
  - Cài đặt hoàn toàn bằng NumPy (không phụ thuộc Cython), giải bài toán gán cặp tuyến tính tối ưu Kuhn–Munkres (Hungarian) với độ phức tạp `O(N² M)` trên CPU trong lúc GPU đang chạy Depth và Lane.
  - **Cơ chế ghép cặp 2 vòng**:
    - *Vòng 1 (Ưu tiên cao)*: Các phát hiện có độ tin cậy `c ≥ 0.50` được ghép với các quỹ đạo Kalman đang hoạt động.
    - *Vòng 2 (Cứu vật thể bị che khuất)*: Các phát hiện độ tin cậy trung bình `0.30 ≤ c < 0.50` được ghép với các quỹ đạo chưa khớp ở Vòng 1, kèm bộ đệm lưu giữ **30 khung hình** (tương đương 3.0 giây ở 10 Hz) để không bị mất ID khi xe đi qua bóng râm hoặc sau cột đèn.

---

### 4.3. Giai đoạn 2: Biểu diễn làn neo lai (`UFLDv2-R18`) & Làm mượt thời gian
- **Cấu trúc đầu ra 4 khe cố định `{0, 1, 2, 3}`**:
  - `0`: vạch ngoài trái; `1` (`L1`): vạch trái làn xe mình; `2` (`L2`): vạch phải làn xe mình; `3`: vạch ngoài phải.
  - Các điểm neo được giải mã nhất quán **từ đường chân trời xuống nắp capo**.
- **Làm mượt `B-Spline` bậc 3 + `EMA (α_EMA = 0.70)`**:
  - Vạch làn dự đoán từng khung hình thường bị rung nhẹ sang trái/phải. Khớp đường cong B-Spline bậc 3 kết hợp trung bình trượt hàm mũ (EMA) giúp **giảm 71.4% độ rung ngang giữa các khung hình** với chi phí CPU gần như bằng 0 (**+0.08 ms**).

---

### 4.4. Giai đoạn 3: Độ sâu chuẩn mét hiệu chuẩn LiDAR & Tính toán TTC động học

#### (a) Cắt vùng lõi không đối xứng (`ROI 20% Inset`) & Công thức hiệu chuẩn (1)
- **Trực giác**: Nếu lấy trung bình độ sâu trên toàn bộ hộp bounding box 2D của một chiếc xe, 4 góc trên của hộp thường chứa **bầu trời hoặc tòa nhà ở xa (50–80 m)**, còn cạnh dưới dính **mặt nhựa đường**, làm sai lệch khoảng cách thật.
- **Giải pháp**: Cắt bỏ 20% bề rộng ở hai bên trái/phải, 10% phía trên và 25% phía dưới hộp để lấy đúng phần thân xe đặc:
  ```text
  R_ROI = [ x1 + 0.20*w,  y1 + 0.10*h,  x2 - 0.20*w,  y2 - 0.25*h ]
  ```
- Sau đó lấy **trung vị (median)** (chống nhiễu cực tốt hơn trung bình) và áp dụng **Công thức (1)**:
  ```text
  Z_calib = s_f * ( α * median_{(u,v) in R_ROI}( Z_pred(u, v) ) + β )
  ```
  Trong đó:
  - `s_f = f_u / f_ref`: hệ số tỷ lệ tiêu cự để quy đổi giữa các camera có tiêu cự khác nhau.
  - `(α, β)`: cặp tham số tuyến tính được khớp chặt chẽ trên bề mặt vật thể thật **tách biệt chuỗi** cho đúng độ phân giải đầu vào đang chạy (`154 × 518`).

#### (b) Vì sao chọn `1D Adaptive Kalman` thay vì `Theil-Sen` khi chạy trực tuyến?
- Để tính thời gian va chạm `TTC = Z / v_closing`, ta cần đạo hàm khoảng cách theo thời gian (`v_z = dZ/dt`). Nếu lấy hiệu thô 2 khung liên tiếp `(Z_k - Z_{k-1}) / Δt`, sai số độ sâu nhỏ bị khuếch đại lên 10 lần ở tần số 10 Hz (`MAE_v = 3.97 m/s`!).
- Bài báo khảo sát 2 bộ lọc tốc độ tiến gần:
  1. **Theil-Sen cửa sổ trượt 7 khung**: Lấy trung vị của tất cả các độ dốc cặp điểm trong 7 khung gần nhất → rất kháng nhiễu ngoại lai khi đánh giá offline, **nhưng bị trễ khởi động 7 khung (0.70 s ở 10 Hz)** khi có xe tạt đầu bất ngờ và không có cơ chế giữ quán tính khi bị che khuất.
  2. **1D Adaptive Kalman (được chọn cho pipeline trực tuyến)**: Trạng thái `x_k = [Z_k, v_{z,k}]^T` với ràng buộc gia tốc vật lý tối đa `|v_{z,k} - v_{z,k-1}| ≤ a_max * Δt` (`a_max = 6.0 m/s²`), cập nhật đệ quy độ phức tạp `O(1)` ngay từ khung thứ 2 và tự giữ quán tính (inertial coasting) khi mất dấu tạm thời.

#### (c) Công thức dự phòng `Optical Looming` đã hiệu chỉnh (`TTC_loom = 2A / A'`)
- **Ý nghĩa vật lý (rất hay được hỏi khi bảo vệ!)**:
  - Theo phép chiếu lỗ kim, diện tích hộp 2D của một chiếc xe trên ảnh tỷ lệ nghịch với **bình phương khoảng cách**: `A ∝ 1 / Z²`.
  - Lấy đạo hàm log hai vế theo thời gian:
    ```text
    dA / A = -2 * (dZ / Z)   ⇒   TTC = -Z / (dZ/dt) = 2 * A / (dA/dt)
    ```
  - **Chú ý hệ số `2` cực kỳ quan trọng**: Nhiều tài liệu cài đặt nhầm `A / A'` (bị hụt mất một nửa thời gian va chạm thật!). Bài báo dùng công thức vật lý đúng `TTC_loom = 2 * A_k / (ΔA / Δt)` để gia cố cho `TTC_kalman = max(0.1, Z_k / v_closing)` khi vật thể đang tiến lại gần (`v_closing > 0.30 m/s`), và tự dọn bộ nhớ các track cũ quá `TTL = 3.0 s`.

---

### 4.5. Giai đoạn 4: Động cơ Hợp nhất Hành lang Clothoid 3D (Không cần CAN-bus)

Đây là phần sáng tạo hình học cốt lõi giúp hệ thống đánh bại các mạng 2D panoptic tới **3.25×–3.77×** về 3D FCW F1:

#### (a) Đo chuyển động xe bằng thị giác có mặt nạ vật thể (`Object-Masked KLT VO + Depth`)
- Các điểm đặc trưng KLT thưa chỉ được bám vết trên **nền tĩnh** (nằm ngoài các hộp vật thể động đã giãn nở và phía trên đường cắt nắp capo).
- Ghép dịch chuyển điểm ảnh KLT với độ sâu chuẩn mét từ Giai đoạn 3, giải bằng bình phương tối thiểu lặp trọng số **Huber IRLS** (tự động hạ trọng số điểm nhiễu) để suy ra **vận tốc tiến `v_ego`** và **tốc độ góc quay thân xe `ω` (yaw rate)** mà hoàn toàn không cần nối dây CAN-bus hay IMU.

#### (b) Đường cong Clothoid bậc 3 neo tại nắp capo — Công thức (2)
- Trong kỹ thuật cầu đường, đường cong chuyển tiếp giữa đoạn thẳng và cung tròn là đường cong **Clothoid** (độ cong biến thiên tuyến tính theo chiều dài cung `s`).
- Hệ thống mô hình hóa tim làn xe mình trong mặt phẳng nhìn từ trên xuống (BEV) bằng **Công thức (2)**:
  ```text
  x(s) = (1/2) * k_0 * s² + (1/6) * γ * s³,    với   k_0 = ω / max(v_ego, v_min)
  ```
  Trong đó:
  - `k_0`: độ cong tức thời tại mũi xe (bằng tốc độ góc `ω` chia cho vận tốc `v_ego`, có kẹp mẫu `v_min` để không chia cho 0 khi xe đứng yên).
  - `γ`: tốc độ biến thiên độ cong theo cung đường (clothoid curvature rate).
- **Máy trạng thái 4 pha đánh lái (`STRAIGHT → ENTERING → APEX → EXITING`)**:
  - Tự động điều chỉnh hệ số làm mượt không-thời gian trên **53 hàng neo mặt đường**:
    - Khi đi thẳng (`STRAIGHT`): nén nhiễu để hành lang không tự uốn cong giả.
    - Khi vào cua (`ENTERING`) và đỉnh cua (`APEX`): phản ứng nhanh theo độ cong thực.
    - Khi trả lái thoát cua (`EXITING`): xả nhanh độ cong để **triệt tiêu trễ thoát cua (`0` khung hình)**.
    - Khi xe đứng yên: khóa cứng độ trôi hành lang về **0.000 px**.

#### (c) Lề đường ảo (`VL2`), Chờ ngã tư (`Intersection Standby`) & Tự hiệu chuẩn chân trời (`Auto-FOE`)
- **Tổng hợp lề phải ảo (`VL2`) từ độ sâu 3D**: Chiếu ngược các điểm ảnh mặt đường (không dính vật thể) qua tham số nội camera `(f_u, f_v, c_u, c_v)` và chiều cao gắn camera `h_cam` để tính pháp tuyến bề mặt và độ chênh cao độ. Khi gặp **bó vỉa nhô cao ≥ 0.14 m** hoặc dãy xe đỗ che mất vạch sơn phải `L2`, hệ thống dựng ranh giới phải ảo `VL2` để giữ hành lang an toàn.
- **Tự động chuyển `LDW Standby` tại ngã tư rộng**: Khi bề rộng không gian trống mặt đường đạt **≥ 12.0 m** (ngã tư rộng không vạch kẻ), hệ thống chủ động đưa LDW về trạng thái `Standby` theo tinh thần ISO 17361 thay vì tự "bịa" ra vạch làn giả.
- **Tự hiệu chuẩn góc chúc/ngẩng trực tuyến (`Online Huber Auto-FOE`)**: Khi xe chạy thẳng ổn định (`v_ego ≥ 3.5 m/s`, `|ω| ≤ 0.025 rad/s`), mọi vector luồng quang học nền tĩnh đều tỏa ra từ một điểm duy nhất gọi là **Tâm giãn nở (Focus of Expansion — FOE)** `(u_0, v_0)` nằm đúng trên đường chân trời. Hệ thống giải hệ phương trình tuyến tính trọng số Huber:
  ```text
  Δv_i * u_0 - Δu_i * v_0 = Δv_i * u_{m,i} - Δu_i * v_{m,i}
  ```
  trong **< 0.02 ms/khung hình** để tự động bù lại sai số khi camera bị xô lệch góc chúc/ngẩng theo thời gian.

---

### 4.6. Biên dịch Mixed-FP16 & Kiến trúc thực thi không trễ hàng đợi (Zero-Queue-Lag)
- **Mixed-FP16 thông minh (tránh `NaN` của ViT)**: Toàn bộ 3 mạng xuất sang `ONNX Opset 17 Mixed-FP16`. Các lớp tích chập và nhân ma trận chạy `FP16` để tăng tốc, nhưng các lớp nhạy tràn số của Vision Transformer (`LayerNorm`, `softmax`, đầu hồi quy độ sâu mét) được **khóa cứng ở `FP32`** để đảm bảo `0 NaN`.
- **Cổng Kiểm Định Tự Động (Automated Parity & Speed Gates)**: Không chuyển đổi mù quáng! Một backend tối ưu (TensorRT / ORT-CUDA / DirectML) chỉ được kích hoạt khi vượt qua đồng thời:
  - **Numerical Parity Gate**: `Det Recall@IoU50 ≥ 90%`, `Depth MAE ≤ 0.04 m`, `P99 ≤ 0.15 m`, `0 NaN`, `Lane |Δx| ≤ 1.5 px`.
  - **Speed Gate**: Phải thực sự nhanh hơn `PyTorch FP16` gốc trên chính phần cứng đích.
- **Kiến trúc 5 luồng tách rời (`maxsize = 1`)**: Đọc camera, Suy luận AI, Vẽ HUD 60 Hz, Cảnh báo âm thanh, và Ghi nhật ký `SHA-256` chạy trên 5 luồng riêng biệt nối qua bộ đệm ghi đè 1 khe — đảm bảo HUD luôn hiển thị khung hình mới nhất mà không bao giờ bị trễ dồn (queue lag).

---

## Phần 5 (Phần A): Thực Nghiệm Phân Hệ 1–3 & Tối Ưu Runtime (Table 1–6, Fig. 2–7)

> **Quy ước liêm chính khoa học xuyên suốt Phần 5**: Mọi phép đo thực nghiệm đều chạy trên **NVIDIA Tesla T4 (16 GB GDDR6)** với 100% dữ liệu thực (không cắt xén khung hình). Số liệu tự đo trên cùng phần cứng được gắn nhãn `[Measured T4]` (hoặc `[T4]`), còn số liệu trích từ bài báo gốc cho các mô hình tham chiếu được tách riêng bằng nhãn `[Ref]`.

---

### 5.1. Phân hệ 1: Đánh giá Phát hiện đa thế hệ & Ablation Bám vết (Table 1–2, Fig. 2–3)

#### (a) Table 1 & Fig. 2 — So sánh 4 thế hệ YOLO trên 10 lớp BDD100K
- **Thiết lập thực nghiệm**: Cả 4 mô hình (`YOLOv10n`, `YOLOv8s`, `YOLO11s`, `YOLOv10s`) được huấn luyện cùng siêu tham số (**100 epochs**, `640×640`, seed `17`) trên BDD100K 10 lớp.
- **Giải mã các cột quan trọng của Table 1**:
  - `Params` / `FLOPs` / `Weights`: Kích thước mô hình và chi phí tính toán.
  - `mAP_50` / `mAP_{50-95}` / `Prec.` / `Recall`: Độ chính xác phát hiện trung bình trên 10 lớp.
  - `Net Fwd (ms)` + `NMS (ms)` = `Total Det (ms)`: Tách riêng thời gian suy luận mạng và chi phí hậu xử lý NMS.
  - `Track FPS`: Tốc độ thực tế khi chạy kèm vòng bám vết.
- **Kết luận rút ra từ Table 1 & Fig. 2**:
  - `YOLOv10s (Selected)` đạt `mAP_{50-95} = 30.22%` (ngang bằng `YOLO11s` và sát `YOLOv8s` 30.40%), nhưng **giảm 35.7% tham số** so với `YOLOv8s` (`7.2 M` vs `11.2 M`), **giảm 24.5% FLOPs** (`21.6 G` vs `28.6 G`), và **xóa sổ hoàn toàn 0.91–0.93 ms chi phí NMS (`NMS = 0.00 ms`)**, giúp tổng thời gian phát hiện chỉ còn **8.82 ms** (nhanh hơn `YOLOv8s` 8.6% và `YOLO11s` 15.4%).
  - Trên **Fig. 2b** (đường biên Pareto độ chính xác – độ trễ), `YOLOv10s` nằm chính xác trên góc tối ưu trên-trái (chính xác cao, độ trễ thấp, diện tích bong bóng tham số nhỏ).

#### (b) Table 2 & Fig. 3 — Kiểm chứng MOT 2 lớp (Car + Pedestrian), Multi-Seed và ByteTrack Sweep
- **Giao thức đánh giá chuẩn KITTI 2 lớp**: Gộp `Car + Van → Car`, giữ `Pedestrian → Pedestrian`, bỏ qua vùng `DontCare`, ngưỡng khớp `IoU ≥ 0.50`.
- **3 tầng thực nghiệm trong Table 2**:
  1. **So sánh kiến trúc & xác nhận 3 hạt giống (`N = 3`: seeds 17, 29, 43 trên 834 khung hình)**:
     - Từ `YOLOv10s COCO Pretrained` (`43.97%` MOTA) sang fine-tune BDD100K tăng vọt lên **55.09 ± 0.87% MOTA**, **71.63 ± 0.75% IDF1**, **59.55 ± 0.82% HOTA** — cao nhất trong tất cả các kiến trúc, đồng thời giảm **14.3% ID Switches** so với `YOLOv8s` (`46.0` vs `53.7`) và giảm **8.2× phương sai Precision trên BDD100K** (`±0.62%` vs `±5.08%`).
  2. **Quét ngưỡng thứ cấp ByteTrack (`track_low_thresh = 0.10, 0.20, 0.30` trên TRT 3.46 ms — minh họa trên Fig. 3)**:
     - Đặt `low = 0.30` đạt điểm tốt nhất đồng thời trên cả 4 chỉ số: **MOTA = 50.77%**, **IDF1 = 71.23%**, **HOTA = 58.47%** và ít **ID_Sw nhất (56)**.
     - *Trực giác*: Nếu hạ `low` quá thấp (`0.10`), ByteTrack ghép nhầm nhiều hộp nhiễu nền vào track cũ làm tăng báo động giả; nâng lên `0.30` lọc sạch nhiễu mà vẫn cứu tốt các xe bị che khuất một phần.
  3. **Mở rộng toàn bộ 21 chuỗi KITTI (8.008 khung hình, 42.071 nhãn thật)**:
     - Riêng lớp xe hơi (`Car Class Only`, 30.601 GT): **MOTA = 58.57%**, **IDF1 = 74.41%**, **HOTA = 62.95%** (`285 ID_Sw`).
     - Chuẩn 2 lớp (`Official 2-Class All`, 42.071 GT): **MOTA = 53.75%**, **IDF1 = 70.10%**, **HOTA = 58.32%**.
     - Tách rạch ròi theo miền: **58.64% MOTA** trên 5 chuỗi VKITTI-Overlap và **51.66% MOTA** trên 16 chuỗi Strict OOD.

---

### 5.2. Phân hệ 2: Phát hiện làn trên 9 kịch bản CULane (Table 3 & Fig. 4)
- **Giải mã sự khác biệt giữa `[Ref]` và `[Measured T4]` trong Table 3**:
  - Các mô hình nặng (`SCNN`: 133.3 ms, `RESA-R34`: 28.6 ms, `CLRNet-R18`: 25.0 ms) và kết quả full-test 34.680 ảnh của `UFLDv2-R18` (76.20% F1) được ghi rõ nhãn `[Ref]`.
  - Hàng cuối `UFLDv2-R18 [Measured T4]†` là bài kiểm tra tương đương số học FP16 và đo độ trễ thực trên chính Tesla T4 trên **315 ảnh phân tầng (35 ảnh/kịch bản)** — bài báo ghi chú cước chú `†` rất minh bạch và bỏ trống cột `Cross (FP)` vì tổng số FP của 35 ảnh không so trực tiếp được với tập full-test.
- **Ý nghĩa rút ra từ Table 3 & Fig. 4**:
  - `UFLDv2-R18` chạy thuần GPU chỉ mất **4.70 ± 0.12 ms (212.8 FPS)** — nhanh gấp **5.3×** so với `CLRNet-R18` (~25.0 ms) và **28.4×** so với `SCNN` (~133.3 ms), trong khi vẫn giữ F1 cao trên các tình huống thực tế (`Normal` 90.14%, `Arrow` 84.06%, `Crowded` 76.47%, `No Line` 58.91%).
  - **Góc nhìn phản biện**: `CLRNet-R18` có F1 cao hơn (~3.4% trên full-test), nhưng tốn 25 ms/khung — nếu dùng `CLRNet` thì cả pipeline chắc chắn vượt trần 35 ms. Chọn `UFLDv2-R18` là quyết định tối ưu theo ngân sách thời gian thực.

---

### 5.3. Phân hệ 3: Kiểm chứng Độ sâu Không Rò Rỉ & Phân tích Vận tốc TTC (Table 4, Fig. 5–6)

#### (a) Hai chế độ đo độ sâu trong Table 4 & Fig. 5
1. **Chế độ 1 — Độ phân giải gốc (`518 px` cạnh ngắn) trên KITTI Depth & LiDAR 64 tia (Fig. 5)**:
   - `Depth Anything V2 Metric ViT-S` chạy hết **15.04 ms** (`P95 = 15.19 ms`), cho sai số thô chưa hiệu chuẩn `AbsRel = 18.18%`, `RMSE = 6.98 m`.
   - Khi áp dụng cắt lõi `ROI 20%` + hiệu chuẩn OLS trên **4.294 cặp đối tượng LiDAR 64 tia** (`α = 0.997823`, `β = 0.059170`), sai số tụt xuống còn **MAE = 0.671 m (`AbsRel = 2.35%`, `δ < 1.25 = 99.95%`)** — chứng minh mô hình có tính tuyến tính vật lý rất tốt ở độ phân giải gốc.
2. **Chế độ 2 — Lưới thời gian thực nén `154 × 518` trên toàn bộ 21 chuỗi KITTI (8.008 khung, Table 4)**:
   - Nén xuống `154 × 518` giúp giảm **6× số token ViT**, cắt thời gian suy luận từ `15.04 ms` xuống chỉ còn **6.90 ms** trên ORT-CUDA, nhưng tạo ra độ giãn tỷ lệ tiêu cự khoảng **~1.45×** (nên sai số thô `Raw MAE` là `5.36–8.58 m`).
   - Để chứng minh hiệu chuẩn không bị học vẹt (overfit), bài báo chạy **2 giao thức tách chuỗi nghiêm ngặt** (đo đến bề mặt cản sau gần nhất `z_surf` của xe):
     - **5-Fold Sequence-Disjoint CV** (`8.721` cặp / `364` track độc lập): vùng gần `1.5–15 m` đạt **1.210 m MAE (`11.69% AbsRel`)**; vùng FCW `1.5–25 m` đạt **2.097 m (`13.28% AbsRel`)**.
     - **Zero-Leakage VKITTI → Strict OOD** (khớp `α = 0.6434, β = -0.0897` *duy nhất* trên 5 chuỗi overlap, chấm mù trên 16 chuỗi chưa từng thấy):
       - Vùng gần `1.5–15 m` (`1.506` cặp / `159` track): giảm từ **5.36 m xuống 1.439 m (~1.44 m, `13.94% AbsRel`, `δ < 1.25 = 80.21%`)**.
       - Vùng FCW `1.5–25 m` (`3.206` cặp / `194` track): giảm từ **7.67 m xuống 2.417 m (~2.42 m, `15.22% AbsRel`)**.
   - **Dòng cuối của Table 4 (`Unfiltered Full-Range 1–80 m, incl. Occluded`)**: Sai số tăng lên **7.249 m** trên `29.236` phát hiện (gồm cả xe bị che khuất nặng `occ ∈ {2, 3}` và xe xa 60–80 m). Đây là minh chứng trung thực giải thích **vì sao hệ thống loại bỏ mục tiêu xa > 40 m và mục tiêu bị che khuất khỏi tác vụ phanh khẩn cấp**.

#### (b) Fig. 6 — So sánh bộ lọc tốc độ tiến gần & Quỹ đạo TTC theo LiDAR
- **Fig. 6a**: Trên bài chuẩn tiếp cận vùng gần (`Z = 10.22 m`), sai phân thô (`Finite Diff.`) nhiễu tới **3.97 m/s**, trong khi `OLS Linear` giảm còn **0.58 m/s**, `1D Adaptive Kalman` đạt **0.33 m/s** (vượt xa ngưỡng chuẩn `≤ 0.50 m/s`), và `Theil-Sen` đạt **0.21 m/s**.
- **Fig. 6b**: Đường TTC ước lượng từ camera đơn mục bám sát đường TTC chuẩn LiDAR 64 tia qua cả hai ngưỡng cảnh báo **ISO 15623 Caution (2.7 s)** và **Critical (1.6 s)**.
- Trên toàn bộ `7.266` bước quỹ đạo nén `154×518` (1–80 m không lọc), `Theil-Sen` đạt `3.66 m/s` (`TTC MAE = 3.10 s`) và `1D Adaptive Kalman` đạt `3.71 m/s` (`TTC MAE = 5.12 s`), nhưng `1D Adaptive Kalman` được chọn cho chạy thật vì **không bị trễ khởi động 0.70 s** khi xe tạt đầu đột ngột.

---

### 5.4. Cổng Tối Ưu Runtime & Phân rã Độ trễ 6 Giai đoạn (Table 5–6, Fig. 7)

#### (a) Table 5 & Fig. 7a — Giá trị thực chất của Parity Gate & Speed Gate
Nhiều sinh viên thường nghĩ "cứ xuất sang ONNX/TensorRT là chắc chắn nhanh hơn PyTorch". **Table 5 và Fig. 7a chứng minh điều ngược lại là một bài học kỹ thuật rất đắt giá**:
- **`YOLOv10s`**: Từ `8.842 ms` (PyTorch FP16) → **4.805 ms** (TensorRT FP16), tăng tốc **1.84×**, `Recall@IoU50 = 94.64% ≥ 90%` → **Được thăng hạng (`Promoted`)**.
- **`Depth Anything V2 ViT-S`**: Từ `23.609 ms` (PyTorch FP16) → **7.310 ms** (ORT-CUDA Mixed-FP16), tăng tốc **3.23×**, `MAE = 0.0217 m`, `P99 = 0.1406 m`, `0 NaN` → **Được thăng hạng (`Promoted`)**.
- **`UFLDv2-ResNet18`**: Từ **7.257 ms** (PyTorch FP16) lại bị **chậm đi thành 10.377 ms** trên ORT-CUDA (`0.70×`) dù độ chính xác hoàn toàn đạt (`|Δx| = 0.5035 px ≤ 1.5 px`)! Lý do: đầu phân loại neo lai rất nhẹ nên chi phí điều phối đồ thị (graph dispatch overhead) của ORT-CUDA lớn hơn lợi ích hợp nhất kernel. **Speed Gate tự động giữ lại `PyTorch FP16`, cứu được 3.12 ms quý giá cho mỗi khung hình!**

#### (b) Table 6 & Fig. 7b — Phân rã 6 giai đoạn trên 8.008 khung hình (Tesla T4)
| Giai đoạn | Backend đang chạy | Mean (ms) | P95 (ms) | Tỷ trọng |
| :--- | :--- | :---: | :---: | :---: |
| 1. `Det` (YOLOv10s) | TensorRT FP16-Mixed | 3.459 | 3.748 | 13.2% |
| 2. `ByT` (ByteTrack) | Pure-NumPy CPU *(Chồng lấp)* | 0.903 | 1.484 | 3.5% |
| 3. `Dep` (DA-V2 ViT-S) | ORT-CUDA Mixed-FP16 | 6.897 | 7.520 | 26.4% |
| 4. `TTC` (Kalman + Looming) | Pure-NumPy CPU | 0.764 | 1.561 | 2.9% |
| 5. `Lan` (UFLDv2-R18) | PyTorch Mixed-FP16 | 8.856 | 10.283 | 33.9% |
| 6. `Fus` (Clothoid 3D VO) | 3D Clothoid VO Engine | 5.270 | 7.691 | 20.2% |
| **Tổng End-to-End AI** | **Không đồng nhất (CPU–GPU Overlap)** | **25.98 ms (38.50 FPS)** | **29.52 ms (≤ 35 ms)** | **100% (Đạt)** |
| **Đỉnh VRAM GPU** | **Ngữ cảnh CUDA hợp nhất** | **1,738.88 MB (1.70 GB)** | **< 2,048 MB** | **Đạt** |

> **Chi tiết tinh tế cần để ý**: Cộng cơ học 6 dòng Mean ở trên sẽ ra `26.15 ms`, nhưng tổng thực tế chỉ là **25.98 ms**! Vì `ByteTrack` chạy trên CPU được **chồng lấp bất đồng bộ** trong lúc GPU thực thi `Depth` và `Lane`. Cả Mean (`25.98 ms`) lẫn P95 (`29.52 ms`) đều nằm an toàn dưới trần **35.0 ms**.

---

## Phần 5 (Phần B): Kiểm Chứng OXTS, Ablation, 11 Cổng An Toàn & Đối Chứng Hệ Thống (Table 7–10, Fig. 8–9)

---

### 5.5. Kiểm chứng Đo chuyển động OXTS & Cảnh báo va chạm 3D GT (Table 7)
**Table 7** chia làm 2 nửa rõ rệt trên toàn bộ **8.008 khung hình (21 chuỗi KITTI)**:

#### (a) Nửa trên — Đo chuyển động bằng thị giác (OXTS Visual Odometry) không cần CAN-bus / IMU
- **Toàn bộ 21 chuỗi**:
  - Sai số tốc độ góc quay thân xe `MAE_ω = 0.0186 rad/s` (tương quan Pearson **r_ω = 0.960** — cực kỳ sát cảm biến con quay hồi chuyển thật của xe).
  - Sai số vận tốc tiến `MAE_v = 1.650 m/s` (**r_v = 0.862**).
  - Khóa đứng yên (`Stationary Lock`): đạt **97.41%** trên 1.234 khung xe dừng (`MAE_v = 0.046 m/s`, `MAE_ω = 0.0005 rad/s` — hầu như không trôi).
- **Khả năng tổng quát hóa OOD cực vững**: Độ lệch sai số vận tốc giữa 5 chuỗi VKITTI-Overlap (`1.628 m/s`) và 16 chuỗi Strict OOD (`1.657 m/s`) chỉ chênh **+0.029 m/s** — chứng minh thuật toán KLT VO không hề học vẹt theo tập Virtual KITTI.

#### (b) Nửa dưới — Đánh giá an toàn FCW theo nhãn 3D thật (`label_02`)
- **Cảnh báo `Caution` (TTC ≤ 2.7 s)**:
  - Ở điểm hoạt động cân bằng hiệu chuẩn không rò rỉ (`VKITTI-Cal. Balanced`): **Precision = 76.27%**, **Recall = 58.15%**, **F1 = 65.99%**, **Specificity = 98.35%**.
  - Ở ngưỡng trực tiếp ưu tiên chống báo nhầm (`High-Precision Live`): **Precision = 86.94%**, **Specificity = 99.52%**.
- **Cảnh báo `Critical` (TTC ≤ 1.6 s)**:
  - Vì KITTI quay cảnh lái xe thực tế ngoài đường phố với **0 vụ tai nạn thật** (chỉ có 19 khung suýt va chạm trong 8.008 khung), chỉ số quan trọng nhất là độ đặc hiệu chống phanh ma (Specificity): đạt **99.94%** (chỉ **5 lần báo nhầm** trên 7.989 khung an toàn ở ngưỡng live, và **6 lần** ở điểm cân bằng).
- **Bài kiểm tra Lọc làn kế cận (`Adjacent-Lane Gating`)**:
  - Trên **7.590 xe mục tiêu** nằm gần ở làn bên cạnh hoặc đỗ ven đường (`1.40 ≤ |X_cam| ≤ 4.00 m`, `Z_surf ≤ 25 m`), nếu chỉ lọc theo khoảng cách thuần túy sẽ phát nổ tới **2.905 báo động giả**. Khi bật bộ lọc hành lang **Clothoid 3D**, con số này rơi thẳng từ **2.905 xuống chỉ còn 37** — **triệt tiêu 98.73% báo động giả**.

---

### 5.6. Thực nghiệm Bóc tách 9 Biến thể trên cùng GPU (Table 8)
**Table 8** trả lời câu hỏi vàng của mọi bài báo khoa học: *"Mỗi module bạn thêm vào có thực sự cần thiết không, hay chỉ làm chậm hệ thống?"* Cả 9 biến thể đều chạy trên cùng GPU Tesla T4, cùng 834 khung hình (`Seq 0000–0002`, nạp sẵn vào RAM):

| So sánh cặp biến thể | Điều gì xảy ra khi bật / tắt module? | Bài học kỹ thuật rút ra |
| :--- | :--- | :--- |
| `Baseline-1 (COCO)` → `Baseline-2 (BDD100K)` | `2-Cls MOTA` nhảy **+6.51%** (`44.26% → 50.77%`), nhưng vẫn bị **21 báo động giả làn bên** và rung hành lang dữ dội (`16.55 px`, P95 `83.7 px`) | Huấn luyện detector tốt hơn **không tự giải quyết được** lỗi lọc làn 2D |
| `Baseline-2 (Parallel)` → `Proposed Full` | Báo động giả làn bên về **0 (`21 → 0`)**, độ rung giảm **93.8% (`16.55 → 1.03 px`)**, chi phí hợp nhất chỉ **+4.7 ms** | Chứng minh giá trị vượt trội của tầng Clothoid 3D |
| Tắt `Corridor Smoother` | Độ rung tăng gấp **3 lần** (`1.03 → 3.03 px`, P95 nhảy `4.0 → 11.0 px`) | Máy trạng thái làm mượt 4 pha quyết định sự êm ái liên khung |
| Tắt `Virtual Lane 2 (VL2)` | Tăng thêm **+120 khung bị mù `LDW Standby`** (`440 → 560 f`) trên đường phố không kẻ vạch phải | Tổng hợp lề ảo từ độ sâu 3D giữ LDW sống trên đường đô thị |
| Cố tình làm lệch góc camera `+8.0 px` (tắt vs bật `Auto-FOE`) | Tắt: sai số chân trời kẹt cứng ở **8.00 px**. Bật `Auto-FOE`: tự kéo về **2.44 px (-69.5% sai số)** với **+0.00 ms** độ trễ | Tự phục hồi sai số góc chúc/ngẩng camera hoàn toàn miễn phí về thời gian |

> **Lưu ý cước chú `*` của Table 8**: Trong phiên chạy 9 biến thể này, `ORT-CUDA` lane vừa khít qua Speed Gate nên Mean AI của `Proposed Full` là `27.34 ms (36.6 FPS)`; còn trên toàn bộ 21 chuỗi (8.008 khung) dùng `pytorch_fp16` lane (Table 6), độ trễ trung bình là **25.98 ms (38.50 FPS)**. Tác giả ghi rõ cước chú để minh bạch tuyệt đối, không che giấu sự khác biệt 1.36 ms giữa 2 phiên đo.

---

### 5.7. Kiểm chứng Liên khung 11 Cổng Động học & An toàn (Table 9 & Fig. 8)
Khác với các bài báo chỉ báo cáo điểm trung bình rời rạc, **Table 9** kiểm định tính nhất quán vật lý theo chuỗi thời gian qua **11 cổng vi sai (11/11 All Passed)** trên 834 khung hình liên tiếp:
- **Ổn định tĩnh (`Static Stability`)**: Độ trôi hành lang khi xe đứng yên (`Seq 0002`) = **0.000 px** (chuẩn `= 0.000 px`).
- **An toàn HUD & VRU**: **0** lệch đồng bộ giữa trạng thái an toàn và hình vẽ HUD; **0** lần vẽ đè che khuất người đi bộ (`VRU Draw-Over = 0`).
- **Toàn vẹn ranh giới**: Độ trôi gốc nắp capo tối đa `0.44 px` (≤ 2.0 px); **0** lần cắt xuyên hộp xe; **0** lần hai vạch làn cắt chéo nhau.
- **Tầm xa & Trả lái thoát cua (`Fig. 8`)**: **0** báo động giả với xe xa > 40 m; sai số ngang khi thoát cua tại `Seq 0001 frame 0242` chỉ **4.4 px** (≤ 15.0 px) và độ trễ thoát cua = **0 khung hình** — nhìn trực quan trên **Fig. 8a** (đỉnh cua `frame 0232` đang bo cong phải) và **Fig. 8b** (chỉ 10 khung sau tại `frame 0242`, hành lang đã duỗi thẳng mượt mà không hề bị "vẫy đuôi").
- **Liên tục thời gian & Độ chính xác BEV**: Bước nhảy tối đa giữa 2 khung liên tiếp ở tầm 18 m là `1.179 m` (≤ 1.5 m), **0** lần đảo dấu cong đột ngột; sai số quỹ đạo BEV ADE đạt `0.513 m` (`Seq 0001` cua) và `0.698 m` (`Seq 0000`, đều ≤ 0.80 m); uốn cong giả trên đường thẳng chỉ `3.18%` (≤ 5.0%); độ phủ không gian trống `97.1%` (≥ 95%) trong `5.571 ms` (≤ 10 ms).

---

### 5.8. Đối chứng Toàn diện Cấp Hệ Thống — Giải mã Trọn Vẹn Table 10 & Fig. 9

Đây là bảng kết quả quan trọng nhất của toàn bài báo, thực hiện trên toàn bộ **21 chuỗi KITTI Tracking (8.008 khung hình; 48.048 bản ghi thời gian từng khung sau 25 khung khởi động GPU)** trên cùng GPU NVIDIA Tesla T4.

#### (a) Giải thích 4 nhóm cấu trúc trong Table 10
1. **Nhóm 1 — Scenario A (`2D Native [T4]`)**: Gồm `YOLOPv2`, `HybridNets`, `YOLOPX` chạy nguyên bản FP16 ở độ phân giải chuẩn `384×640`.
   - `YOLOPv2` (`15.78 ms`, `63.36 FPS`, `0.33 GB`) và `YOLOPX` (`19.88 ms`, `50.31 FPS`, `0.29 GB`) rất nhanh ở mức 2D, còn `HybridNets` (`76.04 ms`, `13.15 FPS`, `0.26 GB`) rơi dưới sàn 30 FPS do lớp BiFPN tách chiều sâu.
   - **Điểm yếu bản chất**: Cả 3 đều **không có Tracking (`— (No Track)`)**, **không có phát hiện người đi bộ (`0.00%`)**, và **không có độ sâu (`— (No Depth)`)** nên chỉ dừng ở mức phân đoạn 2D (`LDW / Seg Only`).
2. **Nhóm 2 — Kiến trúc mô-đun ghép Foundation Model độ sâu hạng nặng (`[Ref]`)**:
   - `Modular w/ UniDepth [12] [Ref]`: `≈ 69.00 ms`, `14.50 FPS`, `4.70 GB VRAM` → bị gắn `— (< 30 FPS)` và `> 2.0 GB VRAM`.
   - `Modular w/ Metric3D v2 [11] [Ref]`: `≈ 76.00 ms`, `13.10 FPS`, `5.20 GB VRAM` → bị gắn `— (< 30 FPS)` và `> 2.0 GB VRAM`.
3. **Nhóm 3 — Scenario B (`Fair Augmented 3D ADAS [T4]`)**:
   - Lấy đúng 3 mạng panoptic ở Nhóm 1, **gắn thêm đúng bộ module của hệ thống đề xuất** (`ByteTrack low=0.30`, `Depth Anything V2 ViT-S` ORT-CUDA `154×518`, hiệu chuẩn không rò rỉ `α = 0.6434, β = -0.0897`, và `1D Kalman + Optical Looming TTC`), giữ nguyên cơ chế lọc làn gốc của chúng là **mặt nạ vùng lái 2D (`2D drivable-area mask`)**.
   - *Vì sao dùng mặt nạ vùng lái (`da_mask`) thay vì mặt nạ vạch làn (`ll_mask`) cho baseline?* Vì mặt nạ vạch làn nhị phân của các mạng panoptic không phân lớp (`class-agnostic`) và bị đứt đoạn ở vạch đứt, bóng cây, ngã tư — không phân biệt được vạch làn mình (`L1/L2`) với làn ngoài, nên không tự tạo thành hành lang khép kín nếu thiếu bộ giải gom cụm và khớp cong 3D rời. Do đó mặt nạ vùng lái liền mạch là tín hiệu hành lang tự nhiên của chúng.
   - **Kết quả phơi bày sự thật**:
     - `YOLOPv2 + ByteTrack + DA-V2` (`25.09 ms`, `39.85 FPS`, `0.47 GB`) và `YOLOPX + ByteTrack + DA-V2` (`29.69 ms`, `33.68 FPS`, `0.42 GB`) vẫn chạy nhanh hơn 30 FPS.
     - Nhưng vì mặt nạ vùng lái 2D bị tràn sang nhựa đường làn kế cận khi vào cua, chúng gây ra **660–707 báo động `Caution` giả** và **76–134 lần phanh khẩn cấp giả (`Crit. FP`)**, kéo `3D FCW F1` xuống chỉ còn **17.51%–20.28%**. Đồng thời cả 3 vẫn **mù hoàn toàn người đi bộ (`0.00%`)**, và `Car / 2-Cls MOTA` bị kéo thấp xuống **35.59%–49.86% / 25.88%–36.27%** (dù `YOLOPv2` và `YOLOPX` có Car recall thô cao hơn `80.42%–81.80%` vs `74.14%`, chúng lại tạo ra nhiều báo động giả xe hơi gấp **2.0×–3.1×**, `9.046–13.795` vs `4.480`).
4. **Nhóm 4 — Hệ thống đề xuất (`MonoClothoid-ADAS (Proposed) [T4]`)**:
   - Đạt **25.98 ms Mean / 29.52 ms P95 (38.50 FPS)** trong **1.70 GB VRAM (< 2.0 GB)**.
   - Vượt trội tuyệt đối về an toàn & bám vết:
     - `Car / 2-Cls MOTA`: **58.57% / 53.75%** (tăng **+8.71% đến +22.98%** ở Car MOTA và **+17.48% đến +27.87%** ở 2-class MOTA).
     - `Ped. Rec.`: khôi phục **55.08%** (so với **0.00%** của cả 3 baseline).
     - `3D FCW F1`: đạt **65.99%** (gấp **3.25×–3.77×**), chỉ có **6 Crit. FP** ở điểm cân bằng (`5 FP` ở ngưỡng live — giảm **12.7×–22.3×** phanh khẩn cấp giả, Specificity **99.92%**).
     - `Adj.-Lane Supp.`: **98.73%** (chỉ còn 37 FP).
     - Nhanh hơn `YOLOPX + DA-V2` **3.71 ms** mỗi khung hình.
   - **Đánh đổi Pareto được phân tích sòng phẳng**: Chậm hơn `YOLOPv2 + DA-V2` đúng **0.89 ms (3.4%)** vì chạy thêm tầng Clothoid VO 3D (`5.27 ms`), và dùng **1.70 GB VRAM** (cao hơn `0.40–0.47 GB` của mạng 1 encoder) do duy trì 3 ngữ cảnh runtime độc lập (`TensorRT`, `ORT-CUDA`, `PyTorch FP16`) nhưng vẫn nằm an toàn dưới trần `2.0 GB`.

#### (b) Vì sao BẮT BUỘC phải có 2 hàng `Modular w/ UniDepth` và `Modular w/ Metric3D v2` trong Table 10?
Đây là câu hỏi cực kỳ tinh tế — 2 hàng này đóng **4 vai trò chiến lược không thể thiếu**:
1. **Khép kín "thế gọng kìm 2 chiều" (Two-Sided Design Gap)**:
   - Toàn bài báo đặt vấn đề rằng ADAS đơn mục bị kẹt giữa 2 thái cực: *(i)* Panoptic 2D nhanh nhưng thiếu độ sâu/VRU và lọc làn 2D yếu (Nhóm 1 & 3), và *(ii)* Foundation Model độ sâu chuẩn mét mạnh nhưng quá nặng (Nhóm 2). Thiếu 2 hàng này, Table 10 chỉ chứng minh được vế *(i)* mà bỏ hổng bằng chứng định lượng cho vế *(ii)*.
2. **Chặn trước câu hỏi phản biện kinh điển của Reviewer JRTIP**:
   - Nếu không có 2 hàng này, phản biện sẽ hỏi ngay: *"Sao tác giả không dùng thẳng `UniDepth` (CVPR 2024) hay `Metric3D v2` (TPAMI 2024) cho chuẩn mét luôn mà phải nén `Depth Anything V2 ViT-S` xuống `154×518` rồi hiệu chuẩn Huber?"*
   - Hai hàng này trả lời thẳng bằng con số: riêng việc dùng chúng đã đẩy độ trễ lên **~69–76 ms (13.1–14.5 FPS < 30 FPS)** và bộ nhớ lên **4.70–5.20 GB VRAM (> 2.0 GB)** — phá vỡ đồng thời cả hai ràng buộc cứng của hệ thống biên.
3. **Ý nghĩa của nhãn `[Ref]` và các dấu gạch ngang `— (< 30 FPS)` / `> 2.0 GB VRAM`**:
   - Nhãn `[Ref]` thể hiện **liêm chính khoa học tuyệt đối**, phân tách rạch ròi số liệu tham chiếu từ bài báo gốc với số liệu tự đo trên Tesla T4 (`[T4]`).
   - Các cột sau để gạch ngang vì hai kiến trúc này **bị loại ngay từ vòng ràng buộc khả thi thời gian thực & bộ nhớ biên**, nên không phải ứng viên khả thi cho hệ thống ADAS 30 FPS / < 2 GB VRAM.
4. **Đồng bộ 1-đối-1 với Hình 9 (`Fig. 9a`)**:
   - Hai hàng này chính là **2 cột màu đỏ bên trái nhất** trên `Fig. 9a` (nằm dưới đường đứt nét `30 FPS Real-Time Floor`, kèm nhãn `4.70G` và `5.20G`), còn `Fig. 9b` so sánh trực quan 3 chỉ số `2-Class MOTA`, `Pedestrian Recall` và `3D GT FCW F1` giữa 3 hệ thống Scenario B và `MonoClothoid-ADAS`.

---

## Phần 6: Failure Analysis, Scope Boundaries & Discussion (Fig. 10)

Một bài báo tạp chí quốc tế uy tín **không bao giờ chỉ khoe ưu điểm** — Phần 6 cho thấy sự trung thực và độ chín kỹ thuật của tác giả khi chỉ thẳng 4 điểm yếu vật lý của camera đơn và 3 giới hạn thực tế của nghiên cứu.

### 6.1. Bốn chế độ lỗi cố hữu của thị giác đơn mục (Fig. 10)
Quan sát trực quan theo chuỗi khung hình trên BDD100K và toàn bộ 21 chuỗi KITTI (minh họa ở **Fig. 10a–c**) chỉ ra 4 chế độ lỗi:

1. **Che khuất gần & Hành lang xe đỗ hẹp (`Fig. 10a` — `Seq 0000 Frame 0056`)**:
   - Khi xe tải lớn che khuất vạch lề đường hoặc người đi bộ/xe đạp đột ngột nhô ra từ sau hàng xe đỗ, một camera đơn không thể "nhìn xuyên vật cản" cho đến khi đối tượng lộ diện.
   - *Cơ chế giảm thiểu*: Bộ đệm Kalman 30 khung hình (3.0 s) giữ quỹ đạo tạm thời và lề ảo `VL2` giữ ranh giới phải.
2. **Bóng cây độ tương phản cao & Lóa đèn ngược chiều (`Fig. 10b` — `Seq 0001 Frame 0120`)**:
   - Ánh nắng loang lổ qua tán cây hoặc đèn pha xe đi ngược chiều làm độ tự tin của các điểm neo làn `UFLDv2` tụt xuống trong chốc lát.
   - *Cơ chế giảm thiểu*: Bộ lọc `B-Spline + EMA` hấp thụ mượt các lần đứt quãng ngắn (`≤ 0.5 s`).
3. **Mục tiêu nhỏ ở khoảng cách xa (`> 55–60 m`, `Fig. 10c` — `Seq 0002 Frame 0095`)**:
   - Ở xa hơn 55–60 m, kích thước xe trên ảnh nhỏ hơn `32 × 32 px` (cả trên lưới `640×640` lẫn độ sâu `154×518`), khiến phương sai khoảng cách tăng mạnh.
   - *Cơ chế giảm thiểu*: Loại bỏ toàn bộ mục tiêu **> 40 m** khỏi tác vụ phanh khẩn cấp FCW và cắt `ROI 20%` để không dính điểm ảnh bầu trời.
4. **Ngã tư rộng không vạch kẻ (`1.157` khung hình trên 21 chuỗi, `Fig. 10c`)**:
   - Thay vì tự "bịa" ra vạch làn chạy lung tung giữa ngã tư trống, hệ thống chủ động đưa `LDW` về chế độ **`Standby` (`INTERSECTION`)**.

### 6.2. Ba giới hạn phương pháp & phần cứng (viết trung thực, không tự mở kẽ hở)
1. **Điều kiện thời tiết khắc nghiệt & giao thông xe máy hỗn hợp**: Dù đã đối chứng sòng phẳng 4 hệ thống trên toàn bộ 21 chuỗi KITTI, việc đánh giá dưới mưa lớn, sương mù dày, đường ướt lóa đèn ban đêm và giao thông xe máy dày đặc kiểu Đông Nam Á cần nghiên cứu mở rộng tiếp theo.
2. **Thử nghiệm vật lý trên phần cứng nhúng ARM**: Dù dấu chân bộ nhớ `1.70 GB` nằm trong giới hạn của các nền tảng nhúng như **NVIDIA Jetson Orin Nano**, việc đo tốc độ duy trì lâu dài, công suất tiêu thụ (W) và hiện tượng giảm xung do nhiệt (thermal throttling) trên phần cứng gắn xe thật được xếp vào hướng thử nghiệm thực địa kế tiếp.
3. **Chứng nhận chuẩn ISO & Đánh giá người lái (SUS)**: Các ngưỡng cảnh báo tuân thủ thông số động học ISO 15623 / ISO 17361 và vượt qua 11/11 cổng kiểm chứng trên dữ liệu phát lại, nhưng chứng nhận chính thức trên đường thử khép kín và khảo sát trải nghiệm tài xế (System Usability Scale) nằm ngoài phạm vi kiểm định offline.

---

## Phần 7: Conclusion, Future Work & Declarations

### 7.1. Kết luận & 4 hướng phát triển tương lai (Section 7)
- **Tóm tắt thành quả chính**: `MonoClothoid-ADAS` chứng minh rằng kiến trúc tách rời 4 giai đoạn kết hợp hợp nhất hình học Clothoid 3D đạt đầy đủ tiêu chuẩn thời gian thực (**25.98 ms / 38.50 FPS, P95 = 29.52 ms, 1.70 GB VRAM**) trên 8.008 khung hình KITTI, vượt trội **3.25×–3.77×** về 3D FCW F1 (**65.99%**), giảm **12.7×–22.3×** phanh khẩn cấp giả, đạt **58.57%** Car MOTA, **0.0186 rad/s** OXTS yaw-rate MAE (**r = 0.960**), **1.44 m** độ sâu OOD vùng gần và triệt tiêu **98.73%** báo động giả làn kế cận.
- **4 hướng phát triển tiếp theo**:
  1. Thử nghiệm nhiệt & công suất thực tế trên **NVIDIA Jetson Orin Nano** với đầu vào camera **MIPI CSI-2**.
  2. Hợp nhất ngữ cảnh thực thi TensorRT đa mô hình để cắt giảm thêm dấu chân VRAM từ 1.70 GB xuống sâu hơn.
  3. Mở rộng thích ứng miền (domain adaptation) cho thời tiết xấu và giao thông xe máy dày đặc.
  4. Thực hiện thử nghiệm có cấu trúc với người lái thật để đánh giá mức độ tin cậy và chấp nhận cảnh báo.

### 7.2. Tuyên bố khoa học (`Declarations`) chuẩn Springer Nature
- **Tác giả độc lập duy nhất**: Minh-Triet Nguyen (kiêm tác giả liên hệ, `minhtriet.gect@gmail.com`) chịu trách nhiệm toàn bộ từ ý tưởng, phương pháp, lập trình, xử lý dữ liệu, phân tích thực nghiệm đến viết bản thảo.
- **Kinh phí & Xung đột lợi ích**: Không nhận tài trợ bên ngoài và không có xung đột lợi ích tài chính hay phi tài chính.
- **Khả năng tái lập dữ liệu & mã nguồn**: Cả 4 bộ dữ liệu đều công khai; cấu hình huấn luyện, script kiểm định Parity Gate và log benchmark lưu trong kho dự án và sẵn sàng cung cấp theo yêu cầu hợp lý.
- **Minh bạch sử dụng AI (`AI-Assisted Writing Disclosure`)**: Công cụ AI tạo sinh chỉ được dùng để chỉnh ngữ pháp và độ trôi chảy tiếng Anh; tác giả tự rà soát, biên tập và chịu toàn bộ trách nhiệm khoa học.

---

## Phụ Lục A: Bảng Tra Cứu Nhanh Thuật Ngữ ADAS & Thị Giác 3D

| Thuật ngữ | Giải thích ngắn gọn, dễ hiểu cho sinh viên |
| :--- | :--- |
| **ADAS** | *Advanced Driver Assistance Systems* — Hệ thống hỗ trợ lái xe nâng cao (cảnh báo va chạm, lệch làn, phanh khẩn cấp...). |
| **FCW (ISO 15623)** | *Forward Collision Warning* — Cảnh báo va chạm phía trước theo ngưỡng thời gian va chạm TTC (`Caution ≤ 2.7 s`, `Critical ≤ 1.6 s`). |
| **LDW (ISO 17361)** | *Lane Departure Warning* — Cảnh báo chệch làn đường khi xe tiến sát hoặc cắt vạch làn ngoài ý muốn. |
| **TTC** | *Time-to-Collision* — Thời gian còn lại cho đến khi va chạm nếu hai xe giữ nguyên tốc độ tương đối (`TTC = Z / v_closing`). |
| **VRU** | *Vulnerable Road Users* — Nhóm người tham gia giao thông dễ tổn thương (người đi bộ, người đi xe đạp, xe máy). |
| **NMS-free** | Mô hình phát hiện vật thể không cần bước hậu xử lý *Non-Maximum Suppression*, cho độ trễ ổn định dù đường đông. |
| **MOTA / IDF1 / HOTA** | Bộ 3 chỉ số chuẩn đánh giá bám vết đa đối tượng (MOT): độ chính xác tổng hợp (`MOTA`), độ bền giữ đúng ID (`IDF1`), và điểm cân bằng phát hiện + liên kết (`HOTA`). |
| **ID_Sw (ID Switches)** | Số lần thuật toán gán nhầm sang một mã ID mới cho cùng một chiếc xe đang đi liên tục (càng thấp càng tốt). |
| **BEV** | *Bird's-Eye View* — Hệ tọa độ mặt phẳng nhìn thẳng từ trên cao xuống mặt đường (trục `Z` hướng tới trước, trục `X` sang trái/phải). |
| **Clothoid** | Đường cong chuyển tiếp chuẩn cầu đường có độ cong thay đổi tuyến tính theo chiều dài cung `s`: `x(s) = (1/2)k_0 s² + (1/6)γ s³`. |
| **KLT Visual Odometry (VO)** | Ước lượng vận tốc và tốc độ góc quay của chính xe mình bằng cách theo dõi độ dịch chuyển điểm ảnh nền tĩnh qua các khung hình liên tiếp. |
| **OXTS** | Bộ cảm biến định vị GPS + quán tính IMU chuẩn gắn trên xe thu thập dữ liệu KITTI, dùng làm "đáp án thật" để chấm điểm VO. |
| **Auto-FOE** | *Focus of Expansion* — Điểm tâm trên đường chân trời nơi mọi tia chuyển động nền tĩnh tỏa ra khi xe đi thẳng; dùng để tự bù lệch góc camera. |
| **Strict OOD** | *Out-of-Domain* nghiêm ngặt — Tập kiểm thử gồm các chuỗi đường hoàn toàn chưa từng xuất hiện trong quá trình huấn luyện hay hiệu chuẩn. |
| **AbsRel / δ < 1.25** | Hai chỉ số chuẩn đánh giá độ sâu: sai số tương đối tuyệt đối trung bình (`|Z_pred - Z_gt| / Z_gt`) và tỷ lệ điểm có sai lệch tỷ số dưới 25%. |
| **Parity Gate & Speed Gate** | Hai cổng kiểm định tự động khi tối ưu sang ONNX/TensorRT: chỉ bật backend mới khi vừa giữ đúng độ chính xác (Parity) vừa thực sự chạy nhanh hơn (Speed). |
| **P95 Latency** | Độ trễ phân vị thứ 95 — nghĩa là 95% số khung hình chạy nhanh hơn hoặc bằng mốc này (quan trọng hơn trung bình vì đo được độ trễ giật cục). |

---

## Phụ Lục B: 10 Câu Hỏi Phản Biện & Bảo Vệ Kinh Điển

1. **Hỏi: Tại sao không dùng mạng đa nhiệm dùng chung 1 backbone (như YOLOPv2 hay YOLOPX) cho nhẹ VRAM và gọn kiến trúc?**
   - *Đáp*: Mạng 2D panoptic dùng chung backbone thiếu hoàn toàn độ sâu chuẩn mét và người đi bộ (`Ped. Rec. = 0%`). Thậm chí khi đã gắn thêm đúng `ByteTrack + Depth Anything V2 + Kalman TTC` như hệ thống của tôi (Scenario B, Table 10), mặt nạ vùng lái 2D phẳng của chúng vẫn bị tràn sang làn kế cận ở khúc cua, gây ra **76–134 lần phanh khẩn cấp giả** và `3D FCW F1` chỉ đạt **17.51%–20.28%** (so với **65.99%** và **6 FP** của `MonoClothoid-ADAS`).

2. **Hỏi: Tại sao trong Table 10 lại có 2 hàng `UniDepth` và `Metric3D v2` để gạch ngang `[Ref]`?**
   - *Đáp*: Để khép kín thế gọng kìm 2 chiều và trả lời câu hỏi *"vì sao không dùng thẳng Foundation Model độ sâu chuẩn mét SOTA?"*. Hai mô hình đó tiêu tốn **~69–76 ms (13–14.5 FPS < 30 FPS)** và **4.70–5.20 GB VRAM (> 2.0 GB)** nên bị loại ngay ở ngưỡng ràng buộc hệ thống thời gian thực và bộ nhớ biên. Nhãn `[Ref]` tách bạch hoàn toàn số liệu bài báo gốc khỏi số liệu tự đo `[T4]`.

3. **Hỏi: Tại sao không xuất cả `UFLDv2-R18` sang TensorRT/ORT-CUDA mà lại giữ `PyTorch FP16`?**
   - *Đáp*: Vì **Speed Gate** đo thực tế trên Tesla T4 (Table 5) cho thấy `ORT-CUDA` làm `UFLDv2-R18` chậm hơn (`10.377 ms` vs `7.257 ms`) do chi phí điều phối đồ thị vượt quá lợi ích tính toán trên đầu phân loại nhỏ. Giữ `PyTorch FP16` giúp tiết kiệm ngay **3.12 ms/khung hình**.

4. **Hỏi: `Depth Anything V2 Metric` vốn được fine-tune trên Virtual KITTI — vậy đánh giá trên KITTI có bị rò rỉ dữ liệu (data leakage) không?**
   - *Đáp*: Không. Bài báo tách riêng **5 chuỗi trùng Virtual KITTI** (`0001, 0002, 0006, 0018, 0020`) ra khỏi **16 chuỗi Strict OOD** hoàn toàn mới (`5.882` khung). Tham số hiệu chuẩn `(α, β)` chỉ được khớp trên 5 chuỗi overlap rồi chấm mù trên 16 chuỗi Strict OOD, đạt **1.44 m MAE** vùng gần (`1.5–15 m`).

5. **Hỏi: Vì sao công thức Optical Looming là `TTC = 2A / A'` chứ không phải `A / A'`?**
   - *Đáp*: Vì theo hình học chiếu lỗ kim, kích thước tuyến tính (chiều rộng `w`, chiều cao `h`) tỷ lệ nghịch với `Z`, nên **diện tích** `A = w × h` tỷ lệ nghịch với **`Z²`**. Đạo hàm theo thời gian cho ra `A'/A = -2 * Z'/Z`, suy ra `TTC = -Z / Z' = 2A / A'`. Thiếu hệ số `2` sẽ dự báo sớm gấp đôi gây báo động giả hàng loạt.

6. **Hỏi: `Theil-Sen` có sai số vận tốc nhỏ hơn `1D Adaptive Kalman` (`0.21` vs `0.33 m/s`), sao không chọn `Theil-Sen` chạy thật?**
   - *Đáp*: `Theil-Sen` cần cửa sổ trượt 7 khung hình nên chịu độ trễ khởi động **0.70 s** ở 10 Hz khi xe tạt đầu đột ngột và không có cơ chế giữ quán tính khi bị che khuất. `1D Adaptive Kalman` cập nhật đệ quy `O(1)` ngay từ khung thứ 2, kẹp gia tốc vật lý `6.0 m/s²` và giữ quán tính khi mất dấu tạm thời.

7. **Hỏi: Không có CAN-bus hay cảm biến góc lái thì làm sao hệ thống biết xe đang vào cua để vẽ đường cong Clothoid?**
   - *Đáp*: Hệ thống bám vết các điểm ảnh KLT thưa **chỉ trên nền tĩnh** (đã che sạch xe cộ/người đi bộ bằng mặt nạ Giai đoạn 1), kết hợp bản đồ độ sâu Giai đoạn 3 và giải Huber IRLS để suy ra trực tiếp vận tốc `v_ego` và tốc độ góc quay `ω`, từ đó tính độ cong `k_0 = ω / max(v_ego, v_min)`. Kết quả kiểm chứng với cảm biến GPS/IMU OXTS thật đạt tương quan **r = 0.960** (`MAE_ω = 0.0186 rad/s`).

8. **Hỏi: Tại sao VRAM của `MonoClothoid-ADAS` (`1.70 GB`) cao hơn `YOLOPv2 + DA-V2` (`0.47 GB`)?**
   - *Đáp*: Do thiết kế không đồng nhất duy trì đồng thời 3 ngữ cảnh runtime độc lập (`TensorRT` cho YOLOv10s, `ORT-CUDA` cho DA-V2, và `PyTorch FP16` cho UFLDv2). Tuy nhiên `1.70 GB` vẫn nằm an toàn dưới trần bộ nhớ biên `2.0 GB`, đổi lại tăng **3.77× độ chính xác FCW F1** và khôi phục **55.08% nhận diện người đi bộ**.

9. **Hỏi: Tại sao trong bài báo có chỗ ghi `5 Crit. FP` (Mục 5.5) còn Table 10 ghi `6 Crit. FP`?**
   - *Đáp*: Bài báo báo cáo trung thực cả 2 điểm hoạt động: `6 Crit. FP` là ở điểm hoạt động cân bằng chuẩn hóa chung (`VKITTI-Cal. Balanced`) dùng để so sánh công bằng 1-đối-1 với 3 baseline Scenario B trong Table 10 (các baseline bị `76–134 Crit. FP`); còn `5 Crit. FP` (`99.94%` Specificity) là ở ngưỡng `High-Precision Live` trong Mục 5.5.

10. **Hỏi: Hệ thống đã chạy thử trên NVIDIA Jetson Orin Nano thật ngoài đường chưa?**
    - *Đáp*: Chưa — và bài báo nêu rõ ràng, trung thực ở cả Abstract, Mục 6.2 và Mục 7 rằng toàn bộ số liệu hiện tại được đo trên GPU suy luận NVIDIA Tesla T4 (70 W TDP), còn đo công suất/nhiệt độ vật lý trên board nhúng ARM và chứng nhận ISO trên đường thử khép kín là hướng nghiên cứu kế tiếp.
