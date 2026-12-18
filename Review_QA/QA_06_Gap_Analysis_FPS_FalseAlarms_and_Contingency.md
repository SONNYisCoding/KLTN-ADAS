# Q&A 06 — Đánh Giá Khoảng Cách Giữa Mục Tiêu Ban Đầu Và Kết Quả Thực Tế (`FPS` & Tỷ Lệ Cảnh Báo Sai) Cùng Các Phương Án Dự Phòng

> **Ngữ cảnh tài liệu**: Tổng hợp câu hỏi phản biện trực diện về việc không đạt một số KPI lý tưởng ở nhánh **Smart Phone (`FA26AI50_GFA26AI09`, `Table 1.2`, `Table 6.8`, `Table 6.9`, `Section VI.1.5–VI.2`)** và cách kết nối sang phương án dự phòng kỹ thuật (**Thermal Policy / `S12`** và nhánh mở rộng **Edge-GPU `Appendix F / KLTN-FA26AI50-ADAS`**).

---

## Câu Hỏi

> **"Trong Executive Summary, nhóm đặt mục tiêu `FPS` là `15` và tỷ lệ cảnh báo sai là `0.017` lần/phút (`~1.0` lần/giờ). Kết quả thực tế chỉ đạt `~12 FPS` và `0.482` lần/phút (`~28.9` lần/giờ). Nhóm đánh giá thế nào về khoảng cách này? Nhóm đã có phương án dự phòng nào nếu không đạt mục tiêu ban đầu chưa?"**

> **Slide Chiếu Minh Họa Khi Trả Lời (`FA26AI50 GFA26AI09 Presentation`, 64 slides)**:
> - **Chiếu chính (bật ngay)**: **Slide 58** (*RQ4: 10 Hz Met from Cool Start — 14.44 / 12.17 FPS & hot runs*), **Slide 36** (*Scheduling and Heat Control*), **Slide 56** (*Naive vs. PHONE_OURS*), **Slide 57** (*Lead-Rule Ablation*), **Slide 60 & Slide 61** (*Discussion & Summary*).
> - **Chiếu phụ (nếu hỏi sâu)**: **Slide 47** (*PC to Phone Gap*), **Slide 48, 50, 51** (*RQ1 Other-Lane & S12*), **Slide 62** (*Limits and Future Work* -> nối sang Edge-GPU `Appendix F`).

---

## Nội Dung Trả Lời Trung Thực & Có Chiều Sâu Kỹ Thuật

### 1. Đánh giá thẳng thắn khoảng cách về tốc độ (`15 FPS` vs. `~12 FPS` — `Slide 58` & `Slide 36`)

Trước hết cần làm rõ số liệu đo thực tế trong `Table 1.2` (`NFR1`) và `Table 6.8` (`Section VI.1.5`) trên điện thoại **Samsung Galaxy A73 (`Snapdragon 778G`, chạy pin)**:
- Nhóm đặt song song hai ngưỡng: **`T15 >= 15 FPS`** (trung bình 5 phút đầu `0–5 min`) và **`T10 >= 10 FPS`** (trung bình 15 phút duy trì `5–20 min`).
- Kết quả bản triển khai mặc định **`F13`** ở điều kiện khởi động nguội (`cool-start`, vỏ máy `<= 34 °C`):
  - **Phút `0–5`**: đạt **`14.44 FPS`** (chỉ hụt `0.56 FPS` so với `T15`).
  - **Phút `5–20`**: đạt **`12.17 FPS`** (**vượt mục tiêu duy trì `T10 >= 10 FPS`** tới `+2.17 FPS`).
  - **Khi gắn quạt tản nhiệt (`fan-cooled`, 6 phân đoạn)**: đạt trung bình **`13.50 FPS`** (tối thiểu `13.30 FPS`).
