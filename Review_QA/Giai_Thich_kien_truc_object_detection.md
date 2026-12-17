# Tổng hợp Kiến trúc Object Detection: Two-Stage, One-Stage, Transformer & All-in-One Panoptic

> **Ghi chú về thư mục hình ảnh (`Media/`):**  
> Để hiển thị đầy đủ hình ảnh khi mở file `.md` này, hãy lưu 4 hình ảnh từ luồng chat vào thư mục `Media` nằm cùng cấp với file tài liệu và đặt tên chính xác như sau:
> 1. `Media/two_stage_vs_one_stage.png` — So sánh kiến trúc Two-stage Faster R-CNN và One-stage
> 2. `Media/yolo_one_stage_pipeline.png` — Pipeline One-Stage của YOLO
> 3. `Media/detr_architecture.png` — Kiến trúc End-to-End của DETR
> 4. `Media/yolop_architecture.png` — Kiến trúc Multi-Task của YOLOP

---

## Phần 1: Họ Two-Stage (Faster R-CNN, Cascade R-CNN) vs. Họ One-Stage (YOLO)

### Câu hỏi
> Faster-R-CNN trong lĩnh vực object detect, Họ Two-Stage (Faster R-CNN, Cascade R-CNN): Phải chạy thêm giai đoạn đề xuất vùng (RPN + RoI Align).  
> Theo bạn "giai đoạn đề xuất vùng (RPN + RoI Align)" là làm những gì? Vì sao trong Họ One-Stage (YOLO) không có giai đoạn này?

### Trả lời

Trong họ **Two-Stage** (Faster R-CNN, Cascade R-CNN), giai đoạn đề xuất vùng (**RPN + RoI Align**) đóng vai trò như cơ chế **"nhìn lướt tìm chỗ nghi ngờ, cắt ra rồi mới soi kỹ"**. Ngược lại, họ **One-Stage (YOLO)** gộp toàn bộ quá trình tìm vị trí và phân loại vào một lần tính toán duy nhất trực tiếp trên bản đồ đặc trưng (feature map).

![So sánh kiến trúc Two-stage Faster R-CNN có Proposal generator và bước Crop với kiến trúc One-stage](Media/two_stage_vs_one_stage.png)
*Hình 1: Two-stage Faster R-CNN vs One-stage*

#### 1. Giai đoạn đề xuất vùng (RPN + RoI Align) làm những gì?

Sau khi ảnh đi qua Backbone (ResNet, Swin...) để tạo ra Feature Map, giai đoạn này thực hiện 2 nhiệm vụ tách biệt:

* **RPN (Region Proposal Network) — Lọc vùng tiềm năng:**
  * RPN trượt một mạng tích chập nhỏ trên Feature Map và đặt các khung neo (**Anchor boxes**) với nhiều kích thước, tỉ lệ khác nhau tại mỗi điểm.
  * RPN **không phân loại chi tiết** (không quan tâm là người, xe hay chó). Nó chỉ làm 2 việc: chấm điểm nhị phân **Objectness** (vùng này là *vật thể* hay *nền*?) và hồi quy sơ bộ tọa độ khung bao (**Box regression**).
  * Sau khi dùng NMS để loại bỏ các khung trùng lặp và phần lớn vùng nền (background), RPN xuất ra khoảng vài trăm đến 2.000 vùng ứng viên gọi là **RoIs (Regions of Interest)**.

* **RoI Align — Cắt và chuẩn hóa đặc trưng (bước Crop trong hình):**
  * Các RoI mà RPN đề xuất có kích thước và tỉ lệ dài-rộng rất khác nhau, nhưng đầu phân loại ở Stage 2 (thường gồm các lớp Fully Connected) lại bắt buộc đầu vào phải có kích thước cố định (ví dụ $7 \times 7$).
  * RoI Align ánh xạ tọa độ của từng RoI lên Feature Map rồi cắt đặc trưng ra. Điểm ăn tiền của **RoI Align** (so với RoI Pooling đời đầu) là dùng **nội suy song tuyến tính (bilinear interpolation)** để giữ nguyên tọa độ số thực thay vì làm tròn sang số nguyên, giúp tránh sai lệch vị trí (quantization error) — đặc biệt quan trọng với vật thể nhỏ.
  * Kết quả đầu ra là các tensor đặc trưng đồng nhất kích thước, sẵn sàng đưa vào Stage 2 để phân loại chính xác từng class và tinh chỉnh khung bao lần cuối.

