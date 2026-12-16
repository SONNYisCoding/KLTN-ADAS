# Tổng hợp kiến thức chuyên sâu về YOLOv10s và So sánh với YOLO11s

Tài liệu này tổng hợp đầy đủ các câu hỏi, hình ảnh minh họa và phần giải thích chi tiết về kiến trúc **YOLOv10s** (Dual Label Assignment, Consistent Matching Metric, Efficiency-Driven Design, Accuracy-Driven Design) cũng như so sánh trực tiếp với **YOLO11s** khi triển khai **TensorRT FP16** trên phần cứng biên.

---

## Phần 1: Giải mã Dual Label Assignment (NMS-free) và Tín hiệu Gradient trên YOLOv10s

### Câu hỏi

Giải mã YOLOv10s về vấn đề sau:

> **2.2. Đột phá Dual Label Assignment Triệt tiêu NMS (NMS-free)**
>
> 1. **Bản chất trong các mô hình phát hiện vật thể truyền thống (YOLOv1** $\rightarrow$ **YOLOv9) — "Nhánh One-to-Many để học đa dạng đặc trưng"**
>
>    * *Cơ chế gán nhãn:* Khi huấn luyện mạng (Training), với mỗi một vật thể thực tế trên đường (Ground Truth - ví dụ: một chiếc ô tô), thuật toán sẽ gán chiếc ô tô đó làm mục tiêu học (positive sample) cho nhiều vị trí/anchor box xung quanh nó (gọi là One-to-Many Label Assignment: 1 vật thể gán cho nhiều hộp dự đoán).
>
>    * *Mục đích:* Nhằm cung cấp nguồn tín hiệu gradient dồi dào (rich supervisory signal) từ nhiều góc nhìn và kích thước khác nhau, giúp các lớp Convolution trích xuất được đặc trưng phong phú, mô hình học nhanh và hội tụ tốt.
>
>    * *Nhược điểm lớn nhất:* Vì 1 vật thể được dự đoán bởi nhiều hộp, nên khi chạy thực tế (Inference), mô hình sẽ xuất ra hàng chục hộp bao trùng lặp lên cùng 1 chiếc xe. Do đó, các mạng truyền thống bắt buộc phải dùng thuật toán Non-Maximum Suppression (NMS) để quét và xóa bớt các hộp trùng, làm tăng độ trễ tính toán và gây hiện tượng trồi sụt độ trễ (Latency Jitter $2\text{ ms} \rightarrow 15\text{ ms}$) khi mật độ giao thông đông đúc.
>
> 2. **Đột phá kiến trúc của YOLOv10 (Tsinghua University, 2024) — "Nhánh One-to-One để gán nhãn đơn nhất"**
>
>    * *Ý tưởng cốt lõi:* Làm sao để khi chạy thực tế không cần dùng NMS mà mỗi vật thể chỉ sinh ra đúng 1 hộp bao duy nhất?
>
>    * *Kiến trúc Huấn luyện Đối ngẫu (Dual Heads):* Nhóm tác giả thiết kế 2 nhánh chạy song song trong lúc train:
>
>      * Nhánh One-to-Many: Vẫn gán 1 vật thể cho nhiều hộp để tối ưu hóa việc học đặc trưng sâu ở Backbone.
>
>      * Nhánh One-to-One: Áp dụng cơ chế gán nhãn đơn nhất (chỉ gán 1 vật thể cho đúng 1 hộp dự đoán tốt nhất) để ép nhánh này học cách tự chọn lọc, không sinh ra các hộp trùng lặp.
>
>    * *Khi triển khai thực tế (Inference):* Tác giả loại bỏ hoàn toàn nhánh One-to-Many, chỉ giữ lại nhánh One-to-One.
>
>    * *Kết quả thực tế:* Vì nhánh One-to-One đã được huấn luyện để chỉ đưa ra duy nhất 1 hộp bao cho mỗi vật thể, nên đầu ra hoàn toàn sạch sẽ, triệt tiêu hoàn toàn thuật toán NMS (NMS-free) $\implies$ Tiết kiệm từ $2.5 \sim 4.0\text{ ms}$ độ trễ và triệt tiêu hiện tượng trễ đỉnh phân vị p95 Latency.

**Yêu cầu giải thích rõ hơn:**

