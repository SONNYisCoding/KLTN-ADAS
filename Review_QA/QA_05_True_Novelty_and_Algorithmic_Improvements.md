# Q&A 05 — Tính Mới Thực Sự Của Đồ Án Và Các Cải Tiến Thuật Toán (Không Chỉ Là Ghép Model Có Sẵn)

> **Ngữ cảnh tài liệu**: Tổng hợp câu hỏi phản biện trọng tâm và lời giải đáp trung thực cho buổi bảo vệ đồ án **Only-Vision Real-Time ADAS** (`/KLTN-ADAS/`), tổng hợp đầy đủ cả nhánh chính **Smart Phone HTP / PC (`FA26AI50_GFA26AI09`, `Section III.5`, `Section VII.2`, `Slide 17`)** và nhánh mở rộng **Edge-GPU (`Appendix F / KLTN-FA26AI50-ADAS`)**.

---

## Câu Hỏi

> **"Tính mới thực sự của đồ án này là gì? (Vì việc dùng YOLO để phát hiện vật thể và UFLD để phát hiện làn đường đã rất phổ biến. Việc kết hợp chúng trên điện thoại cũng đã có nhiều nghiên cứu). Nhóm có cải tiến thuật toán nào không, hay chỉ là kết hợp các model có sẵn?"**

> **Slide Chiếu Minh Họa Khi Trả Lời (`FA26AI50 GFA26AI09 Presentation`, 64 slides)**:
> - **Chiếu chính (bật ngay)**: **Slide 10** (*Scope and Contributions C1–C5*), **Slide 17** (*Coverage: Modules and Evaluation — 2 cột cuối*), **Slide 23** (*Lane Student*) & **Slide 37** (*Lane Model on NPU*), **Slide 27–29** (*EKF-h, geo_hold, Map Gate S12*).
> - **Chiếu phụ (nếu hỏi sâu)**: **Slide 49** (*RQ1: 43 Candidate Fixes*), **Slide 50** (*Map Gate S12*), **Slide 54 & Slide 55** (*RQ3: Same-Protocol Comparison*).

---

## Nội Dung Trả Lời Trung Thực & Thuyết Phục

### 1. Thừa nhận thẳng thắn ranh giới nghiên cứu (Không phóng đại)

Trước hết, nhóm **khẳng định trung thực**: nhóm **không** tự phát minh một kiến trúc backbone mạng nơ-ron hoàn toàn mới để thay thế `YOLO` hay `UFLDv2`. Ngay trong `Section III.5` và `Slide 17` của báo cáo chính, nhóm đã nêu rất rõ:
> *"Số lượng module không phải điểm tạo nên sự khác biệt của đồ án (các hệ thống mã nguồn mở như `openpilot` hay `Lyne-ADAS` cũng đã phủ đủ chuỗi). Điểm mới thực sự nằm ở **bằng chứng thực nghiệm khoa học dài hạn trên điện thoại tầm trung / đường thực tế Việt Nam** và **các cải tiến thuật toán ở tầng chưng cất, ước lượng động học, hợp nhất hình học và kiểm soát báo động giả**."*

---

### 2. Tính mới thực sự của đồ án nằm ở đâu?

