# CẨM NANG HƯỚNG DẪN ĐỌC FILE LOG VÀ THÔNG SỐ HUẤN LUYỆN YOLOV10
> **Tài liệu tham chiếu chuyên sâu cho Thành viên nhóm, Giảng viên Hướng dẫn và Hội đồng Đánh giá**  
> *Dựa trên tệp log thực tế:* [`Log/kltn-detection-v2-yolov10s.log`](file:///e:/KLTN-ADAS/Log/kltn-detection-v2-yolov10s.log) *(Huấn luyện YOLOv10s trên tập BDD100K với GPU Tesla T4)*

---

## 🧭 1. TỔNG QUAN VỀ BẢN CHẤT CỦA TỆP LOG HUẤN LUYỆN

Một tệp log huấn luyện mô hình thị giác máy tính như `kltn-detection-v2-yolov10s.log` thường có dung lượng lớn (hàng triệu ký tự, hàng chục nghìn dòng) và thoạt nhìn rất rối rắm. Bản chất kỹ thuật của nó như sau:

1. **Cơ chế ghi tiến trình (Terminal Escape Codes & `\r`)**:
   * Khi huấn luyện, thư viện `tqdm` và `ultralytics` liên tục làm mới thanh tiến trình bằng ký tự về đầu dòng (Carriage Return `\r`). 
   * Khi chuyển hướng đầu ra console vào file `.log`, mỗi lần cập nhật tiến trình sẽ được ghi lại thành một dòng trạng thái mới. Do đó, người đọc sẽ thấy các thông số thay đổi liên tục theo từng mẻ ảnh (batch).
2. **Quy luật vận hành tuần hoàn của vòng lặp (Epoch)**:
   * Toàn bộ quá trình huấn luyện là sự lặp lại luân phiên của **2 pha cốt lõi**:
     $$\underbrace{\text{Pha Huấn Luyện (Training Phase)}}_{\text{Học trên 69.863 ảnh Train (4.367 batches)}} \longrightarrow \underbrace{\text{Pha Kiểm Định (Validation Phase)}}_{\text{Thi thử trên 10.000 ảnh Val (625 batches)}} \longrightarrow \text{Lưu trọng số tốt nhất (best.pt)}$$
   * Cứ hết một Epoch, AI sẽ làm một "bài kiểm tra tổng quát" trên tập Validation để đánh giá năng lực thực tế.

---

## 🔬 2. GIẢI THÍCH CHI TIẾT DÒNG LOG HUẤN LUYỆN (TRAINING ITERATION ROW)

Hãy lấy một dòng log thực tế ở **Epoch 25** trong tệp [`kltn-detection-v2-yolov10s.log`](file:///e:/KLTN-ADAS/Log/kltn-detection-v2-yolov10s.log#L2) để bóc tách:

```text
25/50      5.44G      1.883      1.043       0.91        435        640: 31% ━━━╸──────── 1357/4367 3.3it/s 6:19<15:01
```

Dưới đây là ý nghĩa khoa học và thực tế chi tiết của từng trường thông số:

```
  25/50     5.44G     1.883     1.043     0.91       435     640: 31% ━━━╸──────── 1357/4367   3.3it/s   6:19<15:01
   │         │         │         │         │          │       │    │                  │           │          │      │
   │         │         │         │         │          │       │    │                  │           │          │      └─ Thời gian còn lại của Epoch
   │         │         │         │         │          │       │    │                  │           │          └─ Thời gian đã chạy trong Epoch
   │         │         │         │         │          │       │    │                  │           └─ Tốc độ xử lý (batches/giây)
   │         │         │         │         │          │       │    │                  └─ Batch hiện tại / Tổng số Batches
   │         │         │         │         │          │       │    └─ Thanh tiến trình phần trăm (%) của Epoch
   │         │         │         │         │          │       └─ Kích thước ảnh đầu vào (pixels)
   │         │         │         │         │          └─ Số lượng vật thể thật trong batch hiện tại
   │         │         │         │         └─ Distribution Focal Loss (Tổn thất độ nét biên viền)
   │         │         │         └─ Classification Loss (Tổn thất phân loại 10 lớp vật thể)
   │         │         └─ Box Loss (Tổn thất tọa độ hộp bao vật thể)
   │         └─ Bộ nhớ VRAM GPU đang sử dụng (Gigabytes)
   └─ Vòng lặp Epoch hiện tại / Tổng số Epochs
```

---

### 📋 BẢNG GIẢI THÍCH CHI TIẾT TỪNG THÔNG SỐ HUẤN LUYỆN

| Thông số | Tên chuyên môn | Định nghĩa & Ý nghĩa toán học | Ý nghĩa thực tế trong bài toán ADAS | Chiều hướng mong muốn |
| :---: | :--- | :--- | :--- | :---: |
| **`25/50`** | **Epoch / Total Epochs** | Thể hiện mô hình đang học ở vòng lặp thứ 25 trên tổng số 50 vòng được cấu hình. Mỗi vòng lặp là một lần mô hình duyệt qua toàn bộ $69.863$ ảnh huấn luyện. | Phản ánh tiến độ học tập của mô hình. Tại Epoch 25, mô hình đã hoàn thành $50\%$ toàn bộ giáo trình sàng lọc (*Screening*). | Tiến dần từ $1 \rightarrow 50$. |
| **`5.44G`** | **Allocated GPU Memory** | Bộ nhớ đồ họa (VRAM) mà PyTorch và CUDA đang cấp phát cho tiến trình huấn luyện hiện tại (đơn vị: Gigabytes). | Card đồ họa NVIDIA Tesla T4 trên Kaggle có dung lượng $16\text{ GB}$. Việc sử dụng $5.44\text{ GB}$ (chiếm $\approx 34\%$ VRAM) chứng tỏ cấu hình `batch=16, imgsz=640` là tối ưu, hoàn toàn an toàn và không có nguy cơ bị sập do tràn bộ nhớ (*Out-Of-Memory - OOM*). | Ổn định, không tăng đột biến liên tục (tránh rò rỉ bộ nhớ). |
| **`1.883`** | **`box_loss` (Bounding Box Loss)** | Hàm mất mát đo sai số khoảng cách giữa tọa độ hộp dự đoán $(\hat{x}, \hat{y}, \hat{w}, \hat{h})$ và hộp thực tế $(x, y, w, h)$ thông qua chỉ số CIoU (*Complete Intersection over Union*). | Đo lường mức độ "vẽ lệch" khung của xe cộ/người đi bộ. Ở Epoch 1, giá trị này thường $>3.5$. Giảm xuống $1.883$ chứng minh AI đã học được cách định vị chính xác vị trí vật cản trên đường. | **Càng thấp càng tốt** (giảm dần đều). |
| **`1.043`** | **`cls_loss` (Classification Loss)** | Hàm mất mát phân loại đối tượng bằng Binary Cross-Entropy Loss hoặc Varifocal Loss trên 10 lớp của BDD100K (*pedestrian, rider, car, truck, bus, train, motorcycle, bicycle, traffic light, traffic sign*). | Đo mức độ nhận diện nhầm lẫn giữa các loại phương tiện (ví dụ: nhìn xe tải đoán nhầm thành xe buýt, nhìn người đi bộ đoán nhầm thành biển báo). Giá trị giảm dần chứng tỏ AI phân biệt các loại vật thể ngày càng chuẩn xác. | **Càng thấp càng tốt** (giảm dần đều). |
| **`0.91`** | **`dfl_loss` (Distribution Focal Loss)** | Hàm mất mát hồi quy phân bố tọa độ biên chi tiết của kiến trúc Anchor-free trên YOLOv8/YOLOv10, hỗ trợ mô hình dự đoán tọa độ như một phân bố xác suất thay vì một điểm cứng. | Giúp các đường viền cạnh của hộp bao (trên, dưới, trái, phải) bám sát các mép thực tế của xe cộ hơn, đặc biệt khi vật thể bị che khuất một phần hoặc bị chói lóa. | **Càng thấp càng tốt** (thường hội tụ quanh $0.85 - 0.95$). |
| **`435`** | **Instances in Batch** | Tổng số lượng vật thể gán nhãn thực tế (*ground-truth boxes*) có mặt trong mẻ huấn luyện hiện tại. | Với kích thước mẻ `batch=16` ảnh, việc có 435 vật thể nghĩa là trung bình mỗi bức ảnh đường phố chứa $\approx 27.2$ đối tượng (mật độ giao thông cao, phản ánh độ phức tạp cao của tập dữ liệu BDD100K). | Biến thiên tự nhiên theo từng mẻ ảnh. |
| **`640`** | **Image Resolution (Pixels)** | Độ phân giải của ảnh đưa vào mạng sau khi áp dụng phép co giãn bảo toàn tỉ lệ (*Letterbox Resize*): $640 \times 640$ pixels. | Là độ phân giải tiêu chuẩn vàng cho hệ thống ADAS thời gian thực: đủ chi tiết để phát hiện vật thể ở cự ly xa mà vẫn đảm bảo tốc độ suy luận nhanh. | Cố định xuyên suốt quá trình huấn luyện. |
| **`31% ━━━╸`** | **Epoch Progress Bar** | Tỉ lệ phần trăm khối lượng công việc đã hoàn thành của riêng Epoch 25. | Trực quan hóa tiến độ xử lý của vòng lặp hiện tại. | Tăng từ $0\% \rightarrow 100\%$. |
| **`1357/4367`** | **Current Batch / Total Batches** | Số thứ tự của mẻ ảnh đang tính toán trên tổng số mẻ ảnh trong 1 Epoch. | Tập huấn luyện BDD100K có $69.863$ ảnh. Khi chia theo `batch=16`, ta có: $\lceil 69.863 / 16 \rceil = 4.367\text{ batches}$. Tại mẻ 1.357, GPU đã nạp và học xong $21.712$ ảnh của vòng 25. | Tăng từ $1 \rightarrow 4.367$. |
| **`3.3it/s`** | **Training Throughput (Iterations/s)** | Tốc độ tính toán của phần cứng: xử lý được $3.3$ batches (mẻ) trong mỗi giây. | Quy đổi sang tốc độ xử lý ảnh: $3.3\text{ batches/s} \times 16\text{ ảnh/batch} \approx 52.8\text{ ảnh/giây}$. Con số này phản ánh hiệu suất nạp dữ liệu và tính lan truyền xuôi/ngược (*forward/backward pass*) trên GPU Tesla T4. | **Càng cao càng tốt** (phụ thuộc vào GPU). |
| **`6:19<15:01`** | **Elapsed Time < Remaining Time** | Thời gian đã chạy của Epoch này là **6 phút 19 giây**; thời gian ước tính còn lại để kết thúc Epoch này là **15 phút 01 giây**. | Giúp người quản trị tính được tổng thời gian chạy 1 Epoch: $6\text{m}19\text{s} + 15\text{m}01\text{s} \approx 21.3\text{ phút/epoch}$. Từ đó dự toán chính xác thời gian hoàn thành toàn bộ khóa huấn luyện. | Thời gian còn lại đếm lùi về $00:00$. |

---

## 📊 3. GIẢI THÍCH CHI TIẾT BẢNG ĐIỂM KIỂM ĐỊNH (VALIDATION SUMMARY METRICS)

Khi hoàn tất 4.367 batches của pha huấn luyện, mô hình được đưa vào "phòng thi kiểm tra" trên tập Validation gồm **10.000 ảnh mới tinh**. Log sẽ in ra dòng điểm tổng kết chuẩn mực như sau:

```text
Class     Images  Instances      Box(P          R      mAP50  mAP50-95)
all        10000     170805      0.761      0.466       0.52      0.306
```

Đây là phần **quan trọng nhất** để đánh giá năng lực thực tế của mô hình:

```
  all          10000       170805          0.761        0.466         0.520          0.306
   │             │            │              │            │             │              │
   │             │            │              │            │             │              └─ mAP tại ngưỡng IoU 0.50:0.95 (Chấm gắt)
   │             │            │              │            │             └─ mAP tại ngưỡng IoU 0.50 (Chấm dễ)
   │             │            │              │            └─ Recall (Độ bao phủ / Không bỏ sót)
   │             │            │              └─ Precision (Độ chuẩn xác / Ít báo động giả)
   │             │            └─ Tổng số vật thể thực tế trong bài thi (170.805 đối tượng)
   │             └─ Tổng số ảnh trong đề thi (10.000 bức ảnh BDD100K Val)
   └─ Đánh giá trung bình trên tất cả 10 lớp đối tượng
```

---

### 📋 BẢNG GIẢI THÍCH Ý NGHĨA CÁC CHỈ SỐ ĐO LƯỜNG (METRICS)

| Chỉ số | Tên đầy đủ | Công thức toán học | Ý nghĩa ngôn ngữ đời thường | Ý nghĩa sống còn trong hệ thống ADAS |
| :---: | :--- | :---: | :--- | :--- |
| **`Images`** | **Validation Images** | $N = 10.000$ | Số lượng ảnh dùng để kiểm định. Đây là tập dữ liệu mô hình chưa từng được thấy lúc huấn luyện. | Đảm bảo tính khách quan, chống việc mô hình "học vẹt". |
| **`Instances`** | **Total Ground-truth Objects** | $M = 170.805$ | Tổng số lượng vật thể được các chuyên gia gán nhãn thủ công trên 10.000 ảnh kiểm định. | Thể hiện quy mô bài thi: AI phải tìm đúng 170.805 vật cản trên đường. |
| **`Box(P)`** | **Precision (Độ chuẩn xác)** | $\text{Precision} = \frac{TP}{TP + FP}$ | **"Nói câu nào, đúng câu đó"**: Trong số tất cả các vật thể mà AI phát hiện và giơ tay khẳng định *"Kia là xe hơi/người đi bộ"*, có bao nhiêu phần trăm thực sự là xe hơi/người đi bộ thật. | **Kiểm soát báo động giả (False Alarm)**: Đạt $76.1\%$ nghĩa là khi hệ thống phát hiện chướng ngại vật, tài xế có thể tin cậy cao; giảm thiểu tối đa hiện tượng "phanh ma" (phanh đột ngột vì nhận diện nhầm bóng râm thành xe). |
| **`R`** | **Recall (Độ nhạy / Độ bao quát)** | $\text{Recall} = \frac{TP}{TP + FN}$ | **"Mắt tinh, không bỏ sót"**: Trong số tất cả 100 vật thể thực tế đang tồn tại trên đường, AI phát hiện được bao nhiêu vật thể. | **Kiểm soát bỏ sót chướng ngại vật (Missed Detection)**: Đạt $46.6\%$ ở Epoch 25 nghĩa là AI phát hiện được gần một nửa số vật thể (những đối tượng bị bỏ sót thường nằm ở cự ly quá xa xôi $\ge 150\text{m}$, bị khuất dạng sâu hoặc trong bóng đêm dày đặc). |
| **`mAP50`** | **Mean Average Precision @ IoU 0.50** | $\text{mAP}_{50} = \frac{1}{C}\sum_{c=1}^C \text{AP}_{c}^{0.50}$ | **"Điểm thi tiêu chuẩn thông thường"**: Độ chính xác trung bình khi quy ước rằng chỉ cần hộp vẽ của AI chồng lấn từ $50\%$ diện tích trở lên so với hộp thực tế ($\text{IoU} \ge 0.5$) là được tính điểm trúng. | Đạt **$52.0\%$** ở Epoch 25 và tiến lên **$53.9\%$** ở các epoch cuối, chứng minh mô hình định vị rất tốt hầu hết các phương tiện giao thông trên đường. |
| **`mAP50-95`** | **Mean Average Precision @ IoU 0.50:0.95** | $\text{mAP}_{50:95} = \text{Mean}(\text{AP}^{0.50}, \text{AP}^{0.55}, \dots, \text{AP}^{0.95})$ | **"Điểm thi tiêu chuẩn quốc tế khắt khe"**: Điểm số trung bình trên 10 ngưỡng chấm điểm từ dễ ($\text{IoU}=0.50$) đến cực khó ($\text{IoU}=0.95$, đòi hỏi hộp vẽ phải trùng khít $95\%$ vật thể thật). | Đây là con số quan trọng nhất để xếp hạng mô hình thị giác trên toàn cầu. Mức **$30.6\% \rightarrow 31.87\%$** là kết quả rất tốt trên bộ dữ liệu BDD100K đầy nhiễu loạn của đề tài. |

---

## 🩺 4. CẨM NANG 3 BƯỚC "CHẨN ĐOÁN SỨC KHỎE MÔ HÌNH" CHO NGƯỜI MỚI

Khi mở một file log huấn luyện, không cần phải đọc từng dòng từ trên xuống dưới, mà chỉ cần áp dụng **Quy tắc 3 bước chẩn đoán nhanh**:

```
[Mở File Log]
      │
      ├─► Bước 1: So sánh Loss đầu vs Loss cuối ──────────► Có học không? (Loss giảm = TỐT)
      │
      ├─► Bước 2: So sánh Loss Train vs mAP Val ──────────► Có bị học vẹt không? (mAP tăng = TỐT)
      │
      └─► Bước 3: Tính toán Thời gian & VRAM GPU ─────────► Có bị crash hay quá tải không?
```

### 🔹 Bước 1: Mô hình có đang thực sự "thông minh lên" không?
* **Cách xem**: Lấy thông số `box_loss` và `cls_loss` ở Epoch 1 so sánh với Epoch 25 và Epoch 50:
  * Epoch 1: `box_loss ~ 3.20` | `cls_loss ~ 2.45`
  * Epoch 25: `box_loss = 1.88` | `cls_loss = 1.04`
  * Epoch 50: `box_loss = 1.72` | `cls_loss = 0.88`
* **Nhận định**: Cả hai hàm mất mát đều giảm liên tục và mượt mà, không xuất hiện các giá trị lỗi như `nan` (Not a Number) hay `inf` (Vô cùng). Điều này chứng minh thuật toán tối ưu Gradient Descent đang hội tụ hoàn hảo.

### 🔹 Bước 2: Mô hình có bị "học vẹt" (Overfitting) không?
* **Cách xem**: So sánh giữa đà giảm của Train Loss và đà tăng của Validation mAP:
  * Nếu Train Loss tiếp tục giảm sâu nhưng mAP trên tập Validation bị chững lại rồi tụt dốc $\rightarrow$ Mô hình đang bị **Overfitting** (học thuộc lòng dữ liệu cũ mà mất khả năng phán đoán ảnh mới).
  * Nếu Train Loss giảm và mAP trên tập Validation tăng đều đặn qua các mốc ($30.6\% \rightarrow 31.2\% \rightarrow 31.87\%$) $\rightarrow$ Mô hình có **tính tổng quát hóa (Generalization) xuất sắc**.

### 🔹 Bước 3: Dự toán thời gian và Lý giải chiến lược phân bổ phiên chạy (Kaggle Quota)
* **Phân tích số liệu thực tế từ log**:
  * Tốc độ: $3.3\text{ it/s} \rightarrow 1\text{ batch mất } 0.303\text{ giây}$.
  * 1 Epoch gồm $4.367\text{ batches} \rightarrow 4.367 \times 0.303\text{s} \approx 1.323\text{ giây} \approx 22\text{ phút}$.
  * Cộng thêm thời gian chạy Validation 10.000 ảnh ($\approx 1.5\text{ phút}$) $\rightarrow$ Tổng 1 Epoch mất $\approx 23.5\text{ phút}$.
* **Giải thích phương án chia pha chạy (Technical Strategy)**:
  * Toàn bộ 50 Epochs cần: $23.5\text{ phút} \times 50 \approx 1.175\text{ phút} \approx 19.5\text{ giờ}$.
  * Trong khi đó, nền tảng Kaggle quy định **mỗi phiên chạy Docker chỉ kéo dài tối đa 12 giờ**.
  * $\rightarrow$ **Đây chính là lý do kỹ thuật thuyết phục giải thích vì sao nhóm phải chia quá trình huấn luyện thành 2 phiên liên tiếp**:
    * **Pha 1**: Huấn luyện mới từ Epoch $1 \rightarrow 33$ (chạy hết $\sim 12.0\text{ giờ}$, lưu checkpoint `last.pt`).
    * **Pha 2**: Tải checkpoint `last.pt` và chạy nối tiếp (`resume=True`) từ Epoch $34 \rightarrow 50$ (chạy hết $\sim 7.5\text{ giờ}$).

---

## 📚 5. BẢNG TRA CỨU THUẬT NGỮ NHANH (GLOSSARY)

| Thuật ngữ | Viết tắt | Ý nghĩa tóm tắt |
| :--- | :---: | :--- |
| **Epoch** | - | Một chu kỳ huấn luyện trọn vẹn duyệt qua toàn bộ tập dữ liệu huấn luyện. |
| **Batch Size** | - | Số lượng mẫu ảnh được GPU xử lý đồng thời trong một bước tính toán đạo hàm (ở đây `batch=16`). |
| **Iteration / Step** | `it` | Một bước cập nhật trọng số mạng nơ-ron sau khi tính toán xong một Batch. |
| **Out-Of-Memory** | `OOM` | Hiện tượng mô hình vượt quá dung lượng VRAM của card đồ họa dẫn đến tiến trình bị sập. |
| **Intersection over Union**| `IoU` | Tỉ lệ diện tích phần giao nhau chia cho diện tích phần hợp nhau giữa hộp dự đoán và hộp nhãn thật. |
| **True Positive** | `TP` | Số lượng vật thể AI phát hiện đúng vị trí và đúng nhãn. |
| **False Positive** | `FP` | Số lượng vật thể AI phát hiện nhầm (vật thể không có thật hoặc đoán sai nhãn - Báo động giả). |
| **False Negative** | `FN` | Số lượng vật thể có thật trên đường nhưng AI bị bỏ sót (Không nhìn thấy). |
| **Mean Average Precision** | `mAP` | Chỉ số diện tích dưới đường cong Precision-Recall trung bình trên tất cả các lớp đối tượng, thể hiện năng lực tổng hòa của bộ phát hiện. |