* "Nhánh One-to-Many: Vẫn gán 1 vật thể cho nhiều hộp để tối ưu hóa việc học đặc trưng sâu ở Backbone."
* Ví dụ cụ thể về "nhiều hộp xung quanh" là sao?
* Vì sao nhiều hộp thì có thể tối ưu hóa học đa dạng đặc trưng sâu?
* Ví dụ cụ thể để giải thích tín hiệu gradient là gì?
* Vì sao "Mục đích: Nhằm cung cấp nguồn tín hiệu gradient dồi dào (rich supervisory signal) từ nhiều góc nhìn và kích thước khác nhau, giúp các lớp Convolution trích xuất được đặc trưng phong phú, mô hình học nhanh và hội tụ tốt."?

### Giải thích chi tiết

Để hiểu trọn vẹn cơ chế **Dual Label Assignment** của YOLOv10s, hãy nhìn trực tiếp vào sơ đồ kiến trúc dưới đây — nơi nhánh **One-to-many Head** và **One-to-one Head** cùng nối chung vào một bộ trích xuất đặc trưng (**Backbone + PAN**).

![Cơ chế Dual Label Assignments trên YOLOv10](./Media/hinh1.png)

#### 1. Ví dụ cụ thể: "Nhiều hộp xung quanh" là sao?

Khi đưa một bức ảnh vào YOLO, mạng sẽ chia ảnh thành một **lưới ô vuông (grid)** trên bản đồ đặc trưng (feature map). Mỗi ô lưới chịu trách nhiệm dự đoán các hộp bao (bounding box) quanh vị trí của nó.

Hãy nhìn vào hình chú chó ở góc phải sơ đồ trên (hoặc tưởng tượng đó là **1 chiếc ô tô trên đường**):

* **Ở nhánh One-to-Many (hình trên):** Thay vì chỉ bắt 1 ô duy nhất ở chính giữa chiếc xe phải nhận diện, thuật toán gán nhãn chọn ra **6 đến 10 ô lưới xung quanh** (đánh số từ `1` đến `6`) làm **mẫu dương (positive sample)**. Nghĩa là cả ô ở chính giữa thân xe (`1`), ô lệch lên nóc xe (`4`), ô lệch sang bánh trước (`3`) và bánh sau (`5`) đều được giao nhiệm vụ: *"Hãy dự đoán ra toàn bộ chiếc ô tô này!"*
* **Ở nhánh One-to-One (hình dưới):** Chỉ duy nhất **1 ô tốt nhất** (vòng tròn màu xanh lá) được gán nhãn là ô tô. Tất cả các ô xung quanh đều bị ép coi là nền (negative sample).

#### 2. Ví dụ cụ thể: Tín hiệu Gradient là gì?

Hiểu một cách trực quan, **tín hiệu gradient** chính là **"lệnh sửa sai"** được gửi ngược từ đầu ra (Head) về các lớp bên trong (Backbone) trong quá trình huấn luyện (Backpropagation).

**Ví dụ:** Giả sử ô lưới số `3` (nằm ở góc dưới bên trái chiếc xe) dự đoán ra một hộp bao bị lệch sang trái 10 pixel và chỉ tự tin 60% đó là ô tô.

1. **Tính sai số (Loss):** Hệ thống so sánh dự đoán này với nhãn chuẩn (Ground Truth) và thấy nó bị lệch.
2. **Tạo Gradient:** Hệ thống tính đạo hàm của sai số này để tạo ra tín hiệu gradient mang thông điệp cụ thể: *"Các bộ lọc (Convolution) ở Backbone ơi, hãy điều chỉnh trọng số để nhận diện rõ hơn phần bánh xe và cản trước, đồng thời dịch tọa độ hộp sang phải 10 pixel!"*
3. **Cập nhật:** Backbone nhận lệnh này và tự chỉnh sửa trọng số để lần sau dự đoán chuẩn hơn.

#### 3. Vì sao "nhiều hộp" lại tạo ra gradient dồi dào và tối ưu hóa Backbone?

Vì cả hai nhánh dùng **chung một Backbone**, việc giữ lại nhánh One-to-Many lúc huấn luyện mang lại 3 lợi ích cốt lõi mà nhánh One-to-One không làm nổi:

* **Học đa góc nhìn không gian (Multi-perspective):** Khi có 6 ô lưới (`1` đến `6`) cùng gửi lệnh sửa sai (gradient) về Backbone cho cùng 1 chiếc xe, các lớp Convolution bị ép phải hiểu chiếc xe từ nhiều điểm nhìn cục bộ khác nhau. Ô `4` dạy Backbone nhận ra xe từ phần nóc/kính lái; ô `3` và `5` dạy Backbone nhận ra xe từ phần bánh và gầm. Nhờ đó, **đặc trưng sâu (deep features)** ở Backbone trở nên cực kỳ toàn diện — dù xe bị che khuất một phần, mạng vẫn nhận ra được.
* **Học đa kích thước (Multi-scale):** Nhánh One-to-Many còn gán nhãn trên nhiều tầng feature map lớn/nhỏ khác nhau của PAN. Nhờ vậy, Backbone cùng lúc nhận được tín hiệu để học tốt cả ô tô ở rất xa (kích thước nhỏ) lẫn ô tô ở ngay trước mũi xe (kích thước lớn).
* **Hội tụ nhanh, tránh "đói tín hiệu":** Trên một bức ảnh có hàng nghìn ô lưới dự đoán, nếu chỉ dùng One-to-One ngay từ đầu, mỗi chiếc xe chỉ tạo ra **1 tín hiệu dương** duy nhất (99,9% còn lại là tín hiệu nền). Lượng gradient quá ít ỏi khiến Backbone học rất chậm, dễ bỏ sót chi tiết và độ chính xác (mAP) bị tụt giảm nghiêm trọng.

**Tóm lại:** Trong YOLOv10s, nhánh **One-to-Many** đóng vai trò như một "huấn luyện viên thể lực" dội lượng gradient dồi dào vào để rèn luyện **Backbone** cực mạnh trong lúc train. Sau khi Backbone đã đủ thông minh, nhánh **One-to-One** chỉ việc tận dụng các đặc trưng xịn đó để học cách lọc ra đúng 1 hộp duy nhất. Đến khi triển khai thực tế (Inference), ta cắt bỏ nhánh One-to-Many đi là có ngay mô hình vừa chính xác, vừa không cần NMS.

---

## Phần 2: Công thức Consistent Matching Metric trong YOLOv10

### Câu hỏi

Giải thích chi tiết công thức Consistent Matching Metric trong YOLOv10 giúp đồng bộ nhánh One-to-Many và One-to-One.

### Giải thích chi tiết

Trong YOLOv10, cả hai nhánh **One-to-Many** và **One-to-One** cùng nối chung vào một bộ trích xuất đặc trưng (**Backbone + PAN**). Nếu hai nhánh dùng hai tiêu chuẩn chấm điểm khác nhau để chọn hộp dự đoán tốt nhất, chúng sẽ sinh ra **khoảng cách giám sát (supervision gap)**: nhánh One-to-Many coi ô lưới A là đẹp nhất, nhưng nhánh One-to-One lại chọn ô lưới B. Điều này khiến Backbone nhận hai luồng tín hiệu gradient mâu thuẫn nhau, làm giảm độ chính xác khi triển khai thực tế.

**Consistent Matching Metric** giải quyết triệt để vấn đề này bằng cách ép hai nhánh sử dụng chung một thước đo đồng nhất — thể hiện qua mũi tên nét đứt nối trực tiếp ô số `1` xuống vòng tròn xanh lá ở phần bên phải sơ đồ dưới đây.

![Đồng bộ hai nhánh bằng Consistent Matching Metric](./Media/hinh2.png)

#### 1. Công thức Matching Metric cơ bản

Để đánh giá mức độ khớp giữa một hộp dự đoán và vật thể thực tế (Ground Truth), cả hai nhánh đều tính điểm số $m$ theo công thức:

$$m(\alpha, \beta) = s \cdot p^\alpha \cdot \text{IoU}(\hat{b}, b)^\beta$$