#### 2. Vì sao họ One-Stage (YOLO) không có giai đoạn này?

![Pipeline một giai đoạn của YOLO từ Input Image qua Backbone, Neck FPN, Head dự đoán trực tiếp trên lưới đến NMS](Media/yolo_one_stage_pipeline.png)
*Hình 2: Pipeline One-Stage của YOLO*

YOLO loại bỏ hoàn toàn RPN và RoI Align nhờ 3 khác biệt cốt lõi trong thiết kế:

1. **Dự đoán dày đặc trong một lượt (Dense Prediction):** Thay vì chia làm 2 bước ("có vật thể không?" rồi mới "là vật thể gì?"), YOLO đẩy Feature Map từ Backbone qua Neck (FPN/PANet) để tạo ra các lưới đa tỉ lệ (như $80 \times 80$, $40 \times 40$, $20 \times 20$). Tại mỗi ô lưới (grid cell hoặc anchor-free point), Detection Head **dự đoán đồng thời** cả tọa độ $(x, y, w, h)$ lẫn xác suất của mọi class chỉ trong **một lần truyền thẳng (one forward pass)**.
2. **Kiến trúc tích chập hoàn toàn (Fully Convolutional Head):** Vì không dùng các lớp Fully Connected tách riêng cho từng đối tượng như Faster R-CNN, YOLO không cần cắt (crop) từng vùng RoI ra để ép về kích thước cố định. Toàn bộ việc dự đoán diễn ra song song trên toàn Feature Map bằng phép tích chập.
3. **Tối ưu hóa tốc độ cho bài toán Real-time:** Việc chạy RPN + RoI Align và lặp lại Stage 2 cho hàng trăm RoI tạo ra độ trễ lớn (đặc biệt khi triển khai trên thiết bị biên như Jetson hay hệ thống ADAS cần FPS cao). Bỏ qua bước này giúp YOLO đạt tốc độ suy luận nhanh hơn đáng kể.

| Tiêu chí | Two-Stage (Faster R-CNN, Cascade R-CNN) | One-Stage (YOLO) |
| :--- | :--- | :--- |
| **Cách tiếp cận** | Lọc vùng ứng viên (RPN) $\rightarrow$ Cắt đặc trưng (RoI Align) $\rightarrow$ Phân loại & tinh chỉnh | Dự đoán trực tiếp tọa độ + class trên toàn lưới Feature Map |
| **Xử lý mất cân bằng nền/vật thể** | Tự nhiên nhờ RPN loại bỏ sẵn phần lớn vùng nền (background) | Phải xử lý trực tiếp trong hàm Loss (Focal Loss, Task-Aligned Assigner...) |
| **Độ trễ (Latency)** | Cao hơn (phụ thuộc số lượng RoI được đề xuất) | Rất thấp, ổn định, tối ưu tốt cho TensorRT / Edge AI |
| **Thế mạnh lịch sử** | Định vị khung bao cực chuẩn, mạnh ở cảnh đông đúc / vật thể nhỏ | Tốc độ real-time; các đời mới (YOLOv8–v11) đã thu hẹp gần hết khoảng cách độ chính xác |

---

## Phần 2: Họ Transformer thuần (DETR, Deformable DETR, DINO, RT-DETR)

### Câu hỏi
> Vậy họ Transformer thuần thì có gì khác?

### Trả lời

Họ **Transformer thuần** (đại diện là **DETR** và các thế hệ kế nhiệm như **Deformable DETR, DINO, RT-DETR**) thay đổi hoàn toàn tư duy thiết kế: thay vì rải khung neo rồi lọc trùng, mô hình coi Object Detection là bài toán **dự đoán tập hợp trực tiếp (Direct Set Prediction)**. Nó loại bỏ không chỉ RPN và RoI Align, mà còn bỏ luôn cả **Anchor boxes** lẫn bước hậu xử lý **NMS**.

![Kiến trúc DETR gồm Backbone, Transformer Encoder-Decoder với Object Queries và Prediction Heads dự đoán trực tiếp class, box hoặc no object](Media/detr_architecture.png)
*Hình 3: Kiến trúc End-to-End của DETR*

#### 3 điểm khác biệt cốt lõi của họ Transformer