#### 2.1. Tính mới ở nhánh chính Smart Phone HTP / PC (`FA26AI50_GFA26AI09` — 5 đóng góp `C1–C5`, `Section VII.2`, `Slide 10 & Slide 17`)
Các nghiên cứu ghép `YOLO + UFLD` trước đây thường chỉ dừng ở mức đo `mAP` / `F1` từng phân hệ rời rạc hoặc thử trên clip rất ngắn (công trình gần nhất là `Lim et al. 2021` chỉ thử trên **1 đoạn clip `11` giây** và không báo số ca bỏ sót). Đồ án lấp khoảng trống đó bằng 5 đóng góp thực chất:
1. **`C1` — Triển khai & đo đạc dài hạn trên điện thoại tầm trung thật (`Samsung Galaxy A73`)**: Chia tải song song giữa **GPU (`YOLO11n` `TFLite FP16`)** và **Hexagon HTP NPU (`UFLDv2` `QDQ 16/8-bit`)**, đo liên tục trên **`4.31 giờ`** giao thông hỗn hợp TP.HCM và chạy kiểm định độ bền nhiệt `1,200 s` (cả chế độ máy nguội `cool` đạt `>= 10 Hz` lẫn máy nóng giảm xung `hot`).
2. **`C2` — Phân tích nguyên nhân gốc báo động giả & sổ đăng ký `79` phiên bản (`43` bộ lọc cảnh báo)**: Chứng minh định lượng rằng nguồn báo động giả chủ yếu là xe đi ngược chiều hoặc xe làn kế cận lọt vào hành lang ego, đồng thời công bố minh bạch cả các thử nghiệm thất bại (`T3`, `bt_k`, `ETTC`, `CAMP`) — tránh thiên kiến chỉ báo cáo kết quả đẹp.
3. **`C3` — Một kết quả dương tính mới dưới dạng giả thuyết có kiểm chứng (`Map Gate S12`)**: Giảm báo động giả xe ngược chiều trên đường có dải phân cách (`+6` điểm leave-one-segment-out, **`0/87`** ca cảnh báo thật bị mất trên `A73`), kèm đánh giá trung thực rằng cần thêm chuyến chạy độc lập mới.
4. **`C4` — Đối chứng 6 hệ thống mã nguồn mở trên cùng 1 giao thức (`Tier A / Tier B`)**: Đặt `openpilot`, `flowpilot`, `Vehicle-CV-ADAS`, `Lyne-ADAS`, `open-adas` và `self-driving-ish` lên cùng thước đo trên `A73`, `KITTI`, `comma2k19` và `CARLA`.
5. **`C5` — Bóc tách định lượng nguyên nhân cảnh báo trễ bằng `Oracle Ladder` (`CARLA`)**: Chứng minh rằng độ trễ cảnh báo chủ yếu đến từ **ngưỡng thiết kế (`d_rule = 1.4 s`)** nhằm kìm báo động giả chứ không chỉ do lỗi nhận diện (`d_perc = 0.6 s` chung / `0.0 s` với ô tô).

#### 2.2. Tính mới ở nhánh mở rộng Edge-GPU (`Appendix F / KLTN-FA26AI50-ADAS`)
Chứng minh định lượng rằng **Kiến trúc Tách rời Hiệp đồng `1 -> 3 -> 2 -> 4`** (kết hợp `YOLOv10s` NMS-Free + `UFLDv2-R18` + `Depth Anything V2 Metric ViT-S` + `ClothoidDepthVOEngine v5.1`) vẫn chạy thời gian thực **`25.98 ms` (`38.50 FPS`, `P95 = 29.52 ms`, `1.70 GB VRAM`)** trên 100% 21 chuỗi (`8,008` khung hình) `KITTI Tracking`, triệt tiêu **`98.73%` báo động giả làn kế cận (`2,905 -> 37`)** và vượt qua **`11/11` cổng kiểm định tính liên tục động học theo thời gian (`ALL_PASS`)**.

---

### 3. Nhóm CÓ cải tiến thuật toán cụ thể nào không (ngoài việc ghép model có sẵn)?

**Có.** Nếu chỉ ghép thô các model có sẵn lại với nhau, hệ thống ban đầu (`NAIVE` / `Baseline`) có sai số `TTC MAE = 37.23 s`, `FCW F1 = 0.12`, chạy `< 3 FPS` trên điện thoại (`CLRNet ~400 ms`) và phát dày đặc báo động giả. Nhóm đã trực tiếp thiết kế và cải tiến **hai nhóm thuật toán cốt lõi**:

#### 3.1. Các cải tiến thuật toán trên nhánh Smart Phone (`FA26AI50_GFA26AI09` — `Slide 23, 27–29, 37, 50`)
1. **Chưng cất tri thức Làn đường có lọc nhãn giả bất định (`CLRNet-R18 -> UFLDv2 student + D2`)**:
   - Dùng hàm mất mát chưng cất **KL divergence (`λ = 0.25`)** từ thầy `CLRNet-R18` sang học sinh `UFLDv2`, sau đó tinh chỉnh `D2` trên `6,142` khung `A73` với **thuật toán bỏ qua 3 loại slot nhãn giả không chắc chắn** (giải quyết lỗi mất làn gần do nhãn giả trống ở `41.5%` khung tốc độ thấp), kết hợp lượng tử hóa **`QDQ 16/8-bit`** kéo độ trễ từ `~400 ms` CPU xuống `18.7–19.0 ms` trên Hexagon NPU.
2. **Hiệu chuẩn chiều cao mặt gần nhất (`V2-M`) & Bộ lọc phi tuyến `EKF-h` (`[ln h, 1/TTC]`)**:
   - Hiệu chuẩn `H_c` theo mặt gần nhất `Z_near` thay vì chiều cao sách giáo khoa, và xây dựng bộ lọc **Extended Kalman Filter `EKF-h`** trên miền log chiều cao hộp (tách `TTC` khỏi sai số `H_c`), kèm cổng loại ngoại lai **`NIS <= 9.0`** và **`hysteresis`** -> giảm `TTC MAE` từ **`37.23 s` xuống `0.60 s`** và tăng `FCW Recall` từ `0.145` lên `0.664–0.709`.