| Ký hiệu | Tên gọi | Vai trò |
| :--- | :--- | :--- |
| $s$ | **Spatial prior** (Tiên nghiệm không gian) | Nhận giá trị $1$ nếu điểm neo (anchor point) nằm bên trong hộp Ground Truth, và $0$ nếu nằm ngoài. |
| $p$ | **Classification score** (Điểm phân loại) | Xác suất mô hình tự tin hộp đó đúng là vật thể cần tìm (ví dụ: $0.9$ là ô tô). |
| $\text{IoU}(\hat{b}, b)$ | **Intersection over Union** | Độ chồng lấp giữa hộp dự đoán ($\hat{b}$) và hộp thực tế ($b$), đo độ chính xác về vị trí. |
| $\alpha, \beta$ | **Siêu tham số cân bằng** | Quyết định trọng số ưu tiên giữa nhiệm vụ phân loại ($p$) và định vị ($\text{IoU}$). |

#### 2. Cơ chế đồng bộ hai nhánh (Consistent Condition)

Gọi điểm đánh giá của hai nhánh lần lượt là $m_{o2m} = m(\alpha_{o2m}, \beta_{o2m})$ và $m_{o2o} = m(\alpha_{o2o}, \beta_{o2o})$.

Nhóm tác giả YOLOv10 chứng minh rằng để thu nhỏ tối đa khoảng cách giám sát giữa hai nhánh, ta chỉ cần đặt bộ siêu tham số của nhánh One-to-One tỷ lệ thuận với nhánh One-to-Many theo một hằng số dương $r$:

$$\alpha_{o2o} = r \cdot \alpha_{o2m} \quad \text{và} \quad \beta_{o2o} = r \cdot \beta_{o2m}$$

Thay vào công thức gốc (vì $s$ chỉ nhận giá trị $0$ hoặc $1$ nên $s^r = s$), ta thu được mối liên hệ trực tiếp:

$$m_{o2o} = s \cdot p^{r \cdot \alpha_{o2m}} \cdot \text{IoU}(\hat{b}, b)^{r \cdot \beta_{o2m}} = \left(s \cdot p^{\alpha_{o2m}} \cdot \text{IoU}(\hat{b}, b)^{\beta_{o2m}}\right)^r = m_{o2m}^r$$

Trong cấu hình mặc định của YOLOv10, nhóm tác giả chọn phương án đơn giản và hiệu quả nhất là đặt **$r = 1$**, tức là $\alpha_{o2o} = \alpha_{o2m}$ và $\beta_{o2o} = \beta_{o2m}$ (suy ra $m_{o2o} = m_{o2m}$).

#### 3. Tại sao công thức này lại hiệu quả?

* **Bảo toàn thứ hạng tuyệt đối:** Vì hàm số $f(x) = x^r$ (với $r$ dương) là hàm đồng biến, nên ô lưới nào đạt điểm cao nhất ở nhánh One-to-Many (ô số `1` trên sơ đồ) **chắc chắn 100%** cũng là ô lưới duy nhất được chọn làm nhãn dương ở nhánh One-to-One.
* **Triệt tiêu xung đột gradient:** Cả hai nhánh cùng hướng về một mục tiêu tối ưu duy nhất. Backbone vừa được hưởng lợi từ lượng gradient dồi dào của nhánh One-to-Many (từ các ô `1` đến `6`), vừa tối ưu hóa trực tiếp cho đúng ô lưới tốt nhất mà nhánh One-to-One sẽ sử dụng khi chạy Inference.
* **Không tốn chi phí phụ trội:** Việc đồng bộ chỉ là thay đổi cách chọn siêu tham số khi gán nhãn lúc huấn luyện, không thêm bất kỳ tham số hay phép tính nào vào mạng nơ-ron.

---

## Phần 3: Các tối ưu kiến trúc tăng tốc độ trên YOLOv10s (Efficiency-Driven Design)

### Câu hỏi

Giải thích chi tiết các tối ưu kiến trúc giúp YOLOv10s tăng tốc độ như Spatial-Channel Decoupled Downsampling, Lightweight Classification Head và khối CIB.

### Giải thích chi tiết

Bên cạnh việc triệt tiêu NMS, YOLOv10s đạt tốc độ vượt trội nhờ áp dụng chiến lược **Efficiency-Driven Model Design** (thiết kế tối ưu hiệu suất) để cắt bỏ các phép tính dư thừa ở cả Backbone, Neck và Head. Ba cải tiến cốt lõi gồm:

#### 1. Spatial-Channel Decoupled Downsampling (SCDown)

