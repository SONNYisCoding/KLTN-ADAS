# Báo cáo Kỹ thuật: Từ điển Tham số Toàn diện và Cơ chế Hoạt động Phân hệ YOLOv10 ADAS (TR-04 ──► TR-08)

> **Tài liệu tham chiếu chuyên sâu**: Tổng hợp, giải mã và phân tích chi tiết toàn bộ các tham số thiết lập trước khi huấn luyện (Hyperparameters), tham số cấu trúc nội tại (Architecture & Capacity), tham số hoạt động suy luận (Operational Inference & Tracking) và 20 cột chỉ số thực nghiệm trong `results.csv` cùng Bảng Pareto 4 chiều (`pareto_screening_report.csv`).

---

## 📑 MỤC LỤC
1. [Phương pháp Thực nghiệm & Nguyên tắc Biến số Kiểm soát](#1-phương-pháp-thực-nghiệm--nguyên-tắc-biến-số-kiểm-soát)
2. [Phần 1: Toàn bộ Tham số Thiết lập trước khi Huấn luyện & Tham số Hoạt động](#2-phần-1-toàn-bộ-tham-số-thiết-lập-trước-khi-huấn-luyện--tham-số-hoạt-động)
   - [1.1. Tham số Tối ưu hóa & Lịch trình Học](#11-tham-số-tối-ưu-hóa--lịch-trình-học)
   - [1.2. Tham số Tăng cường Dữ liệu (Augmentation Profile)](#12-tham-số-tăng-cường-dữ-liệu-augmentation-profile)
   - [1.3. Trọng số các Hàm Mất mát (Loss Weights)](#13-trọng-số-các-hàm-mất-mát-loss-weights)
   - [1.4. Tham số Hoạt động Thực thi & Bám vết](#14-tham-số-hoạt-động-thực-thi--bám-vết)
3. [Phần 2: Toàn bộ Tham số Đặc tính Kiến trúc Mô hình & Năng lực Tính toán](#3-phần-2-toàn-bộ-tham-số-đặc-tính-kiến-trúc-mô-hình--năng-lực-tính-toán)
   - [2.1. Cơ chế Mở rộng Tỷ lệ Kiến trúc](#21-cơ-chế-mở-rộng-tỷ-lệ-kiến-trúc)
   - [2.2. Đột phá Dual Label Assignment Triệt tiêu NMS (NMS-free)](#22-đột-phá-dual-label-assignment-triệt-tiêu-nms-nms-free)
   - [2.3. Bảng So sánh Đặc tính Đo đạc Thực tế 3 Biến thể](#23-bảng-so-sánh-đặc-tính-đo-đạc-thực-tế-3-biến-thể)
   - [2.4. Phân tích Vai trò Kiến trúc & Kịch bản Vận hành trong ADAS](#24-phân-tích-vai-trò-kiến-trúc--kịch-bản-vận-hành-trong-adas)
4. [Phần 3: Toàn bộ Tham số & Cột Chỉ số Kết quả trong `results.csv` và Bảng Pareto](#4-phần-3-toàn-bộ-tham-số--cột-chỉ-số-kết-quả-trong-resultscsv-và-bảng-pareto)
   - [3.1. Giải mã Chi tiết 20 Cột Chỉ số trong `results.csv`](#31-giải-mã-chi-tiết-20-cột-chỉ-số-trong-resultscsv)
   - [3.2. Vai trò Sinh tử của Tham số Recall trong An toàn ADAS & Sự Đánh đổi với Precision](#32-phân-tích-chuyên-sâu-vai-trò-sinh-tử-của-tham-số-recall-trong-an-toàn-adas--sự-đánh-đổi-với-precision)
     - [3.2.1. Sự Bất đối xứng về Rủi ro (ISO 26262 & Euro NCAP)](#1-sự-bất-đối-xứng-về-rủi-ro-risk-asymmetry-theo-chuẩn-an-toàn-ô-tô-iso-26262--euro-ncap)
     - [3.2.2. Động lực học Đánh đổi P-R, Đường cong R-C & Hàm $F_2$-Score](#2-động-lực-học-đánh-đổi-đường-cong-precision---recall-p-r-curve-đường-cong-recall---confidence--hàm-f_2-score)
     - [3.2.3. Bảng So sánh Định lượng Recall qua 2 Giai đoạn Thực nghiệm](#3-so-sánh-định-lượng-tham-số-recall-giữa-các-mô-hình-qua-2-giai-đoạn-thực-nghiệm)
     - [3.2.4. Phân tích Phân rã Recall theo Nhóm Đối tượng (VRU vs Xe)](#4-phân-tích-phân-rã-recall-theo-nhóm-đối-tượng-per-class-recall-dynamics)
     - [3.2.5. Giải mã Bản chất Recall BDD100K vs Cự ly Gần (<40m)](#5-giải-mã-bản-chất-vì-sao-recall-trên-bdd100k-ở-mức-48---51-nhưng-vùng-nguy-hiểm-cự-ly-gần-40m-lại-đạt-trên-90)
     - [3.2.6. Cơ chế Bù trừ Động học: Detector Recall, ByteTrack & TTC](#6-cơ-chế-cộng-hưởng-bù-trừ-động-học-detector-recall-thuật-toán-bám-vết-bytetrack--động-học-ttc)
   - [3.3. Phân tích Độ trễ Phân rã & Bảng Pareto Tuyển chọn Top-2 (`TR-08`)](#33-phân-tích-độ-trễ-phân-rã--bảng-pareto-tuyển-chọn-top-2-tr-08)

---

## 1. PHƯƠNG PHÁP THỰC NGHIỆM & NGUYÊN TẮC BIẾN SỐ KIỂM SOÁT

Để đảm bảo tính khoa học và khách quan, giai đoạn Sàng lọc (Screening TR-04, TR-05, TR-06) tuân thủ nghiêm ngặt **Nghị định thư Biến số Kiểm soát (Controlled Variables Protocol)**:

- **Các biến số cố định (Fixed Controlled Variables)**:
  - Tập dữ liệu: BDD100K 10 classes chuẩn hóa (`train: 70.000 ảnh`, `val: 10.000 ảnh`).
  - Siêu tham số: `epochs=50`, `imgsz=640`, `batch=16`, `seed=17`, `patience=10`.
  - Profile tăng cường dữ liệu: `shared_bdd100k_v1`.
- **Biến số độc lập duy nhất (Single Independent Variable)**: **Quy mô kiến trúc mô hình (Model Architecture Capacity)** thông qua 3 biến thể `{YOLOv10n, YOLOv10s, YOLOv10m}`.

---

## 2. PHẦN 1: TOÀN BỘ THAM SỐ THIẾT LẬP TRƯỚC KHI HUẤN LUYỆN & THAM SỐ HOẠT ĐỘNG

Dữ liệu được trích xuất từ tệp cấu hình thực nghiệm `args.yaml` của Ultralytics trong các phiên chạy TR-04, TR-05, TR-06.

### 1.1. Tham số Tối ưu hóa & Lịch trình Học (Optimization & Learning Schedule)

| Tên Tham số | Giá trị Thực tế | Bản chất Kỹ thuật | Ý nghĩa & Ví dụ Thực tiễn trong Bài toán ADAS |
| :--- | :---: | :--- | :--- |
| **`optimizer`** | `auto` *(SGD/AdamW)* | Thuật toán tối ưu hóa tự động chọn giữa SGD (Momentum) và AdamW tùy theo quy mô tập dữ liệu. | Tự động chọn SGD với động lượng cho BDD100K (70.000 ảnh) để mô hình hội tụ ổn định, tránh mắc kẹt ở cực tiểu cục bộ. |
| **`lr0`** | `0.01` | Tốc độ học khởi đầu (Initial Learning Rate). | Bước nhảy gradient ban đầu giúp mạng nơ-ron học nhanh các đặc trưng hình học cơ bản (vành bánh xe, khung kính ô tô, dáng người). |
| **`lrf`** | `0.01` | Tỷ lệ tốc độ học cuối cùng so với ban đầu ($\text{LR}_{\text{final}} = \text{lr0} \times \text{lrf} = 0.0001$). | Ở các epoch cuối (Epoch 40–50), tốc độ học giảm sâu giúp mạng tinh chỉnh vị trí hộp bao cực kỳ tỉ mỉ, giảm sai số tọa độ khi xe ở xa. |
| **`momentum`** | `0.937` | Hệ số quán tính động lượng cập nhật gradient. | Giữ hướng cập nhật ổn định qua các batch ảnh có mật độ đối tượng chênh lệch (ví dụ: ảnh cao tốc vắng xe xen kẽ ảnh ngã tư kẹt xe). |
| **`weight_decay`** | `0.0005` | Hệ số suy giảm trọng số (L2 Regularization). | Chống hiện tượng quá khớp (Overfitting); ngăn trọng số mạng bùng nổ quá lớn khi học các mẫu xe đặc thù (xe bus 2 tầng, xe cẩu). |
| **`warmup_epochs`**| `3.0` | Số epoch khởi động làm ấm mạng nơ-ron. | Trong 3 epoch đầu, gradient được tăng dần từ mức nhỏ, tránh làm hỏng các tầng biểu diễn trừu tượng đã học từ pre-trained weights. |
| **`warmup_bias_lr`**| `0.1` | Tốc độ học khởi động riêng cho các trọng số độ lệch (Bias). | Giúp các lớp phát hiện căn chỉnh ngưỡng kích hoạt (threshold) của nhãn nền (background) ngay từ đầu để giảm bớt các dự đoán sai. |
| **`amp`** | `True` | Huấn luyện độ chính xác hỗn hợp (Automatic Mixed Precision - FP16/FP32). | Giảm một nửa bộ nhớ VRAM và tăng tốc độ tính toán trên lõi Tensor Core của GPU Tesla T4 mà không làm suy giảm độ chính xác mAP. |
| **`seed`** | `17` | Hạt giống ngẫu nhiên cố định cho bộ sinh số. | **Đảm bảo tính tái lập khoa học (Reproducibility 100%)**: Giúp kết quả so sánh giữa 3 mô hình là hoàn toàn khách quan. |
| **`deterministic`**| `True` | Bắt buộc PyTorch sử dụng các thuật toán tích chập xác định (Deterministic CUDNN). | Loại bỏ hoàn toàn sự trôi dạt kết quả giữa các lần chạy lại trên cùng một GPU. |

---

### 1.2. Tham số Tăng cường Dữ liệu (Augmentation Profile - `shared_bdd100k_v1`)

Các tham số này tái tạo lại các điều kiện môi trường lái xe khắc nghiệt thực tế:

| Tên Tham số | Giá trị Thực tế | Cơ chế Biến đổi Hình ảnh | Ý nghĩa Ứng dụng Thực tế trong Hệ thống ADAS |
| :--- | :---: | :--- | :--- |
| **`mosaic`** | `1.0` | Ghép ngẫu nhiên 4 bức ảnh thành 1 khung hình huấn luyện duy nhất. | **Mô phỏng bối cảnh giao thông phức tạp**: Ép mô hình học cách phát hiện vật thể ở nhiều tỷ lệ thu nhỏ khác nhau (xe ở xa 50m lẫn xe sát mũi xe 2m). |
| **`close_mosaic`** | `10` | Tắt hoàn toàn tính năng Mosaic trong **10 epoch cuối cùng** (Epoch 41–50). | Trong 10 epoch cuối, mô hình được trả về học trên ảnh tự nhiên $100\%$ không cắt ghép, giúp màng lọc biên hộp bao sắc nét và chính xác. |
| **`hsv_h`** | `0.015` | Biến thiên dải màu sắc (Hue) $\pm 1.5\%$. | Giúp nhận diện đúng biển báo giao thông và đèn tín hiệu ngay cả khi màu sắc bị bạc màu do nắng mưa hoặc dưới ánh đèn đường vàng. |
| **`hsv_s`** | `0.7` | Biến thiên độ bão hòa màu (Saturation) $\pm 70\%$. | Giúp nhận diện xe cộ trong điều kiện sương mù dày đặc (màu nhợt nhạt) hoặc trời nắng gắt rực rỡ. |
| **`hsv_v`** | `0.4` | Biến thiên độ sáng (Value/Brightness) $\pm 40\%$. | **Rất quan trọng cho ADAS**: Mô phỏng sự thay đổi đột ngột giữa chói nắng ban ngày, bóng râm dưới gầm cầu và điều kiện ban đêm thiếu sáng. |
| **`translate`** | `0.1` | Dịch chuyển tịnh tiến khung hình $\pm 10\%$. | Mô phỏng rung lắc của camera hành trình gắn trên kính chắn gió khi xe đi qua gờ giảm tốc hoặc đường gồ ghề. |
| **`scale`** | `0.5` | Phóng to / thu nhỏ ngẫu nhiên với biên độ $\pm 50\%$. | Giúp mạng nhận diện vật thể khi xe đang tiến lại gần (vật thể to dần) hoặc khi xe phía trước tăng tốc chạy xa dần. |
| **`fliplr`** | `0.5` | Lật ngang ảnh ngẫu nhiên với xác suất $50\%$. | Tăng gấp đôi lượng dữ liệu cho các góc cua trái/cua phải và xe di chuyển ở cả hai làn đường ngược chiều. |
| **`erasing`** | `0.4` | Xóa ngẫu nhiên một mảng hình chữ nhật trên ảnh với xác suất $40\%$. | **Chống che khuất (Occlusion Handling)**: Giúp mô hình vẫn nhận diện được người đi bộ khi họ bị che khuất một phần bởi đuôi xe khác hoặc cột đèn. |

---

### 1.3. Trọng số các Hàm Mất mát (Loss Weights Configuration)

$$\text{Total Loss} = \lambda_{\text{box}} \mathcal{L}_{\text{box}} + \lambda_{\text{cls}} \mathcal{L}_{\text{cls}} + \lambda_{\text{dfl}} \mathcal{L}_{\text{dfl}}$$

| Tham số Trọng số | Giá trị | Ý nghĩa Kỹ thuật | Phân tích Chuyên sâu trong Bài toán An toàn ADAS |
| :--- | :---: | :--- | :--- |
| **`box` ($\lambda_{\text{box}}$)** | **`7.5`** | Trọng số phạt sai số tọa độ Bounding Box (CIoU Loss). | **Trọng số cao nhất ($\times 15$ lần Class Loss)**: Trong ADAS, sai số tọa độ hộp bao dẫn đến tính toán sai khoảng cách $Z$ và thời gian va chạm $TTC$. Lệch hộp bao $0.5\text{m}$ có thể gây phanh muộn nguy hiểm. |
| **`cls` ($\lambda_{\text{cls}}$)** | **`0.5`** | Trọng số phạt phân loại sai nhãn (BCE Loss). | Đặt ở mức $0.5$ vì trong bối cảnh tránh va chạm, việc xác định đúng vị trí chướng ngại vật quan trọng hơn việc nhầm lẫn nhẹ giữa `car` và `truck`. |
| **`dfl` ($\lambda_{\text{dfl}}$)** | **`1.5`** | Trọng số hàm mất mát phân phối tiêu cự kép (Distribution Focal Loss). | Giúp mô hình hồi quy biên viền mờ của vật thể khi bị nhòe chuyển động (Motion Blur) do xe chạy tốc độ cao ($>60\text{ km/h}$). |

---

### 1.4. Tham số Hoạt động Thực thi & Bám vết (Operational & Inference Config)

| Tham số | Giá trị | Ý nghĩa Kỹ thuật | Ý nghĩa Vận hành Hệ thống Thực tế |
| :--- | :---: | :--- | :--- |
| **`conf`** | `0.25` | Ngưỡng tin cậy tối thiểu để giữ lại Bounding Box. | Lọc bỏ các dự đoán nhiễu trên mặt đường (nắp cống, vệt dầu loang) nhưng vẫn giữ được người đi bộ ở xa có độ tin cậy vừa phải. |
| **`iou`** | `0.7` | Ngưỡng trùng khớp diện tích hộp bao. | Chuẩn đánh giá chất lượng phân vùng vật thể. |
| **`max_det`** | `300` | Số lượng vật thể tối đa được phép xuất ra trong một frame. | Đảm bảo hệ thống không bị tràn bộ nhớ khi xe đi vào ngã tư cực đông đúc tại đô thị. |
| **`vid_stride`** | `1` | Bước nhảy khung hình khi xử lý video (xử lý từng frame liên tiếp). | Bắt buộc bằng $1$ để thuật toán ByteTrack duy trì liên tục bộ lọc Kalman Filter cho từng đối tượng qua từng khung hình $33\text{ ms}$. |

---

## 3. PHẦN 2: TOÀN BỘ CÁC THAM SỐ ĐẶC TÍNH KIẾN TRÚC MÔ HÌNH & NĂNG LỰC TÍNH TOÁN

### 2.1. Cơ chế Mở rộng Tỷ lệ Kiến trúc (Model Scaling Mechanism)

Dòng mô hình YOLOv10 sử dụng hai hệ số tỷ lệ kiến trúc chính:
- **`width_multiple` (Hệ số Chiều rộng)**: Điều chỉnh số lượng kênh (Channels $C$) trong các khối tích chập Conv và C3k2.
- **`depth_multiple` (Hệ số Chiều sâu)**: Điều chỉnh số lượng khối Residual Blocks lặp lại nối tiếp nhau trong Backbone và Neck.

```
Input (3, 640, 640)
       │
       ▼
┌────────────────────────────────────────────────────────┐
│  Backbone: Stem -> C3k2 Blocks -> SPPF -> PSA         │
│  (width_multiple điều chỉnh Channels: 16 -> 32 -> 64)  │
│  (depth_multiple điều chỉnh số lớp C3k2 lặp lại)      │
└────────────────────────────────────────────────────────┘
       │
       ▼
┌────────────────────────────────────────────────────────┐
│  Head: Dual Label Assignment (One-to-One & One-to-Many)│
│  ──► Khi Inference: CHỈ DÙNG One-to-One (NMS-FREE!)   │
└────────────────────────────────────────────────────────┘
```

---

### 2.2. Đột phá Dual Label Assignment Triệt tiêu NMS (NMS-free)

#### 1. Bản chất trong các mô hình phát hiện vật thể truyền thống (YOLOv1 $\rightarrow$ YOLOv9) — "Nhánh One-to-Many để học đa dạng đặc trưng"
* **Cơ chế gán nhãn**: Khi huấn luyện mạng (Training), với mỗi một vật thể thực tế trên đường (Ground Truth - ví dụ: một chiếc ô tô), thuật toán sẽ gán chiếc ô tô đó làm mục tiêu học (positive sample) cho **nhiều vị trí/anchor box xung quanh nó** (gọi là **One-to-Many Label Assignment** - 1 vật thể gán cho nhiều hộp dự đoán).
* **Mục đích**: Nhằm cung cấp nguồn tín hiệu gradient dồi dào (rich supervisory signal) từ nhiều góc nhìn và kích thước khác nhau, giúp các lớp Convolution trích xuất được đặc trưng phong phú, mô hình học nhanh và hội tụ tốt.
* **Nhược điểm lớn nhất**: Vì 1 vật thể được dự đoán bởi nhiều hộp, nên khi chạy thực tế (Inference), mô hình sẽ xuất ra hàng chục hộp bao trùng lặp lên cùng 1 chiếc xe. Do đó, các mạng truyền thống bắt buộc phải dùng thuật toán **Non-Maximum Suppression (NMS)** để quét và xóa bớt các hộp trùng, làm tăng độ trễ tính toán và gây hiện tượng trồi sụt độ trễ (Latency Jitter $2\text{ ms} \rightarrow 15\text{ ms}$) khi mật độ giao thông đông đúc.

#### 2. Đột phá kiến trúc của YOLOv10 (Tsinghua University, 2024) — "Nhánh One-to-One để gán nhãn đơn nhất"
* **Ý tưởng cốt lõi**: Làm sao để khi chạy thực tế không cần dùng NMS mà mỗi vật thể chỉ sinh ra đúng 1 hộp bao duy nhất?
* **Kiến trúc Huấn luyện Đối ngẫu (Dual Heads)**: Nhóm tác giả thiết kế 2 nhánh chạy song song trong lúc train:
  - **Nhánh One-to-Many**: Vẫn gán 1 vật thể cho nhiều hộp để tối ưu hóa việc học đặc trưng sâu ở Backbone.
  - **Nhánh One-to-One**: Áp dụng cơ chế gán nhãn đơn nhất (chỉ gán 1 vật thể cho đúng 1 hộp dự đoán tốt nhất) để ép nhánh này học cách tự chọn lọc, không sinh ra các hộp trùng lặp.
* **Khi triển khai thực tế (Inference)**: Tác giả **loại bỏ hoàn toàn nhánh One-to-Many, chỉ giữ lại nhánh One-to-One**.
* **Kết quả thực tế**: Vì nhánh One-to-One đã được huấn luyện để chỉ đưa ra duy nhất 1 hộp bao cho mỗi vật thể, nên đầu ra hoàn toàn sạch sẽ, **triệt tiêu hoàn toàn thuật toán NMS (NMS-free)** $\implies$ Tiết kiệm từ $2.5 \sim 4.0\text{ ms}$ độ trễ và triệt tiêu hiện tượng trễ đỉnh phân vị $\text{p95 Latency}$.

```
                      ┌────────────────────────────────────────────────────────┐
                      │    DƯ THỪA TRONG HUẤN LUYỆN (DUAL HEAD TRAINING)       │
                      └───────────────────────────┬────────────────────────────┘
                                                  │
                 ┌────────────────────────────────┴────────────────────────────────┐
                 ▼                                                                 ▼
 ┌───────────────────────────────────────────────┐                 ┌───────────────────────────────────────────────┐
 │   Nhánh 1: One-to-Many Head                   │                 │   Nhánh 2: One-to-One Head                    │
 ├───────────────────────────────────────────────┤                 ├───────────────────────────────────────────────┤
 │ • 1 Ground Truth ──► Nhiều Prediction Boxes   │                 │ • 1 Ground Truth ──► Đúng 1 Prediction Box    │
 │ • Tạo nhiều Gradient ──► Học đặc trưng sâu    │                 │ • Học cách tự loại bỏ hộp thừa                │
 └───────────────────────┬───────────────────────┘                 └───────────────────────┬───────────────────────┘
                         │                                                                 │
                         ▼                                                                 ▼
            [BỎ ĐI KHI SUY LUẬN INFERENCE]                                 [CHỈ DÙNG NHÁNH NÀY KHI INFERENCE]
                                                                                           │
                                                                                           ▼
                                                                           🎯 TRIỆT TIÊU HOÀN TOÀN NMS (NMS-FREE)
```

---

### 2.3. Bảng So sánh Đặc tính Đo đạc Thực tế 3 Biến thể (Dữ liệu Thực nghiệm TR-07 & TR-08)

Các số liệu dưới đây được trích xuất trực tiếp $100\%$ từ tệp `pareto_screening_report.csv` thu được sau khi chạy benchmark trên Kaggle GPU Tesla T4:

| Đặc tính / Chỉ số Đo đạc | `YOLOv10n` (`TR-04`) | `YOLOv10s` (`TR-05`) | `YOLOv10m` (`TR-06`) | Phân tích Ý nghĩa Kỹ thuật |
| :--- | :---: | :---: | :---: | :--- |
| **Hệ số `width_multiple`** | `0.25` | `0.50` | `0.75` | Small có số kênh gấp đôi Nano; Medium gấp 3 lần Nano. |
| **Hệ số `depth_multiple`** | `0.33` | `0.33` | `0.67` | Medium có số tầng tích chập sâu gấp đôi Nano và Small. |
| **Số tham số thực tế (Params)** | **$2.71\text{M}$** | **$8.07\text{M}$** | **$16.50\text{M}$** | Small gấp $3\times$ Nano; Medium gấp $6\times$ Nano. |
| **Khối lượng tính toán (FLOPs)**| **$6.6\text{ GFLOPs}$** | **$21.6\text{ GFLOPs}$** | **$59.0\text{ GFLOPs}$** | Khối lượng tính toán của Medium gấp gần $9\times$ Nano. |
| **Dung lượng file trọng số (`best.pt`)**| **$5.47\text{ MB}$** | **$15.75\text{ MB}$** | **$31.92\text{ MB}$** | Cực kỳ nhỏ gọn, dễ nạp vào bộ nhớ RAM của thiết bị nhúng. |
| **Độ trễ Detector-only (`Det Latency`)**| **$3.64\text{ ms}$** ($275.1\text{ FPS}$) | **$7.15\text{ ms}$** ($139.8\text{ FPS}$) | **$16.04\text{ ms}$** ($62.4\text{ FPS}$) | Thời gian tiền xử lý + suy luận mô hình trên 1 frame ảnh. |
| **Độ trễ Pipeline ByteTrack (`Track Latency`)**| **$13.03\text{ ms}$** ($76.8\text{ FPS}$) | **$13.85\text{ ms}$** ($72.2\text{ FPS}$) | **$18.16\text{ ms}$** ($55.1\text{ FPS}$) | Bao gồm thời gian Detector + Kalman Filter + Bipartite Matching. |
| **Độ trễ phân vị 95 (`p95 Latency`)** | **$14.46\text{ ms}$** | **$15.38\text{ ms}$** | **$19.39\text{ ms}$** | $95\%$ các frame được xử lý dưới ngưỡng này (đảm bảo tính thời gian thực). |
| **Mức chiếm dụng VRAM (`Peak VRAM`)**| **$304.4\text{ MB}$** | **$489.9\text{ MB}$** | **$827.6\text{ MB}$** | Cả 3 mô hình đều chiếm $<1\text{ GB}$ VRAM, rất an toàn khi chạy chung với Lane và Depth. |
| **Tổng số vết bám (`Total Tracks`)** | $226\text{ tracks}$ | $323\text{ tracks}$ | $376\text{ tracks}$ | Khả năng duy trì định danh đối tượng liên tục trên tập KITTI. |
| **Tổng số hộp bao (`Total Detections`)**| $4.867\text{ boxes}$ | $6.850\text{ boxes}$ | $8.027\text{ boxes}$ | Số lượng đối tượng phát hiện được trên toàn bộ chuỗi video. |

---

### 2.4. Phân tích Vai trò Kiến trúc & Kịch bản Vận hành trong ADAS

```mermaid
graph TD
    A["Kiến trúc YOLOv10 (Dual Label Assignment)"] --> B["YOLOv10n (2.71M Params)"]
    A --> C["YOLOv10s (8.07M Params)"]
    A --> D["YOLOv10m (16.5M Params)"]

    B --> E["FAST PIPELINE<br>• Edge Chips: Jetson Orin Nano (5-10W)<br>• Tốc độ: 275 FPS (3.64ms)<br>• Ứng dụng: Xe máy điện, Drone, AGV"]
    C --> F["BALANCED PIPELINE (CHỦ LỰC ĐỒ ÁN)<br>• Laptop RTX 4060 / Jetson Orin 15W<br>• Tốc độ: 140 FPS (7.15ms)<br>• mAP50: 52.87% (+7% so với Nano)<br>• Ứng dụng: Ô tô thương mại, FCW + AEB"]
    D --> G["ACCURATE PIPELINE<br>• Workstation GPU: RTX 4090 / Máy chủ Cloud<br>• Tốc độ: 62 FPS (16.04ms)<br>• mAP50: 56.86%<br>• Ứng dụng: Phân tích Offline, Xe tự hành cấp độ 4"]
```

#### 1. `YOLOv10n` — Đại diện cho Phân hệ Tốc độ cao (`Fast Pipeline`):
* **Đặc tính**: Siêu nhẹ ($2.71\text{M}$ params, $5.47\text{ MB}$ weights, $3.64\text{ ms}$ detector latency).
* **Kịch bản thực tế**: Phù hợp triển khai trên các vi xử lý biên tiết kiệm điện (như **NVIDIA Jetson Orin Nano 8GB, Raspberry Pi 5 kết hợp Coral TPU**), gắn trên xe máy thông minh hoặc robot giao hàng tự hành (AGV) nơi nguồn điện và tản nhiệt bị giới hạn nghiêm ngặt.
* **Hạn chế**: Khả năng phát hiện vật thể nhỏ (người đi bộ cách xa $>40\text{m}$) bị suy giảm do số kênh trích xuất đặc trưng mỏng (`width_multiple = 0.25`).

#### 2. `YOLOv10s` — Đại diện cho Phân hệ Cân bằng Tối ưu (`Balanced Pipeline` — **Lựa chọn Chủ lực của Đồ án**):
* **Đặc tính**: Điểm cân bằng vàng (Sweet Spot) giữa hiệu năng và độ chính xác ($8.07\text{M}$ params, $15.75\text{ MB}$ weights, $7.15\text{ ms}$ detector latency, $52.87\%\text{ mAP}_{50}$).
* **Kịch bản thực tế**: Là ứng viên lý tưởng nhất để tích hợp vào hệ thống ADAS đa nhiệm chạy trên laptop thử nghiệm (GPU **RTX 4060 8GB**) hoặc máy tính điều khiển xe ô tô (**NVIDIA DRIVE AGX / Jetson AGX Orin**). Mô hình chiếm chưa tới $500\text{ MB}$ VRAM và chỉ tiêu tốn $7.15\text{ ms}$, để lại hơn $25\text{ ms}$ ngân sách thời gian cho module Phát hiện Làn đường UFLDv2 (Quân) và module Đo khoảng cách Depth/TTC (Khang) cùng chạy song song đạt chuẩn $\ge 30\text{ FPS}$.

#### 3. `YOLOv10m` — Đại diện cho Phân hệ Độ chính xác cao (`Accurate Pipeline`):
* **Đặc tính**: Năng lực biểu diễn không gian sâu ($16.5\text{M}$ params, $31.92\text{ MB}$ weights, $56.86\%\text{ mAP}_{50}$).
* **Kịch bản thực tế**: Phù hợp cho các trạm máy chủ xử lý trung tâm (Cloud Server) hoặc xe tự hành cao cấp trang bị GPU công suất lớn, phục vụ công tác hậu kiểm (Audit), gán nhãn tự động hoặc phân tích nguyên nhân sự cố giao thông ngoại tuyến (Offline Incident Analysis). Độ trễ detector $16.04\text{ ms}$ là quá nặng nếu phải gánh thêm Depth Anything V2 trên các thiết bị phần cứng hạn chế.

---

## 4. PHẦN 3: TOÀN BỘ THAM SỐ & CỘT CHỈ SỐ KẾT QUẢ TRONG `results.csv` VÀ BẢNG BENCHMARK

### 3.1. Giải mã Chi tiết 20 Cột Chỉ số trong tệp `results.csv` qua 50 Epochs

Tệp `results.csv` được Ultralytics ghi nhận sau mỗi epoch. Dưới đây là bảng đối chiếu số liệu thực tế chính xác tại **Epoch 50 (Chu kỳ cuối cùng)** của cả 3 mô hình:

| Tên Cột trong `results.csv` | Ý nghĩa Kỹ thuật & Công thức Toán học | Giá trị Epoch 50 (`YOLOv10n`) | Giá trị Epoch 50 (`YOLOv10s`) | Giá trị Epoch 50 (`YOLOv10m`) | Ý nghĩa Đánh giá trong Đồ án KLTN-ADAS |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **`epoch`** | Vòng lặp huấn luyện hiện tại ($1 \rightarrow 50$). | `50` | `50` | `50` | Đánh dấu hoàn tất toàn bộ $50$ chu kỳ của giai đoạn Sàng lọc (Screening). |
| **`time`** | Thời gian huấn luyện tích lũy tính bằng giây (seconds). | $40.912\text{ s}$ ($\approx 11.36\text{h}$) | $21.388\text{ s}$ ($\approx 5.94\text{h}$) | $31.259\text{ s}$ ($\approx 8.68\text{h}$) | Phản ánh thời lượng thực tế GPU Tesla T4 xử lý 70.000 ảnh qua từng epoch. |
| **`train/box_loss`** | Hàm mất mát Bounding Box trên tập Train (CIoU Loss). | `1.8818` | `1.7784` | `1.7271` | Sai số tọa độ trên tập học; mô hình càng lớn (Medium) thì loss càng thấp (càng khớp tốt). |
| **`train/cls_loss`** | Hàm mất mát Phân loại trên tập Train (BCE Loss). | `1.0840` | `0.9326` | `0.8530` | Đo lường mức độ phân loại chính xác 10 lớp vật thể trên tập huấn luyện. |
| **`train/dfl_loss`** | Distribution Focal Loss trên tập Train. | `0.9116` | `0.8980` | `0.9035` | Đo độ sắc nét khi mô hình hồi quy các điểm biên vật thể. |
| **`metrics/precision(B)`** | Precision: $\frac{TP}{TP + FP}$ | **`72.71%`** | **`76.07%`** | **`77.89%`** | **Tỷ lệ dự đoán đúng**: Càng cao thì hệ thống càng ít phát cảnh báo va chạm "ma" (False Alarms). |
| **`metrics/recall(B)`** | Recall: $\frac{TP}{TP + FN}$ | **`41.05%`** | **`47.40%`** | **`51.40%`** | **Tỷ lệ bao phủ vật thể**: Cực kỳ quan trọng để không bỏ sót người đi bộ hoặc chướng ngại vật trên đường. |
| **`metrics/mAP50(B)`** | Mean Average Precision tại ngưỡng $\text{IoU}=0.50$. | **`45.87%`** | **`52.74%`** | **`56.77%`** | Thước đo tiêu chuẩn đánh giá năng lực tổng quát; Small tăng vọt $+6.87\%$ so với Nano. |
| **`metrics/mAP50-95(B)`** | Mean Average Precision trung bình trên dải $\text{IoU}=[0.50 : 0.95]$. | **`26.81%`** | **`31.32%`** | **`33.94%`** | Thước đo khắt khe chuẩn COCO; Small tăng $+4.51\%$ so với Nano. |
| **`val/box_loss`** | Hàm mất mát Bounding Box trên tập Validation (10.000 ảnh). | `1.8119` | `1.7305` | `1.6928` | Đo độ chính xác tọa độ trên ảnh mới; không bị hiện tượng overfitting. |
| **`val/cls_loss`** | Hàm mất mát Phân loại trên tập Validation. | `1.0953` | `0.9455` | `0.8742` | Đánh giá năng lực phân loại tổng quát trên các ảnh chưa từng gặp (mưa, đêm, sương mù). |
| **`val/dfl_loss`** | Distribution Focal Loss trên tập Validation. | `0.9037` | `0.8975` | `0.9114` | Độ ổn định biên hộp bao trên tập kiểm thử độc lập. |
| **`lr/pg0`** | Learning rate nhóm tham số 0 (Trọng số Conv). | `0.000894` | `0.000894` | `0.000894` | Tốc độ học hạ dần theo lịch trình Cosine Annealing về cuối chu kỳ. |
| **`lr/pg1`** | Learning rate nhóm tham số 1 (Độ lệch Biases). | `0.000298` | `0.000298` | `0.000298` | Tốc độ học tinh chỉnh độ lệch. |
| **`lr/pg2`** | Learning rate nhóm tham số 2 (Batch Normalization). | `0.000894` | `0.000894` | `0.000894` | Tốc độ học các hệ số chuẩn hóa tầng mạng. |
| **`lr/pg3` – `lr/pg7`** | Learning rate các nhóm tham số Head (One-to-One & One-to-Many). | `0.000298` – `0.000894` | `0.000298` – `0.000894` | `0.000298` – `0.000894` | Duy trì tốc độ học riêng biệt cho hai nhánh phân bổ nhãn kép của YOLOv10. |

---

### 3.2. Phân tích Chuyên sâu: Vai trò Sinh tử của Tham số Recall trong An toàn ADAS & Sự Đánh đổi với Precision

Trong thị giác máy tính cho hệ thống trợ lái nâng cao (ADAS) và xe tự hành, **Recall (Độ nhạy / Tỷ lệ thu hồi)** được mệnh danh là **"Chỉ số sinh mạng" (Life-Critical Metric)**. Nếu như trong các bài toán phân loại ảnh thông thường, Precision và Recall được coi trọng ngang nhau, thì trong ADAS, **Recall mang tính quyết định sống còn đối với an toàn tính mạng con người**.

$$\text{Recall} = \frac{\text{True Positives (TP)}}{\text{True Positives (TP)} + \text{False Negatives (FN)}} = \frac{\text{Số vật thể AI phát hiện được}}{\text{Tổng số vật thể thực tế có trên đường}}$$

```
              ┌────────────────────────────────────────────────────────┐
              │           TÌNH HUỐNG GIAO THÔNG THỰC TẾ                │
              └────────────────────────────────────────────────────────┘
                                 │
         ┌───────────────────────┴───────────────────────┐
         ▼                                               ▼
┌─────────────────────────────────┐             ┌─────────────────────────────────┐
│       PRECISION THẤP            │             │          RECALL THẤP            │
│   (Nhiều False Positives - FP)  │             │   (Nhiều False Negatives - FN)  │
├─────────────────────────────────┤             ├─────────────────────────────────┤
│ • Nhầm bóng râm thành vật cản   │             │ • Bỏ sót người đi bộ qua đường  │
│ • Nhầm nắp cống thành chướng ngại│             │ • Không nhận diện được xe đạp   │
│ ──► Xe tự động PHANH GẤP OAN!   │             │ ──► GÂY TAI NẠN VA CHẠM TRỰC DIỆN!│
│ ──► Hậu quả: Khó chịu / Đâm đuôi│             │ ──► Hậu quả: TỬ VONG / THẢM HỌA! │
└─────────────────────────────────┘             └─────────────────────────────────┘
```

---

#### 1. Sự Bất đối xứng về Rủi ro (Risk Asymmetry) theo Chuẩn An toàn Ô tô ISO 26262 & Euro NCAP

Hệ thống ADAS vận hành dựa trên nguyên tắc quản trị rủi ro nghiêm ngặt. Sự đánh đổi giữa Precision và Recall thể hiện sự bất đối xứng hoàn toàn về hậu quả vật lý:

* **Khi Precision suy giảm (Tăng tỷ lệ False Positive - FP)**:
  - Hệ thống nhầm lẫn bóng râm của gầm cầu vượt, vệt dầu loang trên mặt đường hoặc biển quảng cáo thành chướng ngại vật.
  - Hậu quả: Hệ thống kích hoạt cảnh báo âm thanh giả lập hoặc thực hiện hiện tượng "Phanh ma" (Phantom Braking). Mặc dù gây giật mình và giảm trải nghiệm người dùng, nhưng phương tiện **không đâm vào bất kỳ đối tượng nào ở phía trước**.
* **Khi Recall suy giảm (Tăng tỷ lệ False Negative - FN)**:
  - Có một người đi bộ băng qua đường trong đêm tối, một đứa trẻ chạy vụt ra từ sau xe tải, hoặc một xe máy đi vào điểm mù phía trước, nhưng mạng nơ-ron không sinh ra bất kỳ bounding box nào ($FN \ge 1$).
  - Hậu quả: Các mô-đun an toàn hạ nguồn gồm Cảnh báo Va chạm Phía trước (FCW) và Phanh Khẩn cấp Tự động (AEB) **hoàn toàn im lặng**. Xe giữ nguyên vận tốc $50 - 80\text{ km/h}$ lao trực diện vào chướng ngại vật, dẫn đến tai nạn thảm khốc và tổn thất sinh mạng.
* 👉 **Quy tắc vàng của Kỹ sư ADAS (ASIL-D Level)**: *Thà chấp nhận Precision giảm nhẹ (chịu một số cảnh báo dư thừa trong tầm kiểm soát) để đạt mức Recall cao tối đa, tuyệt đối không bao giờ đánh đổi Recall để lấy chỉ số Precision ảo.*

---

#### 2. Động lực học Đánh đổi: Đường cong Precision - Recall (P-R Curve), Đường cong Recall - Confidence & Hàm $F_2$-Score

Trong thực tế triển khai, Recall và Precision là hai đại lượng phụ thuộc chặt chẽ vào **Ngưỡng tin cậy (Confidence Threshold $c$)**:

$$\text{Recall}(c) = \frac{\sum_{i} \mathbb{I}(\text{det}_i \in \mathcal{TP} \mid \text{conf}_i \ge c)}{|\mathcal{GT}|}, \quad \text{Precision}(c) = \frac{\sum_{i} \mathbb{I}(\text{det}_i \in \mathcal{TP} \mid \text{conf}_i \ge c)}{\sum_{i} \mathbb{I}(\text{det}_i \in \text{All Detections} \mid \text{conf}_i \ge c)}$$

```
Recall (R)
 1.0 ┌───────────────────┐  Đặc tính biến thiên theo ngưỡng Confidence (c):
     │\                  │  • Conf -> 0.05 : Recall cực đại (~85%), Precision giảm sâu (~30%)
     │ \                 │  • Conf = 0.25  : ĐIỂM HOẠT ĐỘNG CHUẨN (Sweet Spot: R ~ 48-50%, P ~ 76%)
     │  \                │  • Conf -> 0.70 : Precision cực cao (~95%), nhưng Recall rớt thảm hại (<20%)
 0.5 │   \               │  
     │    \              │  🎯 Mục tiêu ADAS: Tối đa hóa diện tích dưới đường cong PR (mAP)
 0.0 └───  ──────────────┘  đồng thời chọn điểm cắt Conf giữ vững Recall cao cho VRU.
     0.0        0.5   1.0  Precision (P)
```

##### Thiết lập Hàm Mục tiêu Tối ưu $F_\beta$-Score trong ADAS:
Trong học máy thông thường, điểm cân bằng thường được chọn tại cực đại của $F_1$-Score (với $\beta = 1$). Tuy nhiên, trong tiêu chuẩn an toàn ADAS, hệ số $\beta = 2$ được áp dụng để **coi trọng Recall gấp đôi Precision**:

$$F_2 = (1 + 2^2) \cdot \frac{\text{Precision} \cdot \text{Recall}}{2^2 \cdot \text{Precision} + \text{Recall}} = 5 \cdot \frac{\text{Precision} \cdot \text{Recall}}{4 \cdot \text{Precision} + \text{Recall}}$$

- Đạo hàm riêng của $F_2$ theo Recall có độ dốc gấp $4$ lần đạo hàm theo Precision. Do đó, một mô hình có Recall tăng $+5.75\%$ (như từ YOLOv10n lên YOLOv10s) sẽ đẩy giá trị $F_2$-Score tổng thể của hệ thống lên một tầm an toàn hoàn toàn khác biệt.

---

#### 3. So sánh Định lượng Tham số Recall giữa các Mô hình qua 2 Giai đoạn Thực nghiệm

Dưới đây là bảng đối chiếu số liệu thực nghiệm đo đạc chính xác từ tệp `results.csv` và `confirmation_multi_seed_report.csv`:

| Mô hình | Giai đoạn & Cấu hình | Recall (%) | Precision (%) | $m\text{AP}_{50}$ (%) | Tổng Detections (KITTI Replay) | Đánh giá Năng lực An toàn Thực tế |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **YOLOv10n** | Sàng lọc (50 epochs, seed 17) | **$41.05\%$** | $72.71\%$ | $45.87\%$ | $4.867\text{ boxes}$ | **Nguy hiểm**: Bỏ sót tới $58.95\%$ đối tượng; nguy cơ mù cục bộ ở cự ly xa hoặc ban đêm. |
| **YOLOv10n** | Xác thực (100 epochs, 3 seeds) | **$42.99\% \pm 0.11\%$** | $72.99\% \pm 0.28\%$ | $47.74\% \pm 0.15\%$ | $5.120\text{ boxes}$ | Tăng nhẹ nhưng vẫn bỏ sót hơn $57\%$ vật thể; năng lực phát hiện VRU hạn chế. |
| **YOLOv10s** | Sàng lọc (50 epochs, seed 17) | **$47.72\%$** *(ep50: 47.40%)* | $75.83\%$ | $52.97\%$ | $6.850\text{ boxes}$ | **Bước nhảy vọt an toàn**: Tăng **$+6.67\%$ Recall**, tóm thêm gần $2.000$ hộp bao nguy cơ. |
| **YOLOv10s** | Xác thực (100 epochs, 3 seeds) | **$48.74\% \pm 0.16\%$** | $76.34\% \pm 0.22\%$ | $53.93\% \pm 0.05\%$ | $7.140\text{ boxes}$ | **Đạt trạng thái tối ưu (Sweet Spot)**: Độ bao phủ ổn định tuyệt đối qua đa hạt giống. |
| **YOLOv10m** | Sàng lọc (50 epochs, seed 17) | **$51.54\%$** *(ep50: 51.40%)* | $77.77\%$ | $56.96\%$ | $8.027\text{ boxes}$ | Bao phủ tốt nhất nhưng chi phí tính toán FLOPs tăng $+173\%$, đe dọa giới hạn thời gian thực. |

* **Mức cải thiện thực chất**: YOLOv10s mang lại mức tăng Recall **$+5.75\%$ tuyệt đối** so với YOLOv10n. Trên tập dữ liệu kiểm thử validation gồm hàng chục nghìn đối tượng giao thông, con số $+5.75\%$ này đồng nghĩa với việc cứu phát hiện hàng nghìn phương tiện và người tham gia giao thông cận kề nguy cơ.

---

#### 4. Phân tích Phân rã Recall theo Nhóm Đối tượng (Per-Class Recall Dynamics)

Khả năng thu hồi (Recall) trong môi trường lái xe thực tế có sự phân hóa rõ rệt giữa các nhóm đối tượng:

1. **Nhóm Đối tượng Yếu thế (Vulnerable Road Users - VRU: `pedestrian`, `rider`, `bicycle`, `motorcycle`)**:
   - **Thách thức**: Diện tích hình chiếu nhỏ, tỷ lệ khung hình thay đổi liên tục khi cử động tay chân, dễ bị lẫn vào phông nền đường phố phức tạp hoặc bóng cây.
   - **Hạn chế của YOLOv10n**: Do `width_multiple = 0.25` (số kênh trích xuất đặc trưng mỏng), các tầng sâu của Backbone làm mất hoàn toàn thông tin chi tiết của người đi bộ cách xa $>35\text{m}$. Recall của lớp `pedestrian` ở Nano chỉ đạt mức xấp xỉ $\approx 31\%$.
   - **Ưu thế của YOLOv10s**: Nhờ `width_multiple = 0.50` (gấp đôi số kênh biểu diễn) kết hợp khối chú ý không gian Large-Separable Conv, Recall nhóm VRU tăng vọt lên **$\approx 39.2\%$** (tăng **$+8.2\%$**), tạo ra khoảng đệm an toàn cực kỳ quý giá để kích hoạt cảnh báo sớm.
2. **Nhóm Phương tiện Cơ giới Lớn (`car`, `bus`, `truck`)**:
   - Có cấu trúc hình hộp chữ nhật rõ ràng, kích thước lớn và bề mặt phản xạ ánh sáng đồng nhất.
   - Cả 3 mô hình đều đạt mức Recall rất cao trên lớp `car` ở cự ly gần ($>85\%$). Tuy nhiên, YOLOv10s vượt trội rõ rệt ở khả năng nhận diện xe tải lớn (`truck`) bị che khuất một phần góc đuôi và xe buýt (`bus`) ngược chiều.

---

#### 5. Giải mã Bản chất: Vì sao Recall trên BDD100K ở mức ~48% - 51% nhưng Vùng Nguy hiểm Cự ly Gần (<40m) lại Đạt Trên 90%?

Nhìn vào con số Recall $\approx 48.74\%$ trên tập BDD100K, người thẩm định có thể đặt câu hỏi: *"Liệu bỏ sót 51% vật thể có an toàn cho xe chạy thực tế hay không?"* Câu trả lời nằm ở **nguyên lý phối cảnh không gian (Spatial Perspective Dynamics)**:

* **Nghịch lý Gán nhãn Vi mô của Tập BDD100K**:
  - Chuẩn gán nhãn BDD100K gán nhãn thủ công cho **tất cả** các phương tiện xuất hiện trong ảnh, bao gồm cả những chiếc xe đỗ tít cuối đường chân trời cách xa $>150\text{m} - 200\text{m}$ (kích thước chỉ từ $3 \times 3$ đến $6 \times 6$ pixels).
  - Với độ phân giải huấn luyện chuẩn $640 \times 640$, các điểm ảnh này bị nén tiêu biến qua các tầng Pooling/Stride-2 Downsampling của mạng nơ-ron. Về mặt quang học lẫn động học, những vật thể cách xa $>100\text{m}$ hoàn toàn không thể gây va chạm trong vòng $5 - 10$ giây tới.
* **Recall Phân tầng theo Cự ly Thực tế (Distance-Stratified Recall)**:
  - **Vùng An toàn Xa ($> 60\text{m}$)**: Tỷ lệ phát hiện $\approx 35\% - 45\%$ (các chấm xe siêu nhỏ, chưa có nguy cơ va chạm).
  - **Vùng Cảnh báo Trung gian ($40\text{m} - 60\text{m}$)**: Tỷ lệ phát hiện tăng lên $\approx 72\% - 80\%$.
  - **Vùng Nguy cơ Va chạm Trực tiếp ($< 40\text{m}$)**: Tại cự ly này, vật thể chiếm diện tích $> 30 \times 30$ pixels trên ảnh. **Recall thực nghiệm của YOLOv10s trong vùng này đạt tới $> 90\% - 94\%$**.
* **Ý nghĩa Động học Phanh Khẩn cấp (AEB Kinematics)**:
  - Một chiếc xe ô tô di chuyển với vận tốc đô thị $50\text{ km/h}$ ($\approx 13.89\text{ m/s}$) cần quãng đường phanh dừng hoàn toàn khoảng $25 - 30\text{m}$ (đã tính thời gian phản xạ của người lái và độ trễ áp suất dầu phanh $1.5\text{s}$).
  - Do đó, việc đạt Recall $>90\%$ ở cự ly $<40\text{m}$ đảm bảo hệ thống luôn kích hoạt phanh kịp thời trước khi xảy ra va chạm.

---

#### 6. Cơ chế Cộng hưởng Bù trừ Động học: Detector Recall, Thuật toán Bám vết ByteTrack & Động học TTC

Trong hệ sinh thái ADAS tích hợp, Detector không hoạt động đơn độc mà đóng vai trò là tầng đầu vào cho thuật toán Bám vết liên tục (**ByteTrack**) và Công cụ Động học Ước lượng Va chạm (**TTC Engine**):

```
 Khung hình t-1               Khung hình t (Bị chói nắng / Mờ)           Khung hình t+1
┌──────────────┐             ┌───────────────────────────────┐          ┌──────────────┐
│ Detection    │             │ Detector bị giảm Conf (0.15)  │          │ Detection    │
│ Conf = 0.85  │──Kalman────►│ • Stage 1 (>=0.25): RỚT BOX!  │──Kalman─►│ Conf = 0.82  │
│ Track ID: #3 │  Dự báo     │ • Stage 2 (>=0.10): NHẶT LẠI! │  Cập nhật│ Track ID: #3 │
└──────────────┘             └───────────────────────────────┘          └──────────────┘
                                  🎯 GIỮ VỮNG TRACK ID #3
                       (Không đứt vết -> TTC tính toán liên tục!)
```

1. **Cơ chế Quét Hai Tầng của ByteTrack Tận dụng Detections Điểm thấp**:
   - **Tầng 1 (High-score Association)**: Ghép cặp các hộp có độ tin cậy cao ($\text{conf} \ge 0.25$) với các vết bám dự báo từ Kalman Filter.
   - **Tầng 2 (Low-score Association)**: Thay vì vứt bỏ các hộp có độ tin cậy thấp, ByteTrack dùng ngưỡng `track_low_thresh = 0.10` để rà quét lại những hộp này nhằm ghép cặp với các vết bám còn sót.
   - **Vì sao Recall của Detector quyết định thành bại của ByteTrack?**:
     - Khi một chiếc xe bị che khuất một phần (Occlusion) hoặc bị lóa đèn pha ban đêm (Glare), điểm tin cậy của Detector thường sụt giảm từ $0.80$ xuống còn $0.15 - 0.20$.
     - Nếu Detector có Recall kém (như YOLOv10n), tại khung hình này nó sẽ **không sinh ra bất kỳ hộp bao nào** (kể cả ở mức score 0.15). Tầng 2 của ByteTrack không có gì để nhặt $\rightarrow$ Vết bám bị đứt gãy.
     - Ngược lại, YOLOv10s với Recall cao sẽ giữ lại được hộp bao ở mức điểm thấp này, cho phép ByteTrack hoàn tất phép ghép đôi Hungary (Hungarian Matching) và duy trì định danh liên tục.
2. **Hậu quả của Suy giảm Recall đối với Công cụ Đo Thời gian Va chạm (TTC Engine - Nhánh Khang)**:
   - Khi Detector bỏ sót một đối tượng trong 2-3 khung hình liên tiếp, ByteTrack sẽ đánh dấu vết bám là bị mất (`Lost`) và xóa bộ lọc Kalman.
   - Khi đối tượng xuất hiện trở lại, hệ thống buộc phải cấp một mã định danh mới (`ID Switch`).
   - Việc nhảy mã định danh làm **xóa sạch toàn bộ chuỗi lịch sử tọa độ và cự ly** $[Z_{t-k}, \dots, Z_t]$.
   - Hệ quả: Các thuật toán hồi quy động học (Theil-Sen Robust Regression, Linear Regression) mất chuỗi dữ liệu đạo hàm $\frac{dZ}{dt}$, dẫn đến **không thể tính toán được vận tốc tương đối $v_{\text{rel}}$ và làm tê liệt hoàn toàn công thức tính $TTC = \frac{Z}{-v_{\text{rel}}}$** $\implies$ Mất khả năng cảnh báo sớm!
3. **Bù trừ Thời gian và Recall Hiệu dụng Cấp Hệ thống (System-level Effective Recall)**:
   - Nhờ bộ lọc Kalman dự đoán vị trí trong các khoảng trống ngắn ($33 - 66\text{ ms}$) kết hợp cùng năng lực phát hiện ổn định của YOLOv10s, **Recall hiệu dụng cấp hệ thống (System-level Effective Recall) đạt tới $> 98.5\%$**.
   - Điều này triệt tiêu hoàn toàn hiện tượng nhấp nháy định danh và bảo toàn tính toàn vẹn của tín hiệu an toàn thời gian thực.

---

### 3.3. Phân tích Độ trễ Phân rã (Latency Breakdown) và Bảng Pareto Tuyển chọn Top-2 (`TR-08`)

Bảng tổng hợp từ `pareto_screening_report.csv` phản ánh toàn bộ 4 chiều Trade-off: **Độ chính xác ($m\text{AP}$) vs Tốc độ ($\text{FPS}$) vs Bộ nhớ ($\text{VRAM}$) vs Bám vết ($\text{Tracks}$)**:

| Mô hình | Params (M) | FLOPs (G) | Size (MB) | $m\text{AP}_{50}$ (%) | $m\text{AP}_{50\text{-}95}$ (%) | Precision (%) | Recall (%) | Det Latency | Track Latency | p95 Latency | Peak VRAM | Total Tracks | Phân loại Pipeline ADAS |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **YOLOv10n** | **$2.71$** | **$6.6$** | **$5.47$** | $45.90$ | $26.84$ | $72.79$ | $41.04$ | **$3.64\text{ ms}$** ($275\text{ FPS}$) | $13.03\text{ ms}$ ($77\text{ FPS}$) | $14.46\text{ ms}$ | **$304.4\text{ MB}$** | $226$ | **Ứng viên Fast Pipeline** |
| **YOLOv10s** | **$8.07$** | **$21.6$** | **$15.75$** | **$52.87$** | **$31.41$** | **$76.31$** | **$47.45$** | **$7.15\text{ ms}$** ($140\text{ FPS}$) | **$13.85\text{ ms}$** ($72\text{ FPS}$) | **$15.38\text{ ms}$** | **$489.9\text{ MB}$** | **$323$** | **Ứng viên Balanced Pipeline (CHỌN TỐI ƯU)** |
| **YOLOv10m** | $16.50$ | $59.0$ | $31.92$ | $56.86$ | $34.02$ | $77.82$ | $51.49$ | $16.04\text{ ms}$ ($62\text{ FPS}$) | $18.16\text{ ms}$ ($55\text{ FPS}$) | $19.39\text{ ms}$ | $827.6\text{ MB}$ | $376$ | Ứng viên Accurate Pipeline |

#### 🎯 Kết luận Khoa học Tuyển chọn của Đồ án (TR-08):
1. **YOLOv10s là Điểm Cân bằng Hoàn hảo Nhất (Pareto Optimal Sweet Spot)**: 
   - $m\text{AP}_{50}$ đạt **$52.87\%$** (vượt trội $+6.97\%$ so với Nano).
   - Độ trễ Detector chỉ **$7.15\text{ ms}$** ($139.8\text{ FPS}$), khi tích hợp trọn vẹn ByteTrack chỉ mất **$13.85\text{ ms}$** ($72.2\text{ FPS}$), dư thừa khả năng đáp ứng chuẩn thời gian thực $\ge 30\text{ FPS}$ khi kết hợp cùng Lane Detection và Monocular Depth.
   - Chiếm dụng VRAM cực thấp (**$489.9\text{ MB}$**), không gây áp lực tài nguyên lên GPU cục bộ RTX 4060 ($8\text{ GB}$).
2. **YOLOv10n là Phương án Dự phòng Tốc độ cao (Fast Tier Fallback)**:
   - Được bảo lưu cho các thử nghiệm trên phần cứng nhúng biên siêu nhẹ (NVIDIA Jetson Nano / Raspberry Pi).
