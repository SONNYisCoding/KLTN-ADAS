# Tài liệu Tổng hợp: Mạng Tích Chập (CNN) & Kiến trúc YOLOv8s

> **Hướng dẫn hiển thị hình ảnh:** Hãy đặt file `.md` này cùng cấp với thư mục `Media/` và lưu 3 hình ảnh minh họa theo đúng tên file sau:
> - `Media/cnn_architecture.png` — Sơ đồ tổng quan mạng CNN
> - `Media/2d_convolution_kernel.png` — Minh họa phép tích chập 2D (Kernel 3×3)
> - `Media/max_pooling_2x2.png` — Minh họa phép giảm chiều Max Pooling 2×2

---

## Mục lục
1. [Giải thích thông số YOLOv8s: GFLOPs, 960 px và 7.03 ms](#1-giải-thích-thông-số-yolov8s-gflops-960-px-và-703-ms)
2. [Vì sao cùng GFLOPs nhưng thời gian suy luận (ms) lại chênh lệch lớn?](#2-vì-sao-cùng-gflops-nhưng-thời-gian-suy-luận-ms-lại-chênh-lệch-lớn)
3. [Đề xuất 5 hình vẽ giảng giải nguyên lý mạng CNN](#3-đề-xuất-5-hình-vẽ-giảng-giải-nguyên-lý-mạng-cnn)
4. [Kịch bản thuyết trình chi tiết (Talking Points) cho 5 hình vẽ CNN](#4-kịch-bản-thuyết-trình-chi-tiết-talking-points-cho-5-hình-vẽ-cnn)
5. [Số lượng Kernel, chu trình Conv/Pooling và sự kết hợp đặc trưng trong YOLOv8s](#5-số-lượng-kernel-chu-trình-convpooling-và-sự-kết-hợp-đặc-trưng-trong-yolov8s)
6. [Quy tắc ánh xạ giữa số lượng đèn pin (Kernel) và số bản đồ đặc trưng](#6-quy-tắc-ánh-xạ-giữa-số-lượng-đèn-pin-kernel-và-số-bản-đồ-đặc-trưng)
7. [Cách tính chính xác số lượng tham số (trọng số) của lớp Conv2D trong YOLOv8s](#7-cách-tính-chính-xác-số-lượng-tham-số-trọng-số-của-lớp-conv2d-trong-yolov8s)
8. [Kernel 3×3×3 trên ảnh 960×960 px quét bao nhiêu khối? (Stride & Padding)](#8-kernel-333-trên-ảnh-960960-px-quét-bao-nhiêu-khối-stride--padding)

---

## 1. Giải thích thông số YOLOv8s: GFLOPs, 960 px và 7.03 ms

**Câu hỏi:**  
*Trong computer vision "YOLOv8s (D1, 11.14M tham số, 64.49 GFLOPs ở 960 px, 7.03 ms trên PC GPU)" thì GFLOPs có nghĩa là gì? Viết tắt của chữ nào? 960 px là độ phân giải hay kích thước ảnh? "64.49 GFLOPs ở 960 px, 7.03 ms" có nghĩa là gì?*

**Trả lời:**

### 1.1. GFLOPs viết tắt của chữ nào và có nghĩa là gì?
* **Viết tắt của:** **Giga Floating-Point Operations** (tỷ phép toán dấu phẩy động).
* **Ý nghĩa:** Đây là thước đo **độ phức tạp tính toán** (computational cost) của mô hình AI. **1 GFLOPs** tương đương với $10^9$ (1 tỷ) phép tính cộng, trừ, nhân, chia số thực.
* **Lưu ý nhỏ:** Trong bảng thông số mô hình, chữ **"s"** viết thường (`GFLOPs`) mang nghĩa số nhiều, chỉ **tổng khối lượng phép tính** cho một lần chạy qua mạng (1 forward pass). Nó khác với `GFLOPS` (chữ S viết hoa, viết tắt của *per second*) dùng để đo tốc độ xử lý mỗi giây của phần cứng GPU/CPU.

### 1.2. "960 px" là độ phân giải hay kích thước ảnh?
Trong ngữ cảnh huấn luyện và suy luận mô hình Computer Vision, cả hai cách gọi **kích thước ảnh đầu vào (input size)** và **độ phân giải đầu vào (input resolution)** đều được dùng thay thế cho nhau.

Cụ thể, `960 px` là cách viết tắt của kích thước **$960 \times 960\text{ pixels}$** (thường qua bước resize + padding giữ nguyên tỷ lệ gọi là *letterbox* sao cho cạnh lớn nhất bằng $960\text{ px}$).

**Tại sao phải ghi kèm `ở 960 px`?**  
Vì mạng tích chập (CNN) như YOLO trượt các bộ lọc trên toàn bộ diện tích ảnh. Nếu bạn tăng kích thước ảnh từ mức mặc định `640 px` lên `960 px`, diện tích ảnh tăng lên $(960/640)^2 = 2.25$ lần. Do đó, số phép tính (GFLOPs) cũng tăng tỷ lệ thuận khoảng $2.25$ lần (YOLOv8s ở $640\text{ px}$ chỉ tốn khoảng $\approx 28.6\text{ GFLOPs}$, lên $960\text{ px}$ thì tăng thành $64.49\text{ GFLOPs}$).

### 1.3. Cụm "64.49 GFLOPs ở 960 px, 7.03 ms trên PC GPU" nghĩa là gì?
* Khi đưa **1 ảnh** có kích thước **$960 \times 960\text{ px}$** vào mô hình YOLOv8s:
  * Mô hình cần thực hiện tổng cộng **64.49 tỷ phép tính số thực** để phân tích ảnh và trả về kết quả nhận diện (bounding box, nhãn, độ tin cậy).
  * Trên PC GPU dùng để đo đạc, thời gian để tính xong 64.49 tỷ phép tính đó mất **7.03 mili-giây (ms)** — đây là độ trễ suy luận (*inference latency*).
* **Quy đổi tốc độ:** Nếu chỉ tính riêng thời gian chạy mô hình (chưa tính tiền/hậu xử lý), độ trễ $7.03\text{ ms}$ tương đương tốc độ khoảng:
  $$\frac{1000}{7.03} \approx \mathbf{142\text{ FPS}} \text{ (khung hình/giây)}$$

---

## 2. Vì sao cùng GFLOPs nhưng thời gian suy luận (ms) lại chênh lệch lớn?

**Câu hỏi:**  
*Giải thích vì sao hai mô hình có cùng chỉ số GFLOPs nhưng thời gian suy luận (ms) thực tế trên GPU hoặc thiết bị biên lại có thể chênh lệch lớn.*

**Trả lời:**

**GFLOPs chỉ đo khối lượng phép tính lý thuyết**, còn thời gian suy luận thực tế (latency) trên GPU hoặc thiết bị biên bị chi phối bởi 4 yếu tố phần cứng và kiến trúc sau:

1. **Nút thắt bộ nhớ (Memory-bound vs. Compute-bound):**
   * Trên GPU hiện đại, tốc độ tính toán thường nhanh hơn rất nhiều so với tốc độ truyền dữ liệu từ VRAM/DRAM vào nhân xử lý.
   * Chỉ số quyết định là **Arithmetic Intensity** (tỷ lệ giữa số phép tính FLOPs trên số byte dữ liệu phải đọc/ghi từ bộ nhớ).
   * *Ví dụ:* Phép **Depthwise Separable Convolution** (MobileNet) giảm GFLOPs cực mạnh, nhưng phải đọc/ghi feature map liên tục cho rất ít phép tính nên nhân GPU phải "ngồi chờ" dữ liệu (*memory-bound*). Ngược lại, Standard Conv dù nhiều GFLOPs hơn nhưng tái sử dụng dữ liệu tốt nên đôi khi chạy nhanh hơn.

2. **Độ phân mảnh kiến trúc (Fragmentation) & Chi phí gọi Kernel:**
   * GPU đạt hiệu suất cao nhất khi xử lý song song các khối dữ liệu lớn và đồng nhất.
   * Các mô hình có quá nhiều nhánh nhỏ phức tạp (multi-branch như Inception, NASNet) hoặc chia nhỏ thành hàng loạt phép toán vụn vặt sẽ làm tăng **kernel launch overhead** và giảm mức độ tận dụng GPU (*low GPU utilization*).
   * Các mô hình cấu trúc tuần tự, phẳng, ít nhánh (như ResNet, RepVGG sau khi gộp nhánh) luôn có độ trễ thấp hơn ở cùng mức GFLOPs.

3. **Các phép toán "tàng hình" trong GFLOPs:**
   * Công thức tính GFLOPs chủ yếu đếm các phép nhân-cộng (MACs) ở lớp Conv và Linear, nhưng gần như bỏ qua các phép toán **element-wise** và biến đổi bộ nhớ: hàm kích hoạt phức tạp (SiLU, GELU, Mish), phép cộng residual (`Add`), nối tensor (`Concat`), chuẩn hóa (`LayerNorm`), đổi chiều (`Transpose/Reshape`, `Softmax`).
   * Những phép này tốn rất ít (hoặc bằng 0) FLOPs nhưng vẫn phải đọc/ghi toàn bộ tensor từ bộ nhớ, gây tốn thời gian đáng kể trên thiết bị biên.

4. **Mức độ hỗ trợ phần cứng & Khả năng gộp lớp (Operator Fusion):**
   * **Tương thích nhân tăng tốc:** NVIDIA Tensor Cores hay NPU tối ưu cực tốt cho phép nhân ma trận dày đặc (FP16/INT8) với số kênh chia hết cho 8 hoặc 16. Nếu dùng toán tử lạ không được hỗ trợ, phép tính sẽ bị **fallback về CPU**, làm độ trễ tăng vọt.
   * **Khả năng gộp lớp (Fusion):** Trình biên dịch suy luận (TensorRT, ONNX Runtime) tăng tốc bằng cách gộp chuỗi `Conv + BatchNorm + Activation` thành một kernel duy nhất.

> **Kết luận:** GFLOPs chỉ nên dùng để tham khảo sơ bộ; tiêu chuẩn quyết định vẫn phải là **đo trực tiếp latency (ms) trên đúng phần cứng mục tiêu** sau khi tối ưu hóa (FP16/INT8).

---

## 3. Đề xuất 5 hình vẽ giảng giải nguyên lý mạng CNN

**Câu hỏi:**  
*Bạn đề xuất hình vẽ cụ thể dùng để trình bày và giảng giải chi tiết về nguyên lý hoạt động của mạng tích chập (CNN).*

**Trả lời:**

Để trình bày và giảng giải mạng tích chập (CNN) một cách trực quan, dễ hiểu từ tổng quan đến chi tiết toán học, nên xây dựng bài giảng xoay quanh **5 hình vẽ cốt lõi** theo đúng dòng chảy dữ liệu:

### 3.1. Sơ đồ kiến trúc tổng quan (End-to-End Pipeline)
* **Cần thể hiện:** Tách rõ mạng thành 2 khối lớn: **Feature Learning** (gồm các cặp `Conv + ReLU` và `Pooling`) và **Classification** (gồm `Flatten`, `Fully Connected`, `Softmax`).
* **Điểm nhấn:** Chỉ rõ sự thay đổi kích thước của khối hộp 3D (tensor) qua từng lớp — chiều rộng/cao nhỏ dần, nhưng độ sâu (số kênh/feature maps) dày lên.

![Sơ đồ tổng quan mạng CNN gồm khối Feature Learning và khối Classification](Media/cnn_architecture.png)
*Hình 1: Kiến trúc tổng quan mạng CNN.*

### 3.2. Cơ chế trượt bộ lọc (2D Convolution & Kernel)
* **Cần thể hiện:** Ma trận ảnh đầu vào có sẵn con số (ví dụ $8 \times 8$), bộ lọc **Kernel** $3 \times 3$ nằm giữa, và ma trận đầu ra (**Destination layer / Feature Map**). Tô màu vùng $3 \times 3$ đang được quét và viết rõ phép nhân cộng tương ứng ngay bên dưới.
* **Mở rộng:** Minh họa thêm **Padding** (viền số 0 xung quanh) và **Stride** (bước nhảy của cửa sổ trượt).

![Minh họa phép tích chập 2D giữa ma trận ảnh 8x8 và bộ lọc kernel 3x3 tạo ra giá trị 5](Media/2d_convolution_kernel.png)
*Hình 2: Cơ chế trượt bộ lọc Convolution.*

### 3.3. Phép gộp giảm chiều (Max Pooling)
* **Cần thể hiện:** Lát cắt ma trận $4 \times 4$ được tô 4 màu khác nhau cho 4 vùng $2 \times 2$ (`stride = 2`). Mũi tên chỉ sang ma trận $2 \times 2$ bên phải, mỗi ô chỉ giữ lại **giá trị lớn nhất** của vùng cùng màu.
* **Điểm nhấn:** Giảm 75% số điểm ảnh (giảm GFLOPs) và tạo **tính bất biến dịch chuyển**.

![Minh họa Max Pooling 2x2 stride 2 nén ma trận 4x4 thành ma trận 2x2](Media/max_pooling_2x2.png)
*Hình 3: Phép giảm chiều Max Pooling $2 \times 2$.*

### 3.4. Phân cấp đặc trưng theo độ sâu (Feature Hierarchy)
* **Cách vẽ:** Vẽ 3 cột song song từ trái sang phải nối với một ảnh thật:
  * **Lớp nông (Low-level):** Phát hiện cạnh ngang, cạnh dọc, đường chéo, mảng màu.
  * **Lớp trung gian (Mid-level):** Ghép các cạnh thành hình khối, mắt, mũi, bánh xe, cửa sổ.
  * **Lớp sâu (High-level):** Ghép các bộ phận thành toàn bộ khuôn mặt hoặc thân xe.

### 3.5. Duỗi phẳng và Phân loại (Flatten → Fully Connected → Softmax)
* **Cách vẽ:** Khối Feature Map 3D cuối cùng (ví dụ $3 \times 3 \times 64$) được "trải thẳng" thành vector 1D (576 phần tử), nối dây chéo sang lớp Fully Connected, và kết thúc bằng **biểu đồ cột xác suất Softmax** (*Car: 0.85, Truck: 0.10, Van: 0.04, Bicycle: 0.01*).

### Bảng tóm tắt bố cục slide & công cụ vẽ

| Thứ tự | Hình vẽ | Mục tiêu giảng giải | Công cụ tạo hình nhanh |
| :--- | :--- | :--- | :--- |
| **1** | Sơ đồ tổng quan CNN | Hình dung dòng chảy dữ liệu & 2 giai đoạn | **PlotNeuralNet** (LaTeX), **NN-SVG** |
| **2** | Ma trận trượt Convolution | Hiểu bản chất toán học của Kernel, Stride, Padding | **Excalidraw**, PowerPoint (Animation) |
| **3** | Lưới màu Max Pooling | Hiểu cách giảm chiều và giữ đặc trưng nổi bật | **Excalidraw**, **draw.io** |
| **4** | Phân cấp Feature Maps | Hiểu lý do cần kiến trúc sâu (Deep Learning) | Ảnh trích xuất từ **CNN Explainer** |
| **5** | Flatten + Softmax | Hiểu cách biến đặc trưng thành nhãn dự đoán | **NN-SVG**, PowerPoint |

---

## 4. Kịch bản thuyết trình chi tiết (Talking Points) cho 5 hình vẽ CNN

**Câu hỏi:**  
*Hãy viết kịch bản thuyết trình chi tiết (talking points) cho 5 hình vẽ minh họa mạng CNN ở trên, kèm các ví dụ thực tế dễ hiểu cho người mới bắt đầu.*

**Trả lời:**  
*(Tổng thời lượng ước tính: 12–15 phút)*

### Slide 1: Sơ đồ kiến trúc tổng quan (2 phút)
* **Mở bài:** "Với máy tính, bức ảnh chỉ là bảng khổng lồ chứa hàng triệu con số từ 0 đến 255. Mạng CNN biến bảng số đó thành câu trả lời: *Đây là ô tô*."
* **2 khối lớn:** Nửa trái là **Feature Learning** (tìm dấu hiệu đặc trưng), nửa phải là **Classification** (ra quyết định).
* **Ví dụ thực tế (Thám tử):** Nửa trái giống việc cầm kính lúp soi hiện trường thu thập manh mối (bánh xe, đèn pha, kính chắn gió). Nửa phải là lúc tổng hợp manh mối để kết luận: *Nghi phạm là một chiếc xe hơi*.

### Slide 2: Cơ chế trượt bộ lọc (3–4 phút)
* **Giải thích:** Dùng ô vuông $3 \times 3$ gọi là **Kernel** trượt từ trái sang phải, trên xuống dưới. Tại mỗi vị trí, nhân từng cặp số tương ứng rồi cộng lại thành **1 con số duy nhất** trên Feature Map.
* **Ví dụ thực tế (Chiếc đèn pin chuyên dụng):** Có đèn pin chỉ sáng rực khi chiếu trúng *cạnh dọc*, có đèn pin chỉ sáng khi gặp *cạnh ngang* hay *đường cong*.
* **Stride & Padding:** Bước nhảy mỗi lần trượt là **Stride**; thêm viền số 0 xung quanh là **Padding** để không bỏ sót mép ảnh.

### Slide 3: Phép gộp giảm chiều Max Pooling (2 phút)
* **Giải thích:** Chia bảng số thành từng nhóm 4 ô ($2 \times 2$), mỗi nhóm chỉ giữ lại **con số lớn nhất**.
* **2 lợi ích:** Giảm 75% lượng dữ liệu thừa và tạo tính bất biến dịch chuyển (vật thể lệch 1–2 pixel vẫn giữ nguyên giá trị max).
* **Ví dụ thực tế (Tóm tắt trang sách):** Dùng bút dạ quang tô đậm **1 ý chính quan trọng nhất** của mỗi đoạn văn thay vì chép lại từng chữ.

### Slide 4: Phân cấp đặc trưng theo độ sâu (3 phút)
* **Giải thích từ Nông → Sâu:**
  * *Lớp đầu:* Nét thẳng, nét cong, mảng sáng tối.
  * *Lớp giữa:* Ghép thành bánh xe, cửa sổ, mắt, mũi.
  * *Lớp sâu nhất:* Ghép thành đầu xe, thân xe, khuôn mặt hoàn chỉnh.
* **Ví dụ thực tế (Xếp hình LEGO / Học đọc):** Chữ cái rời rạc (A, B, C) $\rightarrow$ Từ có nghĩa $\rightarrow$ Câu hoàn chỉnh.

### Slide 5: Duỗi phẳng và Phân loại (2–3 phút)
* **Giải thích:** **Flatten** xếp nối đuôi các con số trong khối 3D thành hàng dọc 1D $\rightarrow$ **Fully Connected** cân đo trọng số $\rightarrow$ **Softmax** chuyển thành tỷ lệ phần trăm xác suất có tổng bằng 100%.
* **Ví dụ thực tế (Hội đồng giám khảo):** Giám khảo "Ô tô" cho 85 điểm, giám khảo "Xe tải" cho 10 điểm. Softmax là màn hình công bố tỷ lệ phiếu bầu cuối cùng.
* **Chốt bài:** Chu trình cốt lõi của CNN: **Quét chi tiết nhỏ (Conv) $\rightarrow$ Giữ ý chính (Pooling) $\rightarrow$ Ghép thành khái niệm lớn (Deep layers) $\rightarrow$ Bỏ phiếu kết luận (Softmax)**.

---

## 5. Số lượng Kernel, chu trình Conv/Pooling và sự kết hợp đặc trưng trong YOLOv8s

**Câu hỏi:**  
*Cụ thể trong YOLOv8 có bao nhiêu chiếc đèn pin chuyên dụng (bộ lọc Kernel)? Mỗi chiếc đèn pin sẽ thực hiện lặp lại bước (Convolution + ReLU và Max Pooling) bao nhiêu lần? Kết quả cuối cùng của giai đoạn Feature Learning là kết quả độc lập riêng của mỗi đèn pin hay là sự kết hợp của nhiều đèn pin?*

**Trả lời:**

### 5.1. Trong YOLOv8s có bao nhiêu chiếc đèn pin (Kernel)?
YOLOv8s tăng dần số lượng đèn pin theo độ sâu ở 5 giai đoạn chính của Backbone:
* **Tầng 1 (P1):** 32 đèn pin.
* **Tầng 2 (P2):** 64 đèn pin.
* **Tầng 3 (P3):** 128 đèn pin.
* **Tầng 4 (P4):** 256 đèn pin.
* **Tầng 5 (P5):** 512 đèn pin.

Tính cả các khối `C2f`, phần cổ mạng (Neck) và đầu dự đoán (Head), toàn bộ YOLOv8s có **hơn 10.000 chiếc đèn pin** (tổng trọng số bên trong là **11.14 triệu tham số**).

### 5.2. Mỗi đèn pin có lặp lại bước (Conv + ReLU + Max Pooling) không?
* **Không phải 1 đèn pin chạy lặp lại:** Mỗi tầng có một dàn đèn pin hoàn toàn mới.
* **Cải tiến của YOLOv8 so với CNN cổ điển:**
  * **Không dùng ReLU:** Dùng hàm kích hoạt **SiLU**.
  * **Không dùng Max Pooling để thu nhỏ ảnh:** Dùng chính **Conv có `Stride = 2`** thực hiện đúng **5 lần** (giảm kích thước ảnh đi $2^5 = 32$ lần: $960 \rightarrow 480 \rightarrow 240 \rightarrow 120 \rightarrow 60 \rightarrow 30\text{ px}$).
  * **Max Pooling chỉ xuất hiện 1 chỗ duy nhất:** Trong khối **SPPF** (*Spatial Pyramid Pooling - Fast*) ở cuối Backbone, nơi lớp Max Pooling ($5 \times 5$) chạy lặp lại **3 lần liên tiếp**.

### 5.3. Kết quả cuối cùng là độc lập hay sự kết hợp?
Chắc chắn là **sự kết hợp chồng lớp**:
* **Kết hợp theo chiều sâu (3D Kernel):** Mỗi đèn pin ở tầng 2 soi xuyên qua cả 32 bản đồ của tầng 1 cùng lúc rồi cộng gộp lại thành 1 bản đồ mới.
* **Kết hợp đa tỷ lệ (Neck PAN-FPN):** Trộn chéo đặc trưng giữa các tầng nông (giàu chi tiết) và tầng sâu (giàu ngữ nghĩa), tạo ra **3 khối đặc trưng đầu ra** (kích thước $120 \times 120$, $60 \times 60$, $30 \times 30$ đối với ảnh $960\text{ px}$) để phát hiện vật thể nhỏ, vừa và lớn.

---

## 6. Quy tắc ánh xạ giữa số lượng đèn pin (Kernel) và số bản đồ đặc trưng

**Câu hỏi:**  
*Ở tầng 1, mỗi đèn pin sẽ tạo ra 32 bản đồ đặc trưng hay cả 32 đèn pin của tầng 1 sẽ tạo ra 32 bản đồ đặc trưng (mỗi đèn pin một bản đồ)?*

**Trả lời:**

**Cả 32 đèn pin tạo ra 32 bản đồ đặc trưng — luôn tuân theo quy tắc: 1 đèn pin = 1 bản đồ đặc trưng.**

* Ảnh đầu vào có **3 kênh màu** (RGB), nên **1 chiếc đèn pin** ở tầng 1 là một khối 3D kích thước **$3 \times 3 \times 3$**.
* Khi trượt qua từng vị trí, nó nhân với cả 3 kênh màu cùng lúc rồi **cộng dồn tất cả thành 1 con số duy nhất** $\rightarrow$ quét hết ảnh cho ra đúng **1 bản đồ đặc trưng (2D)**.
* Tầng 1 có **32 đèn pin** khác nhau $\rightarrow$ tạo ra khối gồm **32 bản đồ đặc trưng**.
* Tương tự, tầng 2 có **64 đèn pin**, mỗi chiếc có kích thước $3 \times 3 \times 32$ để soi xuyên qua 32 bản đồ của tầng 1 $\rightarrow$ xuất ra **64 bản đồ đặc trưng**.

---

## 7. Cách tính chính xác số lượng tham số (trọng số) của lớp Conv2D trong YOLOv8s

**Câu hỏi:**  
*Hướng dẫn cách tính chính xác số lượng tham số (trọng số) của một lớp Conv2D ở tầng 1 và tầng 2 trong YOLOv8s.*

**Trả lời:**

### Công thức tổng quát
$$\text{Số tham số} = (K_h \times K_w \times C_{\text{in}}) \times C_{\text{out}}$$

*(Trong YOLOv8, lớp `Conv2D` đặt `bias=False` vì ngay sau đó có `BatchNorm2d`, và `BatchNorm2d` đóng góp thêm $2 \times C_{\text{out}}$ tham số học được là $\gamma$ và $\beta$).*

### 7.1. Lớp Conv2D đầu tiên ở Tầng 1 (P1)
* **Thông số:** $C_{\text{in}} = 3$, $C_{\text{out}} = 32$, $K_h \times K_w = 3 \times 3$.
* **1 đèn pin:** $3 \times 3 \times 3 = 27$ tham số.
* **Lớp Conv2D (32 đèn pin):** $27 \times 32 = \mathbf{864\text{ tham số}}$.
* **Cộng thêm BatchNorm2d:** $2 \times 32 = 64$ tham số.
* **Tổng khối Conv tầng 1:** $864 + 64 = \mathbf{928\text{ tham số}}$.

### 7.2. Lớp Conv2D đầu tiên ở Tầng 2 (P2)
* **Thông số:** $C_{\text{in}} = 32$, $C_{\text{out}} = 64$, $K_h \times K_w = 3 \times 3$.
* **1 đèn pin:** $3 \times 3 \times 32 = 288$ tham số.
* **Lớp Conv2D (64 đèn pin):** $288 \times 64 = \mathbf{18.432\text{ tham số}}$.
* **Cộng thêm BatchNorm2d:** $2 \times 64 = 128$ tham số.
* **Tổng khối Conv tầng 2:** $18.432 + 128 = \mathbf{18.560\text{ tham số}}$.

### Con số 11.14M tham số tập trung ở đâu?
Ở **Tầng 5 (P5)** ($C_{\text{in}} = 512, C_{\text{out}} = 512$), chỉ riêng **1 lớp Conv2D $3 \times 3$** đã tốn:
$$(3 \times 3 \times 512) \times 512 = \mathbf{2.359.296\text{ tham số}} \quad (\approx 2.36\text{M})$$

Do đó, **tham số** tập trung chủ yếu ở các tầng sâu (P4, P5, Neck), trong khi **GFLOPs** lại tốn nhiều ở các tầng nông (P1, P2, P3) do diện tích ảnh lớn.

---

## 8. Kernel 3×3×3 trên ảnh 960×960 px quét bao nhiêu khối? (Stride & Padding)

**Câu hỏi:**  
*Kernel (3×3×3) tượng trưng cho khối 3×3 px trên ảnh, tương ứng 320 × 320 (khối) cho ảnh kích thước 960 × 960 px đúng không?*

**Trả lời:**

Số vị trí (khối) mà Kernel $3 \times 3 \times 3$ quét trên ảnh $960 \times 960\text{ px}$ phụ thuộc vào **Stride ($S$)** và **Padding ($P$)** theo công thức:

$$O = \left\lfloor \frac{W - K + 2P}{S} \right\rfloor + 1$$

Xét 3 trường hợp cụ thể ($W = 960, K = 3$):

1. **Thực tế YOLOv8s ở Tầng 1 (`Stride = 2`, `Padding = 1`):**
   $$O = \left\lfloor \frac{960 - 3 + 2(1)}{2} \right\rfloor + 1 = 479 + 1 = \mathbf{480}$$
   $\rightarrow$ Quét **$480 \times 480$ vị trí** (trượt chồng lấn).

2. **Lớp Conv giữ nguyên kích thước (`Stride = 1`, `Padding = 1`):**
   $$O = \left\lfloor \frac{960 - 3 + 2(1)}{1} \right\rfloor + 1 = \mathbf{960}$$
   $\rightarrow$ Quét **$960 \times 960$ vị trí**.

3. **Chia ô rời không chồng lấn (`Stride = 3`, `Padding = 0`):**
   $$O = \frac{960 - 3 + 0}{3} + 1 = \mathbf{320}$$
   $\rightarrow$ Lúc này mới có **$320 \times 320$ khối**. Cách cắt ô không chồng lấn này hầu như không dùng trong CNN/YOLO (vì làm đứt gãy thông tin ở mép ô), mà thường chỉ thấy ở bước *Patch Embedding* của Vision Transformer (ViT).

> **Tóm lại:** Kernel $3 \times 3 \times 3$ đúng là tương ứng vùng $3 \times 3\text{ px}$ xuyên qua 3 kênh màu RGB, nhưng ở tầng 1 của YOLOv8s nó quét **$480 \times 480$ vị trí** (do `Stride = 2`), không phải $320 \times 320$ khối.