1. **Object Queries thay cho RPN và lưới (Grid):**
   * Thay vì trượt cửa sổ hay dự đoán dày đặc trên hàng nghìn ô lưới như YOLO, Transformer Decoder dùng một tập cố định (thường $N = 100$ hoặc $300$) các vector học được gọi là **Object Queries**.
   * Mỗi query hoạt động như một "slot" độc lập: nó dùng **Cross-Attention** để tự quét toàn bộ đặc trưng từ Encoder, gom thông tin của đúng một đối tượng rồi đẩy qua mạng **FFN** để xuất ra `(class, box)` hoặc `no object`.

2. **Nhìn toàn cục (Global Context) ngay từ đầu:**
   * Faster R-CNN và YOLO dựa trên tích chập (CNN) nên có vùng tiếp nhận (receptive field) cục bộ, dễ nhầm khi vật thể bị che khuất hoặc quá lớn.
   * **Transformer Encoder** áp dụng Self-Attention cho phép mọi vị trí trên Feature Map tương tác trực tiếp với nhau, nắm bắt tốt quan hệ không gian giữa các vật thể trong toàn khung hình.

3. **Xóa sổ NMS nhờ ghép cặp 1-1 (Bipartite Matching):**
   * Cả Faster R-CNN và YOLO đều sinh ra hàng loạt khung bao trùng lặp quanh cùng một vật thể, buộc phải dùng **NMS (Non-Maximum Suppression)** ở cuối để lọc.
   * DETR dùng thuật toán **Hungarian Matching** trong quá trình huấn luyện để ép ghép đôi **1-1 duy nhất** giữa mỗi nhãn thật (Ground Truth) với đúng 1 Object Query. Các query còn lại đều bị gán nhãn `no object`. Nhờ Self-Attention giữa các query trong Decoder, chúng tự "nhường" nhau để không dự đoán trùng cùng một vật thể — tạo ra pipeline **End-to-End** thực sự.

#### So sánh nhanh 3 họ kiến trúc

| Tiêu chí | Two-Stage (Faster R-CNN) | One-Stage (YOLO) | Transformer (DETR / RT-DETR) |
| :--- | :--- | :--- | :--- |
| **Cơ chế tìm vật thể** | RPN đề xuất vùng $\rightarrow$ RoI Align cắt đặc trưng | Dự đoán trực tiếp trên lưới đa tỉ lệ | **Object Queries** + Cross-Attention |
| **Hậu xử lý NMS** | Bắt buộc | Bắt buộc (trừ đời mới như YOLOv10) | **Không cần** (End-to-End) |
| **Tầm nhìn (Context)** | Cục bộ (CNN) | Cục bộ (CNN) | **Toàn cục** (Self-Attention) |
| **Điểm yếu chính** | Độ trễ cao, phụ thuộc số RoI | Cần tinh chỉnh hàm Loss & NMS tốt | DETR gốc hội tụ chậm, tốn VRAM và yếu ở vật thể nhỏ |

> **Lưu ý thực tế:** DETR bản gốc (2020) rất nặng và bắt vật thể nhỏ kém do độ phức tạp bậc hai của Attention. Các thế hệ sau như **Deformable DETR**, **DINO**, và đặc biệt **RT-DETR** (Real-Time DETR) đã giải quyết nút thắt này bằng cách chỉ attend vào một số điểm lấy mẫu trọng yếu, giúp đạt tốc độ thời gian thực cạnh tranh trực tiếp với YOLO trên GPU/TensorRT mà không dính độ trễ của NMS.

---

## Phần 3: Họ All-in-One Panoptic (YOLOP, HybridNets, YOLOPv2)

### Câu hỏi
> Với Họ All-in-One Panoptic (YOLOP, HybridNets, YOLOPv2) thì sao?

### Trả lời

Họ **All-in-One Panoptic** (**YOLOP, HybridNets, YOLOPv2**) không thay đổi bản chất cách phát hiện vật thể (nhánh detection của chúng vẫn là **One-Stage kiểu YOLO**), mà thay đổi **kiến trúc ở cấp hệ thống** theo hướng **Học đa nhiệm (Multi-Task Learning)**. Thay vì chạy 3 mô hình riêng lẻ cho xe tự lái/ADAS, chúng gộp tất cả vào **một mạng duy nhất** để giải quyết đồng thời 3 bài toán chỉ trong một lần truyền thẳng (single forward pass).