* **Vấn đề ở YOLO truyền thống:** Khi cần giảm một nửa kích thước ảnh ($H \times W \rightarrow \frac{H}{2} \times \frac{W}{2}$) và tăng gấp đôi số kênh ($C \rightarrow 2C$), YOLOv8 dùng duy nhất một lớp **Convolution $3 \times 3$ chuẩn** với `stride = 2`. Việc gộp chung hai tác vụ này gây tốn kém nặng nề với chi phí tính toán $\mathcal{O}(\frac{9}{2} H W C^2)$ và lượng tham số $\mathcal{O}(18 C^2)$.
* **Giải pháp của YOLOv10s:** Tách rời hoàn toàn quá trình biến đổi kênh và giảm kích thước không gian thành 2 bước nối tiếp:
  1. **Pointwise Conv ($1 \times 1$):** Chỉnh số kênh từ $C \rightarrow 2C$ trước mà không làm thay đổi kích thước không gian.
  2. **Depthwise Conv ($3 \times 3$, `stride = 2`):** Giảm kích thước không gian độc lập trên từng kênh.
* **Hiệu quả:** Chi phí tính toán giảm mạnh xuống còn $\mathcal{O}(2 H W C^2 + \frac{9}{2} H W C)$ và tham số giảm xuống $\mathcal{O}(2 C^2 + 18 C)$ — tiết kiệm hơn một nửa FLOPs và tham số, đồng thời bảo toàn thông tin không gian tốt hơn khi thu nhỏ feature map.

#### 2. Lightweight Classification Head

* **Vấn đề ở YOLO truyền thống:** Trong YOLOv8, nhánh phân loại (Classification Head) và nhánh định vị hộp (Regression Head) có cấu trúc đối xứng giống hệt nhau (đều gồm 2 lớp Conv $3 \times 3$ chuẩn và 1 lớp Conv $1 \times 1$). Tuy nhiên, thực nghiệm của nhóm tác giả cho thấy nhánh Regression mới là yếu tố quyết định phần lớn độ chính xác (mAP), còn nhánh Classification bị dư thừa năng lực tính toán nghiêm trọng.
* **Giải pháp của YOLOv10s:** Giữ nguyên nhánh Regression để bảo toàn độ chính xác tọa độ, nhưng thay 2 lớp Conv $3 \times 3$ chuẩn ở nhánh Classification bằng **2 lớp Depthwise Separable Convolution** (mỗi lớp gồm một Depthwise Conv $3 \times 3$ nối tiếp một Pointwise Conv $1 \times 1$), sau đó mới đi qua lớp Conv $1 \times 1$ cuối cùng.
* **Hiệu quả:** Giảm đáng kể lượng FLOPs và độ trễ ở phần đầu ra (Head) mà độ chính xác gần như không bị suy giảm.

#### 3. Khối CIB (Compact Inverted Block) và Rank-Guided Block Design

Trong các bản YOLO trước, toàn bộ các tầng (stage) từ nông đến sâu đều dùng chung một khối cơ bản (như Bottleneck trong `C2f`). Khi phân tích toán học, nhóm tác giả phát hiện các tầng sâu có **độ dư thừa thông tin (intrinsic rank thấp)** cao hơn nhiều so với các tầng nông.

![Cấu trúc khối CIB và C2fCIB trong YOLOv10](./Media/hinh3.png)

* **Cấu trúc bên trong CIB:** Như sơ đồ trên, thay vì dùng các lớp Conv $3 \times 3$ chuẩn nặng nề, khối CIB xen kẽ các lớp **Depthwise Conv $3 \times 3$ (`3x3 DW`)** để trộn đặc trưng không gian siêu nhẹ với các lớp **Pointwise Conv $1 \times 1$ (`1x1`)** để trộn đặc trưng giữa các kênh. Khối này sau đó được nhúng vào khung `C2f` tạo thành `C2fCIB`.
* **Chiến lược thay thế Rank-Guided:** YOLOv10s không thay toàn bộ mạng bằng CIB (vì sẽ làm yếu khả năng trích xuất chi tiết ở tầng nông). Thay vào đó, mô hình tính toán chỉ số dư thừa của từng tầng và **chỉ thay khối Bottleneck cũ bằng CIB ở những tầng sâu có độ dư thừa cao nhất**. Cách làm này vừa cắt giảm mạnh thời gian suy luận, vừa không làm tụt mAP.