3. **Thuật toán giữ mục tiêu `geo_hold` + Cổng lọc `on40`**:
   - Giữ mục tiêu tối đa `2.0 s` khi mất nhận diện tạm thời, chỉ thả khi mất làn và `|X| > 1.5 × (nửa làn)`; cổng `on40` (`Z <= 40 m`, `Z/TTC <= 25 m/s`) cắt khung báo động giả trên `KITTI` từ `2.69` xuống `1.637` khung/phút mà giữ nguyên recall (`0.709`).
4. **Cổng bản đồ ngoại tuyến `S12` (`OpenStreetMap` + hồi quy tốc độ đóng)**:
   - Kết hợp đối khớp đường có dải phân cách (`OSM`) với điều kiện `v_c > v_ego + 2 m/s` và `|v_X| < 0.5 m/s` để chặn xe đi ngược chiều mà không làm mất cảnh báo thật (`0/87`).
5. **Xử lý mất cân bằng lớp & phân loại loại vạch (`RFS`, `C16`)**:
   - Áp dụng `Repeat-Factor Sampling (t = 0.2)` + tinh chỉnh `A73 fold A ×10` (`D-d`) cho giao thông xe máy Việt Nam, và thiết kế mạng CNN nhẹ **`C16`** (`0.37M` tham số trên dải `101` hàng) nhận diện vạch liền/vạch đứt trên PC.

#### 3.2. Các cải tiến thuật toán trên nhánh Edge-GPU (`Appendix F / KLTN-FA26AI50-ADAS`)
1. **Lõi hợp nhất động học 3D `ClothoidDepthVOEngine v5.1`**:
   - **Object-Masked KLT + Depth Visual Odometry** (tự ước lượng `v_ego, ω` đạt tương quan `r = 0.960` với OXTS GPS/IMU không cần CAN-bus), **đường cong Clothoid bậc 3** kèm **máy trạng thái 4 pha đánh lái** (triệt tiêu trễ thoát cua `G4 = 0`, giảm **`93.8%`** độ giật hành lang), tổng hợp mép vỉa hè ảo **`VL2`** (`+120` khung mất vạch) và tự hiệu chuẩn đường chân trời trực tuyến **`Online Huber Auto-FOE`** (giảm **`69.5%`** sai số góc chúi `+8 px`).
2. **Hiệu chuẩn LiDAR không rò rỉ (`5 VKITTI -> 16 Strict-OOD`) + `ROI 20% inset` + `1D Adaptive Kalman` & `Optical Looming`**:
   - Giải quyết bài toán mờ tỷ lệ độ sâu đơn mục ở độ phân giải nén `154 × 518` (`1.439 m` cận trường `Strict-OOD`) mà vẫn giữ tốc độ `6.90 ms`.
3. **`StandaloneByteTracker` thuần NumPy & Cổng tối ưu tự động `Parity / Speed Gates`**:
   - Viết lại thuật toán gán tuyến tính chính xác Kuhn–Munkres `O(N^2 M)` không cần `scipy`, và tự động giữ `pytorch_fp16` cho `UFLDv2` (tiết kiệm `3.12 ms/frame`) kèm kiến trúc 5 luồng `LatestFrameSlot (maxsize = 1)` chống trễ hàng đợi.

---

### 4. Câu chốt ngắn gọn 20 giây trước hội đồng

> *"Thưa thầy/cô, chúng em không tự nhận đã phát minh ra backbone YOLO hay UFLDv2 mới. Nếu chỉ ghép thô các model có sẵn thì `CLRNet` chạy `400 ms` không kịp thời gian thực và `TTC` thô lệch tới `37 giây`. Giá trị mới của đồ án nằm ở **hai tầng**: (1) **cải tiến thuật toán ở tầng hệ thống** — chưng cất `UFLDv2` có lọc nhãn giả bất định cho NPU, bộ lọc `EKF-h`, `geo_hold`, `on40`, cổng bản đồ `S12` trên điện thoại, và lõi hợp nhất `ClothoidDepthVOEngine v5.1` (`VL2`, `Auto-FOE`, `Parity/Speed Gates`) trên Edge-GPU; và (2) **bằng chứng thực nghiệm trung thực trên `4.31 giờ` đường thật TP.HCM, `8,008` khung hình KITTI và đối chứng 6 hệ thống mã nguồn mở trên cùng một giao thức**."*