![Kiến trúc YOLOP gồm Backbone và Neck dùng chung, chia thành 3 nhánh Detect head, Drivable area segment head và Lane line segment head](Media/yolop_architecture.png)
*Hình 4: Kiến trúc Multi-Task của YOLOP*

#### 1. Cơ chế cốt lõi: 1 Encoder dùng chung + 3 Head chuyên biệt

Toàn bộ ảnh đầu vào chỉ đi qua **Backbone** và **Neck** đúng một lần để trích xuất đặc trưng chung, sau đó rẽ thành 3 nhánh đầu ra chạy song song:

1. **Detect head (Phát hiện vật thể giao thông):** Hoạt động giống hệt YOLO (dự đoán trực tiếp bounding box và class trên các mức feature map đa tỉ lệ).
2. **Drivable area segment head (Phân đoạn vùng đường đi được):** Dùng các lớp upsampling để phân loại từng pixel thuộc vùng mặt đường an toàn hay không.
3. **Lane line segment head (Phân đoạn vạch kẻ làn đường):** Tách riêng một nhánh phân đoạn nhị phân (binary segmentation) để bắt chính xác các vạch làn mảnh và kéo dài.

**Khác biệt nhanh giữa 3 đại diện tiêu biểu:**
* **YOLOP (2021):** Người mở đường, dùng Backbone CSPDarknet + SPP/FPN (kiểu YOLOv5) với 3 head tách biệt hoàn toàn.
* **HybridNets (2022):** Chuyển sang Backbone EfficientNet + **BiFPN** để tối ưu đa tỉ lệ, gộp vùng đường và vạch làn vào cấu trúc phân đoạn chặt hơn và dùng hàm loss Tversky/Focal để xử lý mất cân bằng pixel vạch làn.
* **YOLOPv2 (2022):** Nâng cấp Backbone lên **E-ELAN** (cảm hứng từ YOLOv7) và lấy đặc trưng ở các tầng nông/sâu khác nhau cho từng head phân đoạn, giúp tăng mạnh cả tốc độ FPS lẫn độ chính xác so với YOLOP đời đầu.

#### 2. Đánh đổi thực tế: All-in-One vs. Pipeline tách rời (Decoupled)

Trong thực tế triển khai trên thiết bị biên (như Jetson Orin), việc chọn **All-in-One** hay chạy **nhiều mô hình chuyên biệt tách rời** (ví dụ: YOLO cho vật thể + UFLDv2 cho làn đường) là một bài toán đánh đổi rõ rệt:

| Tiêu chí | All-in-One Panoptic (YOLOPv2, HybridNets) | Pipeline tách rời (VD: YOLO + UFLDv2) |
| :--- | :--- | :--- |
| **Tốc độ & VRAM** | **Vượt trội** — chỉ tốn chi phí chạy Backbone 1 lần duy nhất | Nặng hơn — phải chạy Backbone lặp lại cho từng mô hình |
| **Độ chính xác từng tác vụ** | Bị giới hạn bởi hiện tượng **xung đột gradient (Task Interference)** khi cân bằng Loss của 3 tác vụ | **Cao hơn** — mỗi mô hình được tối ưu kiến trúc riêng (VD: row-anchor cho làn đường) |
| **Dữ liệu huấn luyện** | Khó — bắt buộc dùng tập dữ liệu có đủ cả 3 loại nhãn trên cùng một ảnh (như **BDD100K**) | Linh hoạt — có thể train riêng từng model trên các bộ dữ liệu tốt nhất cho từng tác vụ |
| **Khả năng nâng cấp** | Cứng — muốn nâng cấp nhánh detect phải thiết kế và train lại cả mạng | Dễ bảo trì — thay nóng từng module (VD: đổi YOLOv8 lên YOLO11) không ảnh hưởng nhánh khác |

> **Tóm lại:** Họ All-in-One Panoptic là lựa chọn tối ưu khi **tài nguyên phần cứng cực kỳ hạn hẹp** và bạn cần một giải pháp gọn nhẹ chạy được ngay cả 3 tác vụ. Ngược lại, khi cần độ chính xác cao ở từng bài toán (như bám làn trong điều kiện che khuất, dựng hình học 3D làn đường) hoặc muốn linh hoạt nâng cấp từng phần, kiến trúc tách rời vẫn chiếm ưu thế.