#### Tổng hợp so sánh 3 tối ưu kiến trúc

| Thành phần | Thiết kế cũ (YOLOv8) | Tối ưu trên YOLOv10s | Lợi ích cốt lõi |
| :--- | :--- | :--- | :--- |
| **Downsampling** | 1 lớp Conv $3 \times 3$ (`stride = 2`) | **SCDown:** Conv $1 \times 1 \rightarrow$ DWConv $3 \times 3$ | Giảm hơn 50% FLOPs & tham số khi hạ độ phân giải |
| **Classification Head** | 2 lớp Conv $3 \times 3$ chuẩn | **Lightweight Head:** 2 lớp Depthwise Separable Conv | Cắt giảm độ trễ ở Head, giữ nguyên độ chính xác |
| **Khối đặc trưng (Stage)** | Dùng chung Bottleneck cho mọi tầng | **C2fCIB** đặt có chọn lọc tại các tầng sâu (Rank-Guided) | Xóa bỏ dư thừa tính toán ở tầng sâu, tăng FPS |

---

## Phần 4: Hai cơ chế tăng độ chính xác trên YOLOv10s (Accuracy-Driven Design)

### Câu hỏi

Giải thích chi tiết 2 cơ chế tăng độ chính xác (Accuracy-Driven Design) trong YOLOv10s là Large-Kernel Depthwise Convolution và Partial Self-Attention (PSA).

### Giải thích chi tiết

Sau khi cắt giảm dư thừa bằng *Efficiency-Driven Design*, YOLOv10s dùng tiếp chiến lược **Accuracy-Driven Model Design** để mở rộng vùng tiếp nhận (receptive field) và khả năng hiểu ngữ cảnh toàn cục mà gần như không làm tăng độ trễ. Hai cơ chế cốt lõi gồm:

#### 1. Large-Kernel Depthwise Convolution

* **Vấn đề:** Các lớp Convolution $3 \times 3$ truyền thống chỉ nhìn được một vùng cục bộ rất hẹp. Đối với các mô hình cỡ nhỏ như **YOLOv10s**, hạn chế này làm giảm khả năng nắm bắt ngữ cảnh xung quanh vật thể. Tuy nhiên, nếu dùng kernel lớn ($7 \times 7$) tràn lan ở mọi tầng thì vừa gây chậm, vừa làm mờ chi tiết của các vật thể nhỏ ở tầng nông.
* **Cách hoạt động trong YOLOv10s:**
  * **Nâng cấp cục bộ bên trong CIB:** Tăng kích thước bộ lọc của lớp Depthwise Convolution thứ hai trong khối CIB từ $3 \times 3$ lên **$7 \times 7$**.
  * **Đặt có chọn lọc ở tầng sâu:** Chỉ áp dụng tại tầng sâu nhất của Backbone (nơi kích thước feature map nhỏ nhất). Điều này vừa mở rộng vùng tiếp nhận cho vật thể lớn, vừa không làm nhiễu đặc trưng của vật thể nhỏ ở các tầng nông.
  * **Tái tham số hóa cấu trúc (Structural Reparameterization):** Lúc huấn luyện (Training), tác giả gắn thêm một nhánh Depthwise Conv $3 \times 3$ chạy song song với nhánh $7 \times 7$ để gradient chảy mượt hơn, giúp mô hình dễ hội tụ. Khi triển khai thực tế (Inference), hai nhánh này được cộng gộp (fuse) thành một lớp $7 \times 7$ duy nhất $\implies$ **không phát sinh thêm bất kỳ độ trễ nào**.

#### 2. Partial Self-Attention (PSA)

Self-Attention (tương tự Transformer) cực mạnh trong việc liên kết thông tin toàn cục trên toàn bộ khung hình, nhưng độ phức tạp tính toán là bậc hai $\mathcal{O}(N^2)$ theo độ phân giải ảnh, rất dễ gây nghẽn cổ chai. YOLOv10s khắc phục điều này bằng thiết kế **PSA** gọn nhẹ như sơ đồ bên dưới.

![Cấu trúc khối Partial Self-Attention (PSA)](./Media/hinh4.png)

