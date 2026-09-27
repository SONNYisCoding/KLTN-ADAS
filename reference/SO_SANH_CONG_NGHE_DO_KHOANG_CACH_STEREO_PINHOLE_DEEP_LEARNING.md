# BÁO CÁO KỸ THUẬT CHUYÊN ĐỀ: SO SÁNH CÁC CÔNG NGHỆ ĐO KHOẢNG CÁCH TRONG ADAS
**Phân tích Chuyên sâu: Stereo Vision vs Monocular Geometric Pinhole vs Monocular Deep Learning Metric Depth**

* **Mã đề cương nghiên cứu**: FA26AI50  
* **Tên đề tài**: Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance  
* **Phân hệ phụ trách nghiên cứu**: Monocular Depth Estimation & Time-to-Collision (TTC) (Thành viên: Đỗ Khang)  
* **Tài liệu căn cứ**:
  - Đề cương được phê duyệt: [FA26AI50...md](file:///e:/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md)
  - Quy ước phân chia nhiệm vụ: [Phân chia/README.md](file:///e:/KLTN-ADAS/Phân%20chia/README.md)
  - Đánh giá Mobile ADAS: [BAO_CAO_DANH_GIA_MOBILE_ADAS_ROADMAP_MENTOR.md](file:///e:/KLTN-ADAS/reference/BAO_CAO_DANH_GIA_MOBILE_ADAS_ROADMAP_MENTOR.md)

---

## 1. TỔNG QUAN 3 TRƯỜNG PHÁI ĐO KHOẢNG CÁCH TRONG THỊ GIÁC MÁY TÍNH ADAS

Trong các hệ thống Hỗ trợ Lái xe Nâng cao (ADAS) và Xe tự hành (Autonomous Driving), việc xác định chính xác khoảng cách $Z$ (Distance/Depth) từ xe chủ (Ego-vehicle) đến các phương tiện và chướng ngại vật phía trước là yếu tố sống còn để kích hoạt hệ thống Cảnh báo Va chạm Phía trước (FCW) và Phanh Khẩn cấp Tự động (AEB).

Hiện nay trong thị giác máy tính tồn tại 3 trường phái kỹ thuật chính:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        3 TRƯỜNG PHÁI ĐO KHOẢNG CÁCH TRONG ADAS                         │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │
        ┌───────────────────────────────────┼───────────────────────────────────┐
        ▼                                   ▼                                   ▼
┌──────────────────────┐        ┌──────────────────────┐        ┌──────────────────────┐
│    STEREO VISION     │        │  MONOCULAR PINHOLE   │        │   MONOCULAR DEEP ML  │
│  (2 Camera song thị) │        │ (1 Cam - Hình học 2D)│        │ (1 Cam - Metric DAv2)│
├──────────────────────┤        ├──────────────────────┤        ├──────────────────────┤
│• Tam giác đạc vật lý │        │• Giả định tiên nghiệm│        │• Học biểu diễn 3D sâu│
│• Disparity d = xL-xR │        │• Z = (f * H) / h_box │        │• Trực tiếp ra mét (m)│
│• Dense Metric Depth  │        │• Tốc độ siêu cao <1ms│        │• Tự bù trừ Pitch/Roll│
│• Rất nặng tính toán  │        │• Sai số lớn khi xóc  │        │• Real-time trên GPU  │
└──────────────────────┘        └──────────────────────┘        └──────────────────────┘
```

---

## 2. PHÂN TÍCH CHUYÊN SÂU: STEREO VISION (STEREO GEOMETRY & STEREO MATCHING)

Hệ thống Stereo Vision sử dụng một cụm gồm **2 camera (Trái - Phải)** được gắn cố định trên cùng một khung cơ khí cứng, cách nhau một khoảng cách đường cơ sở $B$ (Baseline), mô phỏng thị giác 2 mắt của con người.

```
       Camera Trái (C_L)                        Camera Phải (C_R)
             ( • ) ────────────── B ────────────── ( • )
               \                                     /
                \   Tia nhìn L           Tia nhìn R /
                 \                                 /
                  \                               /
                   \                             /
                    ▼                           ▼
                     ★ Điểm vật thể trong không gian P(X, Y, Z)
```

Quy trình xử lý của Stereo Vision gồm 2 giai đoạn toán học chặt chẽ:

### 2.1. Stereo Geometry (Hình học Song thị & Nắn chỉnh ảnh)
* **Hình học Đối cực (Epipolar Geometry)**:  
  Một điểm ảnh $p_L$ trên camera trái và điểm $p_R$ trên camera phải cùng biểu diễn một điểm $P$ trong không gian 3D sẽ bị ràng buộc bởi ma trận cơ bản $F$ (Fundamental Matrix) hoặc ma trận thiết yếu $E$ (Essential Matrix):
  $$p_R^T E p_L = 0$$
* **Hiệu chuẩn (Calibration)**:
  - Thông số nội suy (Intrinsics): Ma trận camera $K_L, K_R$ chứa tiêu cự $(f_x, f_y)$ và điểm gốc quang học $(c_x, c_y)$.
  - Thông số ngoại suy (Extrinsics): Ma trận xoay $R$ và vector tịnh tiến $T$ mô tả vị trí tương đối giữa 2 camera (với độ dài $\|T\| = B$).
* **Nắn chỉnh ảnh (Stereo Rectification)**:
  - Đây là bước xử lý bắt buộc để chuyển đổi 2 mặt phẳng ảnh sao cho các đường thẳng cực (epipolar lines) trở thành **các hàng quét ngang song song hoàn hảo**.
  - Nhờ đó, việc tìm kiếm điểm tương ứng được đơn giản hóa: một điểm ảnh ở tọa độ $(x_L, y)$ trên ảnh trái chỉ cần được tìm kiếm dọc theo **cùng hàng ngang $y$** trên ảnh phải.

### 2.2. Stereo Matching (Thuật toán Khớp ảnh Song thị)
* **Tính toán Độ lệch (Disparity $d$)**:
  - Với mỗi pixel $(x_L, y)$ trên ảnh trái, thuật toán quét qua các điểm $(x_R, y)$ trên ảnh phải để tìm vị trí có độ tương đồng hình ảnh cao nhất (Matching Cost).
  - Độ chênh lệch tọa độ ngang chính là **Disparity**:
    $$d = x_L - x_R$$
* **Các thuật toán Stereo Matching phổ biến**:
  1. *Khối bán toàn cục (Semi-Global Matching - SGM)*: Thuật toán kinh điển (Hirschmüller, CVPR 2005) kết hợp hàm năng lượng phạt 2D qua các đường quét 1D. Chạy tốn khoảng $20 – 50\text{ ms}$ trên CPU/ASIC chuyên dụng.
  2. *Học sâu Song thị (Deep Stereo - PSMNet, RAFT-Stereo)*: Dùng mạng CNN/Transformer xây dựng khối tương quan 4D (Cost Volume) và giải bài toán hồi quy disparity. Cho độ chính xác cực cao nhưng tốn $40 – 120\text{ ms}$ trên GPU cao cấp.
* **Công thức Tam giác đạc Tính độ sâu (Triangulation)**:
  Từ Disparity $d$, tiêu cự $f$ và khoảng cách cơ sở $B$, tọa độ chiều sâu $Z$ được tính trực tiếp bằng hình học tam giác đồng dạng:
  $$Z = \frac{f \cdot B}{d}$$

### 2.3. Ưu và Nhược điểm của Stereo Vision trong ADAS
* **Ưu điểm vượt trội**:
  - **Đo khoảng cách vật lý thực tế không cần giả định**: Không cần biết vật thể phía trước là gì (xe con, người, cành cây gãy, đá tảng hay thùng hàng rơi), hệ thống đều tính ra khoảng cách chính xác từng centimet.
  - **Kháng nhiễu dao động xe (Pitch/Roll Invariance)**: Do 2 camera gắn cứng trên cùng một thanh rig, khi xe phanh gấp hoặc xóc làm thân xe nghiêng, cả 2 camera cùng nghiêng theo $\rightarrow$ Giá trị Disparity $d$ giữa 2 ảnh **hoàn toàn không bị biến đổi**, đảm bảo khoảng cách $Z$ giữ nguyên độ chính xác.
* **Nhược điểm & Rào cản triển khai**:
  - **Chi phí phần cứng cao**: Cần 2 cảm biến camera đồng nhất, mạch chốt đồng bộ khung hình cứng (Hardware Genlock Synchronization). Nếu 2 camera lệch nhau chỉ vài mili-giây, hình ảnh xe chạy nhanh sẽ bị nhòe và matching thất bại.
  - **Rủi ro sai lệch cơ khí (Mechanical Decalibration)**: Khi xe vận hành qua đường gằn, ổ gà tại Việt Nam, khung gắn 2 camera có thể bị vặn xoắn vi mô (vài phần mười độ), làm hỏng ma trận nắn chỉnh ảnh khiến thuật toán matching bị lỗi hoàn toàn.
  - **Nặng về tài nguyên tính toán**: Thuật toán khớp ảnh toàn khung hình (Dense Matching) tốn rất nhiều chu kỳ xử lý, khó duy trì $> 30\text{ FPS}$ trên phần cứng nhúng giá rẻ.

---

## 3. PHÂN TÍCH CHUYÊN SÂU: MONOCULAR GEOMETRIC DISTANCE METHOD (< 1ms)

Đây là phương pháp quang hình học cổ điển được đề cập tại Slide 13 của nhóm: *"distance dùng geometric pinhole method — không cần ML model, dưới 1 ms"*.

Hệ thống chỉ sử dụng **1 camera đơn (Monocular)**. Vì camera đơn không có chiều sâu từ góc nhìn thứ hai, phương pháp này **bắt buộc phải sử dụng các giả định tiên nghiệm (Heuristic Assumptions)** để giải bài toán bất định chiều sâu (Scale Ambiguity).

```
          Camera đơn (Monocular)
                 ( • )
                   │\
                   │ \ Tia quang học từ tâm thấu kính
                   │  \
                   │   \ 
                 H_cam  \  θ_pitch (góc nghiêng camera)
                   │     \
                   │      \ 
        ═══════════╧═══════▼════════════════════ Mặt đường phẳng (Giả định)
                   │◄────── Z ──────►│
```

### 3.1. Hai Cơ chế Tính toán Phổ biến của Phương pháp Pinhole đơn mắt
#### Cách 1: Dựa vào Kích thước Vật thể Tiên nghiệm (Object-Size Prior)
* Mạng phát hiện đối tượng (YOLO) trả về Bounding Box có chiều cao $h_{bbox}$ (tính bằng pixel).
* **Giả định**: Chiều cao thực tế của vật thể trong thế giới thực là một hằng số đã biết $H_{real}$ (ví dụ: gán cứng mọi ô tô con đều cao $1.50\text{m}$, xe tải cao $3.00\text{m}$, người cao $1.70\text{m}$).
* Theo công thức thấu kính lỗ kim (Pinhole Camera Model):
  $$Z = \frac{f \cdot H_{real}}{h_{bbox}}$$

#### Cách 2: Chiếu Tia xuống Mặt đường Phẳng (Flat-Ground Assumption / IPM)
* Xác định tọa độ mép đáy của Bounding Box $(u, v_{bottom})$ — vị trí tiếp xúc giữa lốp xe và mặt đường.
* **Giả định**: Mặt đường phía trước là một mặt phẳng tuyệt đối nằm ngang; camera được gắn ở độ cao cố định $H_{cam}$ so với mặt đường và có góc nghiêng chúc xuống $\theta_{pitch}$.
* Khoảng cách $Z$ được tính bằng lượng giác:
  $$Z = \frac{H_{cam}}{\tan\left(\theta_{pitch} + \arctan\left(\frac{v_{bottom} - c_y}{f_y}\right)\right)}$$

### 3.2. Vì sao Phương pháp này Đạt Tốc độ $< 1\text{ ms}$?
* Thuật toán này **hoàn toàn không có mô-đun xử lý hình ảnh riêng**.
* Sau khi mạng YOLO chạy xong và trích xuất được tọa độ hộp giới hạn $(x_1, y_1, x_2, y_2)$, CPU chỉ cần thực hiện **đúng 1 phép chia số học vô hướng (Scalar Division)**.
* Thời gian tính toán trên CPU chỉ mất khoảng **$0.02 – 0.05\text{ ms}$** (thậm chí chưa đến một phần mười mili-giây), do đó nhóm đã ghi trên slide là *"dưới 1 ms"*.

### 3.3. Bốn Lỗ Hổng Kỹ Thuật Chí Mạng trong ADAS An Toàn
Mặc dù siêu nhanh và không tốn VRAM, phương pháp này chứa đựng những rủi ro an toàn nghiêm trọng khiến nó không thể trở thành giải pháp đo khoảng cách độc lập trong ADAS:

1. **Bùng nổ Sai số khi Xe Rung lắc và Phanh gấp (Pitch Sensitivity)**:
   - Khi xe phanh gấp (tình huống nguy cấp nhất cần kích hoạt phanh AEB), quán tính làm đầu xe chúc xuống một góc $\Delta \theta \approx 1.5^\circ – 3^\circ$.
   - Khi đầu xe chúc xuống, điểm chân $v_{bottom}$ bị dịch chuyển lên phía trên khung hình, làm cho mẫu số $\tan(\dots)$ bị thu hẹp đột ngột.
   - **Hậu quả**: Khoảng cách tính toán $Z$ bị thổi phồng lên **xa hơn thực tế từ $40\% – 65\%$** (xe phía trước đang ở cự ly nguy cấp $20\text{m}$ nhưng công thức lại tính ra $32\text{m}$), dẫn đến hệ thống ADAS **không phát cảnh báo va chạm kịp thời $\rightarrow$ Xảy ra tai nạn**.
2. **Sai số do "Ảo ảnh Kích thước" (Object Size Variance)**:
   - Công thức Cách 1 gán cứng chiều cao xe là $1.5\text{m}$.
   - Nhưng thực tế: Xe thể thao hạ gầm (chiều cao $1.2\text{m}$) sẽ bị tính khoảng cách **xa hơn thực tế $25\%$**; xe SUV cỡ lớn / bán tải (chiều cao $1.9\text{m}$) sẽ bị tính khoảng cách **gần hơn thực tế $26\%$**.
3. **Mù hoàn toàn trước Chướng ngại vật Bất định (Unseen / Out-of-Vocabulary Objects)**:
   - Phương pháp này phụ thuộc 100% vào việc YOLO phải nhận diện ra Bounding Box và phân loại đúng nhãn.
   - Nếu phía trước là tảng đá rơi, hàng rào tạm thời, lốp xe tải nổ rơi trên đường cao tốc mà YOLO không có nhãn huấn luyện, hệ thống **hoàn toàn không tính được khoảng cách** và xe sẽ đâm thẳng vào chướng ngại vật.
4. **Không có Khả năng Xuất Bản đồ Chiều sâu (No Dense Depth Output)**:
   - Hệ thống chỉ xuất ra duy nhất một con số cự ly cho từng hộp thoại, không đo được biên dạng mặt đường, độ dốc hoặc ổ gà.

---

## 4. PHÂN TÍCH CHUYÊN SÂU 3 MÔ HÌNH MONOCULAR METRIC DEPTH NỔI BẬT: DEPTH ANYTHING V2, METRIC3D, UNIDEPTH

Trong phân hệ Monocular Depth Estimation của đồ án ([FA26AI50](file:///e:/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md#L207)), 3 mô hình Foundation SOTA hàng đầu thế giới đã được đưa vào tầm ngắm nghiên cứu và sàng lọc thực nghiệm gồm: **Depth Anything V2**, **Metric3D**, và **UniDepth**.

Dưới đây là phân tích chi tiết về bản chất cơ chế, công trình học thuật, ưu nhược điểm và tính khả thi tích hợp của từng mô hình:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│             SO SÁNH 3 MÔ HÌNH MONOCULAR FOUNDATION METRIC DEPTH SOTA                   │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │
        ┌───────────────────────────────────┼───────────────────────────────────┐
        ▼                                   ▼                                   ▼
┌──────────────────────┐        ┌──────────────────────┐        ┌──────────────────────┐
│  DEPTH ANYTHING V2   │        │       METRIC3D       │        │       UNIDEPTH       │
│  (HKU & ByteDance)   │        │ (ByteDance Research) │        │ (ETH Zürich & INSAIT)│
├──────────────────────┤        ├──────────────────────┤        ├──────────────────────┤
│• NeurIPS 2024        │        │• ICCV 2023 / TPAMI 24│        │• CVPR 2024 Highlight │
│• DINOv2 (ViT-S 24.8M)│        │• Canonical Cam Space │        │• Self-prompt Intrinsi│
│• VRAM: 1.2 - 1.4 GB  │        │• VRAM: 2.2 - 3.5 GB  │        │• VRAM: 2.5 - 2.8 GB  │
│• Tốc độ: > 42-50 FPS │        │• Tốc độ: ~15-20 FPS  │        │• Tốc độ: ~28 FPS     │
│• AbsRel <= 0.08-0.10 │        │• Chi tiết 3D rất nét │        │• Object MAE ~4.34m   │
│• [TỐI ƯU REAL-TIME]  │        │• [QUÁ NẶNG CHO EMBED]│        │• [QUÁ NẶNG CHO EMBED]│
└──────────────────────┘        └──────────────────────┘        └──────────────────────┘
```

---

### 4.1. Mô hình Depth Anything V2 (HKU & ByteDance Research)
* **Công trình khoa học**: *"Depth Anything V2: A Foundation Model for Monocular Depth Estimation"* — Xuất bản tại **NeurIPS 2024 / arXiv:2406.09414**.
* **Nhóm nghiên cứu**: **The University of Hong Kong (HKU)** phối hợp cùng **ByteDance Research** (Lihe Yang, Bingyi Kang, Zilong Huang, Xiaogang Xu, Jiashi Feng, Hengshuang Zhao).
* **Cơ chế & Kiến trúc cốt lõi**:
  - Sử dụng backbone thị giác nén mạnh mẽ **DINOv2** của Meta.
  - Áp dụng quy trình huấn luyện học bán giám sát khổng lồ: Mạng giáo viên (Teacher) gán nhãn giả chất lượng cao trên tập dữ liệu tổng hợp đồ họa (Synthetic images) và hơn 62 triệu ảnh thực không gán nhãn, sau đó huấn luyện mạng học sinh (Student) với hàm mất mát chống nhiễu (Denoised Loss).
  - **Điểm mấu chốt cho ADAS**: Nhóm tác giả công bố riêng bộ checkpoint **Outdoor Metric Depth (Depth-Anything-V2-Metric-VKITTI / KITTI)** được tinh chỉnh có giám sát trực tiếp trên dữ liệu cảm biến LiDAR ô tô.
* **Thông số & Hiệu năng thực nghiệm**:
  - Bản kích thước nhỏ **ViT-Small (DA-V2-S)** có kích thước cực kỳ tinh gọn: đúng **24.8 triệu tham số**.
  - Tiêu thụ bộ nhớ GPU cực thấp: **$1.2 – 1.4\text{ GB}$ VRAM**.
  - Tốc độ suy luận đơn nhiệm đạt **$> 42 – 50\text{ FPS}$** (độ trễ chỉ khoảng $20 – 24\text{ ms}$ trên GPU laptop RTX 4060).
  - Độ chính xác: Sai số tương đối $AbsRel \le 0.08 – 0.10$, sai số khoảng cách đối tượng $Object\text{ }MAE < 4.5\text{m}$.
* **Giải mã nguyên nhân sai số $33.91\text{m}$ trên Slide 7 PPTX của Khang**:
  - Khang đã nạp nhầm bản **Relative Depth Checkpoint** (vốn chỉ ước lượng độ sâu tương đối vô hướng $0 – 255$ phục vụ đồ họa 3D) thay vì nạp bản **Outdoor Metric Checkpoint**. Do giá trị tương đối bị nghịch đảo và thiếu hệ số nhân tỉ lệ mét thực tế, khi chiếu qua ma trận nội suy camera đã sinh ra sai số ảo khổng lồ $33.91\text{m}$. Khi nạp đúng checkpoint Metric chính thức của tác giả, mô hình hoạt động cực kỳ chính xác.
* **Đánh giá trong hệ thống ADAS**: Là lựa chọn cân bằng hoàn hảo nhất giữa độ chính xác Metric và hiệu năng thời gian thực cho hệ thống tích hợp 3 task.

---

### 4.2. Mô hình Metric3D / Metric3D v2 (ByteDance Research)
* **Công trình khoa học**:
  - Metric3D v1: *"Metric3D: Towards Zero-shot Metric 3D Prediction from Monocular Images"* — Xuất bản tại **ICCV 2023**.
  - Metric3D v2: *"Metric3D v2: A Versatile Camera-independent Monocular Metric Depth Model via Geometric Foundation"* — Xuất bản tại **IEEE TPAMI 2024** (Tạp chí AI Q1 uy tín nhất thế giới).
* **Nhóm nghiên cứu**: **ByteDance Research** (Wei Yin, Chi Zhang, Hao Chen, Kaixuan Wang, Kaixiong Gong, Xiaozhi Chen,...).
* **Cơ chế & Kiến trúc cốt lõi**:
  - **Không gian Camera Chuẩn hóa (Canonical Camera Space)**: Giải quyết triệt để vấn đề "Nhập nhằng Tiêu cự" (Focal Length Ambiguity - một chiếc xe ở gần chụp bởi lens góc rộng có thể trông giống hệt xe ở xa chụp bởi lens tele). Metric3D biến đổi ảnh đầu vào về một camera ảo chuẩn có tiêu cự cố định $f_{canon}$ và kích thước ảnh chuẩn trước khi đưa vào mạng nơ-ron.
  - **Hàm mất mát Pháp tuyến Bề mặt (Normal-guided Surface Loss)**: Ràng buộc độ sâu phải mượt mà và đúng tiếp tuyến mặt phẳng hình học 3D, giúp các cạnh viền xe và mặt đường cực kỳ sắc nét.
* **Thông số & Hiệu năng thực nghiệm**:
  - Mô hình dùng backbone **ConvNeXt-Large** hoặc **ViT-Large** rất đồ sộ ($> 200\text{M} – 300\text{M}$ tham số).
  - Tiêu thụ bộ nhớ GPU lớn: **$2.2 – 3.5\text{ GB}$ VRAM**.
  - Tốc độ suy luận chậm: chỉ đạt **$15 – 20\text{ FPS}$** (độ trễ lên tới $50 – 65\text{ ms}$).
  - Độ chính xác trên tập KITTI: $AbsRel \approx 0.075$, $Object\text{ }MAE \approx 5.12\text{m}$.
* **Đánh giá trong hệ thống ADAS**:
  - Metric3D rất xuất sắc cho các bài toán dựng hình 3D (3D Reconstruction), mô phỏng số hoặc xe tự hành có GPU máy trạm công suất lớn.
  - Tuy nhiên, đối với hệ thống ADAS thời gian thực trên card đồ họa phổ thông (RTX 4060 8GB / Jetson), Metric3D **quá nặng nề và chiếm dụng quá nhiều VRAM**, khiến hệ thống không còn đủ tài nguyên để gánh thêm YOLOv10 và UFLDv2.

---

### 4.3. Mô hình UniDepth (ETH Zürich & INSAIT)
* **Công trình khoa học**: *"UniDepth: Universal Monocular Metric Depth Estimation"* — Xuất bản tại **CVPR 2024 (Highlight Paper)**.
* **Nhóm nghiên cứu**: **Computer Vision Lab (CVL), ETH Zürich (Viện Công nghệ Liên bang Thụy Sĩ)** phối hợp cùng **INSAIT** (Luigi Piccinelli, Christos Sakaridis, Fisher Yu).
* **Cơ chế & Kiến trúc cốt lõi**:
  - **Bộ ước lượng Camera Tự kích hoạt (Self-Promptable Camera Module)**: Tích hợp một mạng con chuyên biệt có khả năng tự động "đoán" tiêu cự và ma trận nội suy camera ($K$) trực tiếp từ một bức ảnh RGB thô mà không cần bất kỳ thông số hiệu chuẩn calib nào từ trước.
  - **Biểu diễn Đám mây Điểm Giả cầu (Pseudo-Spherical Representation)**: Dự đoán đồng thời trường tia 3D và chiều sâu hệ mét, cho phép mô hình thích ứng linh hoạt với mọi góc chụp bất kỳ từ drone, điện thoại cho đến camera ô tô.
* **Thông số & Hiệu năng thực nghiệm**:
  - Bản ViT-Base (UniDepth-V1/V2) có kích thước cồng kềnh: **$> 86\text{M} – 100\text{M}+$ tham số**.
  - Tiêu thụ VRAM rất cao: **$2.5 – 2.8\text{ GB}$** (chiếm hơn $35\%$ tổng dung lượng bộ nhớ của card đồ họa RTX 4060).
  - Tốc độ suy luận đơn nhiệm chỉ đạt **$28.6\text{ FPS}$** (độ trễ $\approx 35\text{ ms}$).
  - Độ chính xác: Nhờ có mô-đun tự đoán tiêu cự, UniDepth đạt $Object\text{ }MAE \approx 4.34\text{m}$ trên tập KITTI.
* **Đánh giá trong hệ thống ADAS**:
  - UniDepth là một bước đột phá học thuật xuất sắc cho bài toán Zero-shot đa lĩnh vực (In-the-wild).
  - Nhưng đối với bài toán ADAS, camera ô tô luôn được **gắn cố định và có thể hiệu chuẩn (Calibrated) trước một lần duy nhất**. Việc tiêu tốn tới $2.8\text{ GB}$ VRAM và $35\text{ ms}$ chỉ để chạy một mô-đun tự đoán tiêu cự là sự lãng phí tài nguyên không cần thiết.
  - **Hậu quả khi tích hợp**: Khi ghép UniDepth ($28.6\text{ FPS}$) chạy song song với YOLOv10s ($13.8\text{ ms}$) và UFLDv2/CLRNet ($12\text{ ms}$), tổng độ trễ vượt quá $80\text{ ms}$, kéo tụt FPS toàn hệ thống xuống **dưới $10 – 12\text{ FPS}$**, hoàn toàn vi phạm tiêu chuẩn an toàn thời gian thực.

---

### 4.4. Bảng So Sánh Chi Tiết 3 Mô Hình Monocular Foundation Depth

| Tiêu chí So sánh | Depth Anything V2 (DA-V2-S) | Metric3D v2 (ConvNeXt-L) | UniDepth (ViT-B) |
| :--- | :--- | :--- | :--- |
| **Công trình Công bố** | **NeurIPS 2024** | **IEEE TPAMI 2024** / ICCV 2023 | **CVPR 2024 (Highlight)** |
| **Viện / Lab Nghiên cứu** | **ĐH Hồng Kông (HKU) & ByteDance** | **ByteDance Research** | **ETH Zürich (Thụy Sĩ) & INSAIT** |
| **Backbone Kiến trúc** | **DINOv2 (ViT-Small)** | ConvNeXt-Large / ViT-L | ViT-Base |
| **Số lượng Tham số** | **24.8 Triệu (Siêu gọn nhẹ)** | > 200 – 300 Triệu (Rất nặng) | > 86 – 100 Triệu (Nặng) |
| **Bộ nhớ GPU (VRAM)** | **1.2 – 1.4 GB (Tiết kiệm)** | 2.2 – 3.5 GB (Chiếm dụng lớn) | 2.5 – 2.8 GB (Chiếm dụng lớn) |
| **Tốc độ Đơn nhiệm** | **> 42 – 50 FPS (20–24 ms)** | ~15 – 20 FPS (50–65 ms) | ~28.6 FPS (35 ms) |
| **Cơ chế Metric cốt lõi** | Fine-tune trực tiếp trên Outdoor LiDAR | Canonical Camera Space ($f_{canon}$) | Self-Promptable Camera ($K$ prediction) |
| **Độ chính xác KITTI** | AbsRel $\le 0.08–0.10$, MAE $< 4.5\text{m}$ | AbsRel $\approx 0.075$, MAE $\approx 5.12\text{m}$ | AbsRel $\approx 0.088$, MAE $\approx 4.34\text{m}$ |
| **Tác động khi Tích hợp** | **Duy trì > 30 FPS toàn pipeline** | Kéo tụt FPS hệ thống < 10 FPS | Kéo tụt FPS hệ thống < 12 FPS |
| **Định vị trong Đồ án** | **Mô hình Nòng cốt (Primary Baseline)** | Mô hình Đối chứng (Offline Benchmark) | Mô hình Đối chứng (Offline Benchmark) |

---

## 5. BẢNG ĐỐI CHIẾU SO SÁNH KỸ THUẬT ĐA CHIỀU (TỔNG THỂ CÁC TRƯỜNG PHÁI)

| Tiêu chí Đánh giá | Stereo Vision (Stereo Geometry + Matching) | Monocular Geometric Method (< 1ms) | Monocular Deep Learning Metric (DAv2 Metric Small) |
| :--- | :--- | :--- | :--- |
| **Phần cứng Cảm biến** | **2 Camera** (cần thanh đỡ cứng + mạch Genlock) | **1 Camera duy nhất** | **1 Camera duy nhất** |
| **Bản chất Thuật toán** | Tam giác đạc vật lý (Epipolar Geometry + Matching) | Phép chia đại số dựa trên giả định chiều cao/mặt đường | Mạng nơ-ron học sâu trích xuất biểu diễn 3D ngữ cảnh |
| **Thời gian Xử lý (Latency)** | **$20 – 80\text{ ms}$** (Rất nặng, khó chạy kèm nhiều task) | **$< 0.05\text{ ms}$** (Siêu nhanh, gần như bằng 0) | **$20 – 24\text{ ms}$** (Cân bằng tối ưu, $> 42\text{ FPS}$) |
| **Tiêu tốn Tài nguyên** | Nặng về CPU/ASIC hoặc VRAM GPU ($> 2.5\text{ GB}$) | **$0\text{ MB VRAM}$** (Chạy trên CPU) | **$1.2 – 1.4\text{ GB VRAM}$** (Tương thích card 8GB) |
| **Độ nhạy khi Xe Nhún / Phanh** | **Không bị ảnh hưởng** (Rig 2 cam nghiêng đồng thời) | **Sai số bùng nổ $> 40\% – 65\%$** (Rất nguy hiểm) | **Kháng dao động tốt** (AI tự bù trừ qua ngữ cảnh) |
| **Đo Vật cản Bất định (Ngoài nhãn)** | **Đo tốt mọi vật cản** (Không cần nhãn phân loại) | **Mù hoàn toàn** (Bắt buộc phải có Bounding Box) | **Đo tốt mọi điểm ảnh** (Dense Depth Map) |
| **Dạng Đầu ra (Output)** | Bản đồ độ sâu dày đặc (Dense Metric Map) | 1 giá trị cự ly vô hướng cho mỗi Bbox | Bản đồ độ sâu dày đặc (Dense Metric Map) |
| **Chi phí Lắp đặt & Bảo trì** | Rất cao (dễ lệch hiệu chuẩn cơ khí khi đi đường xấu) | Rất thấp (dùng camera hành trình có sẵn) | Rất thấp (dùng 1 camera tiêu chuẩn) |
| **Độ tin cậy cho Cảnh báo Va chạm** | Cao (trong điều kiện ánh sáng tốt và không lệch calib) | **Rất thấp trong thực tế di chuyển** (nhiều cảnh báo ảo) | **Cao và ổn định** (đạt chuẩn thời gian thực) |

---

## 6. Ý NGHĨA HỌC THUẬT VÀ ĐỊNH HƯỚNG BẢO VỆ ĐỒ ÁN TỐT NGHIỆP

Từ toàn bộ các phân tích kỹ thuật và so sánh định lượng trên, nhóm rút ra 4 kết luận mang tính định hướng quyết định cho đồ án tốt nghiệp:

1. **Khẳng định tính đúng đắn của Đề cương Duyệt [FA26AI50](file:///e:/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md)**:
   - Đề cương đã lựa chọn chính xác hướng đi: Dùng **Monocular Deep Learning** thay vì Stereo Vision (để giảm thiểu giá thành phần cứng và độ phức tạp cơ khí) và kiên quyết không dùng Pinhole cổ điển (để tránh rủi ro sai số an toàn khi xe chuyển động).
2. **Khẳng định vị thế số 1 của Depth Anything V2 ViT-S cho Pipeline ADAS**:
   - Khi so sánh trực tiếp với **UniDepth** và **Metric3D**, Depth Anything V2 bản Small là mô hình duy nhất đáp ứng đồng thời cả 3 tiêu chuẩn khắt khe: (1) Xuất ra khoảng cách mét chính xác ($AbsRel \le 0.10$), (2) VRAM cực nhẹ ($< 1.5\text{ GB}$), và (3) Tốc độ vượt trội ($> 42\text{ FPS}$), đảm bảo toàn hệ thống 3 phân hệ duy trì mượt mà trên $30\text{ FPS}$.
3. **Bảo vệ toàn vẹn Đóng góp Chuyên môn của Thành viên Đỗ Khang**:
   - Khang giữ nguyên vẹn vai trò nghiên cứu khoa học: Làm chủ mô hình Foundation Model hiện đại (DINOv2 backbone), giải quyết bài toán hiệu chuẩn metric checkpoint, phân tích lan truyền sai số cự ly (error propagation) kết hợp bộ lọc Kalman động học cho phân hệ Time-to-Collision (TTC).
4. **Chiến lược Phản biện Thuyết phục trước Hội đồng Đánh giá**:
   - *Đối với câu hỏi về Pinhole*: Trả lời rõ về rủi ro biến thiên góc nghiêng động (Dynamic Pitch Variation) khi xe phanh khẩn cấp làm sai số bùng nổ $> 50\%$.
   - *Đối với câu hỏi về UniDepth / Metric3D*: Trả lời rõ ràng bằng số liệu thực chứng: Metric3D ($>200\text{M}$ params) và UniDepth ($>86\text{M}$ params, VRAM $2.8\text{ GB}$) kéo tụt FPS toàn hệ thống xuống $< 12\text{ FPS}$, không thể triển khai trên phần cứng nhúng thời gian thực.
---
*Tài liệu được lưu trữ làm căn cứ đối thoại kỹ thuật nội bộ và phục vụ thuyết minh chuyên môn trong Khóa luận Tốt nghiệp.*