- **Đánh giá khoảng cách**:
  1. Ở trạng thái mát, khoảng cách `14.44` vs. `15 FPS` (và `12.17 FPS` dài hạn) là **nhỏ và vẫn đảm bảo vận hành thực tế** trên ngưỡng `10 Hz`. Thực nghiệm biến thể **`F11U`** (tắt trần bảo vệ nhiệt) đạt tới **`17.50 FPS`** — chứng minh GPU/NPU của Galaxy A73 **đủ năng lực vượt `15 FPS`**, nhưng nhóm **chủ động bật trần nhiệt** để giữ pin `<= 40 °C` (`NFR3`).
  2. **Điểm yếu thực sự nằm ở trạng thái máy nóng (`hot phone`, không có quạt)**: khi rơi vào ngưỡng `MODERATE`, tốc độ tụt xuống **`9.80` và `5.17 Hz`** và làm bỏ sót cảnh báo thật ở giây `560`. Nhóm ghi nhận trung thực là **`NOT MET`** ở trạng thái máy nóng và **không nới lỏng cổng nghiệm thu** để làm đẹp kết quả.

---

### 2. Đánh giá thẳng thắn khoảng cách về tỷ lệ cảnh báo sai (`0.017` vs. `0.482` lần/phút — `Slide 56, 57, 60, 61`)

- **Thừa nhận trực diện**: Khoảng cách từ `~1.0` lần/giờ (`0.017` lần/phút) đến **`28.9` lần/giờ (`0.482` lần/phút)** trên 6 phân đoạn thực tế `A73` (đếm bi quan `30.0` lần/giờ; replay `OURS` `26.9` lần/giờ; `KITTI` `1.637` khung/phút so với trần `1.0`) là **rất lớn (gấp ~28 lần)** và **chưa đạt ngưỡng thương mại**.
- **Ba nguyên nhân gốc đã được nhóm định lượng rõ (`Section VI.1.6` & `Section VI.2`)**:
  1. **Mâu thuẫn giữa chọn mục tiêu (`Lead selection`) và giao thông hỗn hợp TP.HCM**: Đa số cảnh báo giả sinh ra từ **xe đi ngược chiều hoặc xe ở làn kế cận** nhưng lọt vào vùng đa giác làn ego 2D. Nếu siết chặt luật chọn lead để hạ báo động giả (`26.9 -> 17.5` lần/giờ), số cảnh báo thật bắt được lập tức tụt mạnh từ `97` xuống `53` (`Section VI.1.4.4`).
  2. **Độ rung khung bao & mất ổn định bám vết trên điện thoại (`Phone–PC Gap`)**: Cùng bộ trọng số nhưng chạy `FP16 + chuyển đổi YUV` trên điện thoại gây **độ rung khung bao cao hơn `+45%`** (ảnh hưởng trực tiếp đến `EKF-h` vốn dựa vào chiều cao hộp `h`), còn `SimpleTracker` (không có Kalman) sinh ra lượng track nhiều gấp **`2.7 lần`** so với PC.
  3. **Giới hạn vật lý của 1 camera 2D không có độ sâu dày**: Thiếu hình học 3D của mặt đường và vỉa hè khiến hệ thống khó tách rạch ròi xe đang vào cua hay xe đi làn bên cạnh trong không gian chật hẹp.

---

### 3. Các phương án dự phòng & ứng phó nhóm ĐÃ chuẩn bị và triển khai

Nhóm không dừng lại ở việc báo cáo "không đạt", mà đã thiết kế và kiểm chứng **3 tầng phương án dự phòng** rõ ràng:

#### Phương án 1 — Chính sách quản lý nhiệt & tản nhiệt chủ động trên điện thoại (`app_v9` + Quạt tản nhiệt)
- Khi thử ép tăng trần nhịp `MODERATE` từ `5` lên `10 FPS` (`app_v10`), điện thoại bị đẩy vào trạng thái quá nhiệt **`SEVERE` (`2.5 FPS`)** tới `47%` thời gian chạy -> nhóm kiên quyết **giữ chính sách `app_v9`** làm chốt an toàn, kết hợp **quạt tản nhiệt gắn lưng điện thoại** (giữ ổn định **`13.50 FPS`** liên tục, không rơi xuống dưới `13.30 FPS`) và cơ chế **adaptive keyframes** giữ tần suất detector `>= 5 Hz`.