* **Chia đôi kênh để giảm tải (`Split`):** Sau khi đi qua lớp `1x1 Conv` đầu tiên, bản đồ đặc trưng được chia đôi theo chiều kênh:
  * **50% số kênh** đi vào khối `MHSA` (Multi-Head Self-Attention) và `FFN` (Feed-Forward Network) để học mối quan hệ toàn cục.
  * **50% số kênh còn lại** đi thẳng qua nhánh tắt để bảo toàn đặc trưng cục bộ.
  * Cuối cùng, hai nhánh được nối lại tại nút `C` (Concat) và trộn thông tin qua lớp `1x1 Conv`.
* **Tinh chỉnh vi mô tăng tốc suy luận:**
  * Giảm số chiều của ma trận Query ($Q$) và Key ($K$) xuống bằng **một nửa** so với Value ($V$) để giảm chi phí nhân ma trận trong `MHSA`.
  * Thay thế `LayerNorm` bằng **`BatchNorm`** để có thể gộp trực tiếp vào các lớp Convolution khi xuất sang TensorRT/ONNX.
* **Vị trí đặt chiến lược:** YOLOv10s chỉ đặt **duy nhất 1 khối PSA ngay sau SPPF ở Stage 4** (cuối Backbone). Với ảnh đầu vào $640 \times 640$, feature map tại đây đã thu nhỏ xuống còn $20 \times 20$, nên chi phí bậc hai của Self-Attention trở nên cực nhỏ.

#### Tóm tắt tác động lên YOLOv10s

| Cơ chế | Vị trí đặt | Mục tiêu chính | Cách giữ độ trễ thấp |
| :--- | :--- | :--- | :--- |
| **Large-Kernel Conv ($7 \times 7$)** | Bên trong khối CIB ở tầng sâu | Mở rộng vùng tiếp nhận cục bộ | Chỉ dùng ở tầng sâu + gộp nhánh $3 \times 3$ khi Inference |
| **Partial Self-Attention (PSA)** | Ngay sau SPPF (cuối Stage 4) | Nắm bắt ngữ cảnh toàn cục (Global Context) | Chỉ chạy Attention trên 50% số kênh ở độ phân giải thấp nhất |

---

## Phần 5: So sánh chi tiết YOLOv10s và YOLO11s (Kiến trúc & Hiệu năng TensorRT FP16)

### Câu hỏi

So sánh chi tiết YOLOv10s và YOLOv11s về kiến trúc (NMS-free vs C3k2/C2PSA) và hiệu năng thực tế khi chạy TensorRT FP16 trên phần cứng biên.

### Giải thích chi tiết

**YOLOv10s** tập trung vào **độ trễ ổn định tuyệt đối** nhờ triệt tiêu NMS (NMS-free), trong khi **YOLO11s** vẫn giữ bước NMS nhưng nhỉnh hơn về **độ chính xác (mAP)** và khả năng nhận diện vật thể nhỏ nhờ tái cấu trúc Backbone bằng khối **C3k2** và **C2PSA**.

![Kiến trúc YOLO11 với C3k2 và C2PSA](./Media/hinh5.png)

#### 1. So sánh kiến trúc: NMS-free vs. C3k2 / C2PSA

Cả hai đều kế thừa nền tảng từ YOLOv8 và cùng dùng **Depthwise Separable Convolution** để làm nhẹ Classification Head, nhưng đi theo hai hướng tối ưu khác nhau:

| Thành phần | YOLOv10s (Tsinghua) | YOLO11s (Ultralytics) |
| :--- | :--- | :--- |
| **Hậu xử lý (Post-processing)** | **NMS-free** (Dual Label Assignment, chỉ giữ nhánh One-to-One khi inference) | **Vẫn dùng NMS** (One-to-Many truyền thống) |
| **Khối đặc trưng chính** | **C2fCIB** (dùng CIB có chọn lọc ở tầng sâu theo Rank-Guided) | **C3k2** (thay thế `C2f`, linh hoạt dùng kernel nhỏ hơn để tăng tốc và giảm tham số) |
| **Cơ chế Attention** | **PSA** (Partial Self-Attention đặt sau SPPF) | **C2PSA** (Cross Stage Partial kết hợp Spatial Attention đặt sau SPPF) |
| **Downsampling** | **SCDown** (tách Conv $1 \times 1$ và DWConv $3 \times 3$) | Conv $3 \times 3$ (`stride = 2`) chuẩn |
| **Đa tác vụ (Ecosystem)** | Chủ yếu tối ưu cho Object Detection | Hỗ trợ đầy đủ Detect, Segment, Pose, OBB |

* **Điểm mạnh của C3k2 (YOLO11s):** Thay vì dùng các lớp Conv lớn lặp lại trong khối Bottleneck như `C2f`, `C3k2` chia nhỏ thành hai lớp Convolution kích thước nhỏ hơn. Cách này giúp trích xuất đặc trưng mượt hơn, giảm lượng tham số thừa mà vẫn giữ độ sâu biểu diễn.
* **Điểm mạnh của C2PSA (YOLO11s):** Mở rộng ý tưởng của PSA bằng cách nhúng cơ chế chú ý không gian (Spatial Attention) vào cấu trúc chia nhánh CSP. Nhờ đó, YOLO11s tập trung tốt hơn vào các vật thể nhỏ hoặc bị che khuất một phần trong cảnh phức tạp.

#### 2. Hiệu năng thực tế khi chạy TensorRT FP16 trên phần cứng biên

So sánh hiệu năng thực tế của hai mô hình ở độ phân giải đầu vào **$640 \times 640$** khi biên dịch sang **TensorRT FP16** trên nền tảng **NVIDIA Jetson Orin** (chế độ 15W):

| Chỉ số đo đạc | YOLOv10s (TensorRT FP16) | YOLO11s (TensorRT FP16) | Nhận xét |
| :--- | :--- | :--- | :--- |
| **mAP@0.5:0.95 (COCO)** | ~46.3% | **~47.0% – 47.5%** | YOLO11s nhỉnh hơn ~0.7–1.2% mAP |
| **Độ trễ suy luận (Inference)** | ~7.5 ms (~133 FPS) | **~7.2 ms (~139 FPS)** | Gần như ngang ngửa trên GPU Jetson Orin |
| **Năng lượng tiêu thụ** | ~0.111 J/frame | **~0.108 J/frame** | Tương đương nhau, rất tiết kiệm điện |
| **Độ ổn định độ trễ (p95/p99)** | **Rất ổn định (phẳng)** | Có thể trồi sụt khi cảnh quá đông | NMS trên CPU của YOLO11s phụ thuộc số hộp dự đoán |
| **Tỷ lệ báo động giả** | Mức chuẩn | **Thấp hơn ~15%** trong cảnh lộn xộn | Lợi thế từ khối C2PSA |

**Lưu ý quan trọng khi triển khai thực tế trên Jetson:**

* **End-to-End vs. Inference thuần:** Con số ~130+ FPS ở trên là tốc độ suy luận GPU thuần. Khi đưa vào pipeline thực tế (đọc camera, giải mã ảnh, tiền xử lý, chạy TensorRT FP16 và hậu xử lý NMS trên CPU) ở độ phân giải $640 \times 640$, YOLO11s trên Jetson Orin Nano 8GB thường đạt khoảng **28–35 FPS end-to-end**.
* **Bài toán NMS trên phần cứng biên:** Với các hệ thống chỉ dùng GPU TensorRT, `EfficientNMS` plugin có thể chạy trực tiếp trên GPU để giảm tải CPU. Tuy nhiên, trên các bộ tăng tốc NPU chuyên dụng hoặc khi CPU đang phải gánh thêm các tác vụ khác (như tracking, optical flow), kiến trúc **NMS-free của YOLOv10s** giúp đơn giản hóa pipeline và tránh nghẽn cổ chai tốt hơn.

#### 3. Nên chọn mô hình nào?

* **Chọn YOLOv10s** nếu hệ thống đặt yêu cầu **độ trễ nhất quán (deterministic latency)** lên hàng đầu — ví dụ: xe tự hành, ADAS hoặc robot phản xạ thời gian thực trong môi trường giao thông mật độ cao cần kiểm soát chặt p95/p99 latency.
* **Chọn YOLO11s** nếu bạn cần **độ chính xác (mAP) cao hơn**, ít báo động giả hơn trong cảnh phức tạp, nhận diện vật thể nhỏ tốt hơn và vẫn đảm bảo tốc độ FP16 cực nhanh trên Jetson Orin.