#### Phương án 2 — Hệ thống cổng lọc phân tầng có đăng ký (`on40`, `geo_hold`, `S12`) & quy trình `rollback`
- Giữ vững kiến trúc cấu hình đóng/mở từng tầng (`FR7`, `NFR5`) với `43` bộ lọc đã kiểm thử:
  - Cổng **`on40`** cắt khung báo động giả trên `KITTI` từ `2.69` xuống `1.637` khung/phút mà không mất recall (`0.709`).
  - Cổng bản đồ ngoại tuyến **`S12`** (`OpenStreetMap` + hồi quy tốc độ đóng) loại bớt cảnh báo giả xe ngược chiều trên đường có dải phân cách với **`0/87`** ca cảnh báo thật bị mất trên `A73` (mở ra hướng kết hợp dữ liệu bản đồ/cảm biến quán tính cho các phiên bản di động tiếp theo).

#### Phương án 3 — Chuyển dịch sang nền tảng dự phòng Edge-GPU (`Appendix F — KLTN-FA26AI50-ADAS`)
- Chính vì nhận thấy **điện thoại tầm trung (`Snapdragon 778G`) chạm giới hạn vật lý về tản nhiệt và thiếu bản đồ độ sâu 3D**, nhóm đã xây dựng song song **phương án dự phòng trên Edge-GPU** (kiểm chứng trên **Kaggle `NVIDIA Tesla T4`** để đóng gói cho **Windows `DirectML`/`RTX`** và **`NVIDIA Jetson Orin Nano 8 GB`** trong `adas_app v1.0.0`):
  - Thay hình học 2D bằng **độ sâu dày `Depth Anything V2 Metric ViT-S` + lõi hợp nhất `ClothoidDepthVOEngine v5.1` (`KLT VO + Clothoid 3D + VL2`)**.
  - **Kết quả giải quyết đồng thời cả hai khoảng cách**:
    1. **Tốc độ**: Đạt **`38.50 FPS` (`25.98 ms` trung bình, `P95 = 29.52 ms`, `1.70 GB VRAM`)** trên toàn bộ `8,008` khung hình `KITTI` — vượt **gấp ~2.5 lần** mục tiêu `15 FPS`.
    2. **Triệt tiêu báo động giả làn kế cận**: Giảm **`98.73%`** báo động giả làn kế cận (`2,905 -> 37` trên `7,590` mục tiêu làn bên), đạt độ đặc hiệu **`Specificity = 98.35%`** (Balanced) đến **`99.94%`** (Critical) trên `KITTI 3D GT`.

---

### 4. Tóm tắt ngắn gọn để trả lời hội đồng

| Mục tiêu ban đầu | Thực tế trên Galaxy A73 | Đánh giá trung thực | Phương án dự phòng đã triển khai |
| :--- | :--- | :--- | :--- |
| **`15 FPS` (`T15`) / `10 FPS` (`T10`)** | `14.44 FPS` (`0–5 min`), `12.17 FPS` (`5–20 min`), `13.50 FPS` (có quạt); máy nóng rớt `9.80 / 5.17 Hz` | Đạt `T10`, sát `T15` khi mát (giới hạn do trần bảo vệ nhiệt `<= 40 °C`); **chưa đạt khi máy nóng** | Chính sách nhiệt `app_v9` + quạt tản nhiệt (`13.50 FPS`) + phương án Edge-GPU (`38.50 FPS` trên T4) |
| **`~0.017` lần/phút (`~1.0` / giờ)** | `0.482` lần/phút (`28.9` / giờ trên `A73`); `1.637` khung/phút trên `KITTI` | **Chưa đạt** (~28× mục tiêu) do giới hạn 2D lead selection, rung hộp `+45%` trên phone và giao thông hỗn hợp TP.HCM | Cổng `on40` + `geo_hold` + bản đồ `S12` (mobile) + nâng cấp lõi `Depth Anything V2 + Clothoid 3D` (`Appendix F`, triệt tiêu **`98.73%`** báo động giả làn kế cận) |
