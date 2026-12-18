# Q&A 03 — Lý Do Chọn YOLOv8s & YOLO11n Cho Bài Toán Real-Time Trên Điện Thoại Thay Vì Faster R-CNN Hay RetinaNet

> **Ngữ cảnh tài liệu**: Tổng hợp câu hỏi và lời giải đáp bảo vệ đồ án **Only-Vision Real-Time ADAS** (`/KLTN-ADAS/`), bám sát trực tiếp kiến trúc và số liệu thực nghiệm nhánh **Mobile HTP / PC (`FA26AI50_GFA26AI09`)** trên điện thoại **Samsung Galaxy A73 (`Snapdragon 778G`)** và PC (`RTX 5060 Ti`).

---

## Câu Hỏi

> **"Tại sao nhóm lại chọn `YOLOv8s` và `YOLO11n` cho bài toán real-time trên điện thoại mà không chọn các kiến trúc khác như `Faster R-CNN` hay `RetinaNet`? Ưu điểm của YOLO so với các model đó trong bài toán real-time trên điện thoại là gì?"**

> **Slide Chiếu Minh Họa Khi Trả Lời (`FA26AI50 GFA26AI09 Presentation`, 64 slides)**:
> - **Chiếu chính (bật ngay)**: **Slide 13** (*Object Detection and Tracking*), **Slide 24** (*Phone Detector D-d: YOLO11n at 544×960*), **Slide 25** (*How the Models Were Trained*), **Slide 38** (*Why the Detector Runs in fp16, not int8*).
> - **Chiếu phụ (nếu hỏi sâu)**: **Slide 19** (*Train on PC, Run on Phone*), **Slide 35** (*Two Stacks: Phone App and PC Reference*), **Slide 44** (*Detector Gains from A73 Frames*).

---

## Nội Dung Trả Lời Chi Tiết

### 1. Làm rõ vai trò chính xác của `YOLOv8s` và `YOLO11n` trong hệ thống

Trước hết cần tách bạch rõ vai trò của hai mô hình để tránh hiểu nhầm rằng cả hai cùng chạy trên điện thoại:

- **`YOLOv8s` (`D1` — `11.14M` tham số, `64.49 GFLOPs` ở `960 px`, `7.03 ms` trên PC GPU)** *(Slide 13, 25, 35)* đóng vai trò **PC Detector và Teacher**, **không** chạy trực tiếp trên điện thoại. Nhóm chọn `YOLOv8s` làm nền (`D1`) vì trong thực nghiệm sàng lọc trên `BDD100K` (`640 px`, seed 17), `YOLOv8s` (`mAP50-95 = 0.2999`) nhỉnh hơn nhẹ so với `YOLOv10s` (`0.2967`) và `YOLO11s` (`0.2957`), đồng thời có công thức huấn luyện ổn định và tiết kiệm chi phí nhất khi nâng lên `960 px` kết hợp **Repeat-Factor Sampling (`RFS`, `t = 0.2`)**.
- **`YOLO11n` (`D-d` — `2.59M` tham số, `8.32 GFLOPs` ở `544 × 960`)** *(Slide 24, 38, 44)* mới là **mô hình thực sự chạy real-time trên điện thoại Samsung Galaxy A73** (chạy `TFLite FP16` trên GPU điện thoại):
  - Đạt trung vị **`28.5 ms`** mỗi lần gọi trên GPU Galaxy A73 — đủ để chạy song song với mô hình làn đường `UFLDv2 student` (`19.0 ms` trên `Hexagon HTP`) và đạt tốc độ toàn pipeline **`13.50 Hz`** (vượt mục tiêu `>= 10 Hz`).
  - Vượt cổng độ chính xác triển khai **`G1`** (`TFLite mAP50 >= 0.5673` trên 7 lớp an toàn của `BDD100K`, bản `D-b` đạt `0.5748`), và sau khi tinh chỉnh bổ sung dữ liệu đường Việt Nam (`A73 fold A ×10` thành `D-d`), tăng độ chính xác `AP7` trên `fold B` unseen mà vẫn giữ vững `BDD100K` và vượt kiểm định `ABBA`.

---

### 2. Tại sao KHÔNG chọn `Faster R-CNN` hay `RetinaNet` cho bài toán real-time trên điện thoại?

Trên điện thoại tầm trung (`Samsung Galaxy A73`, `Snapdragon 778G`), giới hạn khắt khe nhất không chỉ là tổng số FLOPs mà còn là **độ tương thích đồ thị tĩnh với GPU/NPU di động**, **băng thông bộ nhớ** và **giới hạn tản nhiệt (thermal throttling)** khi chạy liên tục (`1,200 s` / `4.31 giờ`). Cả `Faster R-CNN` lẫn `RetinaNet` đều phá vỡ các ràng buộc này:

#### 2.1. Hạn chế của `Faster R-CNN` trên điện thoại
- **Kiến trúc 2 giai đoạn quá nặng**: Gồm `Backbone (ResNet-50 + FPN)` -> `RPN` (sinh vùng đề xuất) -> `RoI Align` -> `Box/Class Head` chạy lặp trên `300–1,000` vùng ứng viên. Cấu hình chuẩn nặng tới `~41M+` tham số và `> 180–200 GFLOPs` — gấp **~16 lần số tham số** và **> 20 lần FLOPs** so với `YOLO11n` (`2.59M`, `8.3 GFLOPs`).
- **Không tương thích tốt với GPU/NPU di động (`TFLite / LiteRT`, `Hexagon HTP`)**: Các phép toán động như `Proposal Generation`, `RoI Align` và tensor đầu ra có kích thước phụ thuộc số lượng vật thể thường không chạy trọn trên GPU/NPU Delegate mà bị **fallback ngược về CPU**, đẩy độ trễ lên vài trăm mili-giây (`< 1–3 FPS`), không thể đáp ứng mục tiêu `>= 10 Hz` cho cảnh báo va chạm (FCW).

#### 2.2. Hạn chế của `RetinaNet` trên điện thoại
- **Đầu phát hiện dày đặc tốn băng thông bộ nhớ**: Dù là kiến trúc 1 giai đoạn (không có `RPN`/`RoI Align`), `RetinaNet` chuẩn dùng `ResNet-50 + FPN` kết hợp **hai nhánh tích chập 4 lớp `3×3` song song** trên `5` tầng kim tự tháp (`P3–P7`) với **`9` anchor box dày đặc** tại mỗi điểm lưới (~`34–38M` tham số, `~150+ GFLOPs` — nặng gấp **~13 lần tham số** và **~18 lần FLOPs** so với `YOLO11n`).
- **Nút cổ chai giải mã & NMS trên độ phân giải cao (`544 × 960`)**: Để phát hiện xe máy và người đi bộ từ xa trên đường đô thị Việt Nam, hệ thống cần độ phân giải ngang lớn (`960 px`). Ở kích thước này, cơ chế `dense anchor-based` của `RetinaNet` tạo ra hàng trăm nghìn hộp ứng viên mỗi khung hình, gây nghẽn băng thông RAM/VRAM và làm CPU điện thoại quá tải ở khâu giải mã + NMS, dẫn đến nóng máy và giảm xung nhiệt rất nhanh.

---

### 3. Năm ưu điểm vượt trội của YOLO (`YOLO11n` / `YOLOv8s`) trong bài toán real-time trên điện thoại

| Tiêu chí | `YOLO11n` (Phone) / `YOLOv8s` (PC Teacher) | `Faster R-CNN` (Two-Stage) | `RetinaNet` (One-Stage Anchor-Based) |
| :--- | :--- | :--- | :--- |
| **Kích thước & FLOPs** | **`2.59M` / `8.3 GFLOPs`** (`544×960`, Phone); `11.14M` (PC) | `~41M+` / `> 180 GFLOPs` | `~34–38M` / `~150+ GFLOPs` |
| **Cơ chế dự đoán** | **1-giai đoạn, Anchor-Free (`Decoupled Head + DFL`)** | 2-giai đoạn (`RPN` + `RoI Align`) | 1-giai đoạn, `Dense Anchor` (`9 anchors/cell`) |
| **Tương thích `TFLite / LiteRT` & NPU** | **100% toán tử tĩnh chuẩn (`Conv2D`, `Concat`, `SiLU`)** — chạy mượt GPU `FP16` (`28.5 ms`) | Dễ fallback CPU ở `RPN` / `RoI Align` | Nặng băng thông ở 2 nhánh 4-conv + giải mã dày đặc |
| **Độ bền nhiệt khi chạy dài (`1,200 s`)** | **Duy trì được `> 10 Hz` (`13.50 Hz` có quạt)** trên Galaxy A73 | Rớt `< 1–3 FPS`, quá nhiệt nhanh | Rớt `< 3–5 FPS`, tiêu hao pin và tỏa nhiệt lớn |
| **Tối ưu vật thể nhỏ ở `544 × 960`** | **`C3k2 + C2PSA + PAN-FPN`** giữ tốt xe máy/người đi bộ ở xa với chi phí thấp | Chính xác tốt nhưng không chạy nổi thời gian thực | Chính xác khá nhưng quá nặng ở độ phân giải ngang `960 px` |

Tóm gọn 5 điểm mạnh để trình bày nhanh trước hội đồng:
1. **Đồ thị tính toán tĩnh 1 lượt & Anchor-Free**: Loại bỏ hoàn toàn `RPN`/`RoI Align` (của `Faster R-CNN`) và hàng trăm nghìn `anchor` dày đặc (của `RetinaNet`), giảm mạnh độ trễ hậu xử lý trên CPU điện thoại.
2. **Hiệu suất trên mỗi GFLOP vượt trội (`2.59M` / `8.3 GFLOPs`)**: Nhờ các khối `C3k2`, `SPPF` và `C2PSA`, `YOLO11n` giữ được độ phân giải ngang cao `544 × 960` mà vẫn chạy chỉ **`28.5 ms`** trên GPU Snapdragon 778G.
3. **Thân thiện tuyệt đối với trình biên dịch di động (`LiteRT / TFLite FP16`)**: Không bị đẩy toán tử về CPU, giúp chia tải song song sạch sẽ giữa **GPU (`YOLO11n`)** và **Hexagon HTP (`UFLDv2 student`)**.
4. **Chịu được giới hạn nhiệt (Thermal Budget) trong thực tế**: Trong bài toán ADAS chạy liên tục trên xe (`1,200 s` – nhiều giờ), tốc độ trung bình dài hạn quan trọng hơn FPS tức thời; `YOLO11n` giúp giữ tốc độ ổn định trên `10 Hz` mà không làm quá nhiệt điện thoại tầm trung.
5. **Quy trình phát triển Teacher–Student đồng nhất (`YOLOv8s D1 -> YOLO11n D-d`)**: Chung định dạng dữ liệu `BDD100K` + `RFS (t = 0.2)`, chung 7 lớp an toàn và tinh chỉnh trên dữ liệu đường Việt Nam (`A73`), giúp chuyển giao sang điện thoại nhanh với mức hy sinh độ chính xác kiểm soát được (`-0.0444 mAP50` theo cùng bộ chấm).

---

## Câu Hỏi Mở Rộng (Làm Rõ Thuật Ngữ & Phả Hệ Mô Hình)

> **"`YOLOv8s làm nền` nghĩa là gì? `D1` là gì? `D-d` là gì? `PC Detector & Teacher` (`D1`) liên quan gì đến `YOLO11n` (`D-d`)?"**

### 1. "`YOLOv8s làm nền`" nghĩa là gì?
Ở giai đoạn đầu, nhóm huấn luyện đối chứng 4 kiến trúc cơ sở (`base candidates`) trên tập `BDD100K` ở độ phân giải `640 px` (seed 17):
- `YOLOv10-N`: `mAP50-95 = 0.2461`
- **`YOLOv8s`**: **`mAP50-95 = 0.2999`**
- `YOLOv10s`: `mAP50-95 = 0.2967`
- `YOLO11s`: `mAP50-95 = 0.2957`

Nhóm chọn **`YOLOv8s` làm kiến trúc nền tảng** để xây dựng chuỗi nâng cấp tiếp theo: suy luận ở `960 px` (`V2`) -> tinh chỉnh ở `960 px` (`V3`) -> bổ sung lấy mẫu lặp `Repeat-Factor Sampling` (`V4 = D1`), vì `YOLOv8s` nhỉnh hơn nhẹ ở vòng sàng lọc đầu và có chi phí công thức huấn luyện tốt nhất.

### 2. "`D1`" là gì?
- **`D1`** (tức phiên bản **`V4`** trong bảng phả hệ mô hình `Table C.1.1` / `Table 4.6`) là **mã định danh** của mô hình **`YOLOv8s` đã tinh chỉnh ở `960 px` kết hợp Repeat-Factor Sampling (`RFS`, `t = 0.2`)** trên `BDD100K` (giúp tăng mẫu lớp hiếm như xe máy từ `3,002` lên `7,402` hộp).
- Thông số kỹ thuật: **`11.14M` tham số**, **`64.49 GFLOPs`**, chạy **`7.03 ms`** trên GPU PC (`RTX 5060 Ti`).
- Do `64.49 GFLOPs` quá nặng đối với điện thoại tầm trung, `D1` chỉ đóng vai trò **PC Detector** (chạy trên máy tính).

### 3. "`D-d`" là gì?
Khi triển khai xuống điện thoại **Samsung Galaxy A73 (`Snapdragon 778G`)**, nhóm cần một mô hình cỡ **nano** siêu nhẹ và thử nghiệm 4 biến thể, đặt mã lần lượt là **`D-a`, `D-b`, `D-c`, `D-d`** (đều huấn luyện 30 epochs, `lr0 = 0.002`, `960 px`, dùng lại danh sách `RFS` của `D1`):
- `D-a`: `YOLO26n` (`BDD100K RFS`, seed 17) — bản so sánh.
- `D-b`: `YOLO11n` (`BDD100K RFS`, seed 17) — bản mặc định đầu tiên cho điện thoại (`TFLite FP16` ở `544 × 960`).
- `D-c`: `YOLO11n` (`BDD100K RFS`, seed 29) — bản kiểm tra độ ổn định theo hạt giống.
- **`D-d`**: **`YOLO11n` dùng công thức `D-b` cộng thêm dữ liệu đường Việt Nam `A73 fold A` (lặp `×10`)**, seed 17. Đây là **phiên bản cuối cùng được đóng gói chạy thật trên điện thoại (shipped phone detector)** (`2.59M` tham số, `8.32 GFLOPs`, `28.5 ms` trên GPU A73).

### 4. `PC Detector & Teacher` (`D1`) liên quan gì đến `YOLO11n` (`D-d`)?
Có **3 mối liên hệ trực tiếp** (kèm 1 lưu ý trung thực khi trả lời hội đồng):
1. **Kế thừa công thức dữ liệu đã kiểm chứng**: Toàn bộ cải tiến tìm ra trên `D1` (nâng độ phân giải lên `960 px` cho vật thể nhỏ + `RFS t = 0.2` chống mất cân bằng lớp + bộ 7 lớp an toàn) được khóa cứng làm công thức huấn luyện cho `YOLO11n` (`D-b -> D-d`).
2. **Đặt mốc chuẩn đối chứng & hỗ trợ nhãn tự động**: Trong `Table 4.5` và `Table 4.6`, `D1` (`YOLOv8s 960`) giữ vai trò **mô hình lớn chuẩn trên PC (`detector teacher`)** để đo mức suy hao khi thu nhỏ sang điện thoại (`D-b` chỉ giảm `-0.0444 mAP50` so với `D1`: `0.5629` vs. `0.6073`, đổi lại nhẹ hơn **4.3 lần tham số** và **7.7 lần GFLOPs**), đồng thời hỗ trợ tạo nhãn tự động cho tập mở rộng (`silver pool`).
3. **Lưu ý trung thực về thuật ngữ "Teacher–Student"**:
   - Ở nhánh **Làn đường**, `UFLDv2 student` **thực sự có chưng cất tri thức (Knowledge Distillation)** trực tiếp qua hàm mất mát `KL divergence (λ = 0.25)` kéo theo đầu ra của thầy `CLRNet-R18`.
   - Ở nhánh **Vật thể**, `YOLO11n (D-d)` **không dùng hàm loss chưng cất logits trực tiếp từ `D1`**; cách gọi *"teacher / student"* trong `Table 4.5–4.6` mang nghĩa **cặp mô hình lớn tham chiếu trên PC (`D1`) -> mô hình nano kế thừa công thức thay thế trên điện thoại (`D-d`)**.

---

## Tóm Tắt Ngắn Gọn Để Trả Lời Hội Đồng (30–45 Giây)

| Ý trọng tâm | Trả lời ngắn gọn kèm số liệu chốt |
| :--- | :--- |
| **1. Tách vai trò `YOLOv8s` & `YOLO11n`** | `YOLOv8s (D1)` (`11.14M`, `64.49 GFLOPs` ở `960 px`, `7.03 ms` PC) chỉ đóng vai trò **PC Detector & mốc tham chiếu**, không chạy trên điện thoại. Mô hình chạy thật trên Galaxy A73 là **`YOLO11n (D-d)`** (`2.59M`, `8.32 GFLOPs` ở `544 × 960`, **`28.5 ms`** trên GPU `TFLite FP16`). |
| **2. Vì sao loại `Faster R-CNN` & `RetinaNet`** | Cả hai quá nặng cho di động (`~34–41M+` tham số, `150–200+ GFLOPs`, gấp **13–20×** `YOLO11n`): `Faster R-CNN` bị fallback CPU ở `RPN / RoI Align` (`< 1–3 FPS`), còn `RetinaNet` dùng `9` anchor dày đặc ở `544 × 960` gây nghẽn băng thông, quá tải NMS và tụt xung nhiệt rất nhanh. |
| **3. Ưu thế quyết định của YOLO trên điện thoại** | Đồ thị tĩnh 1 lượt, `Anchor-Free`, tương thích `100%` với `LiteRT FP16` nên chia tải song song sạch giữa GPU (`YOLO11n`) và `Hexagon HTP` (`UFLDv2`), giữ tốc độ ổn định **`> 10 Hz` (`13.50 Hz` có quạt)**; bản `D-d` kế thừa công thức `960 px + RFS (t = 0.2)` từ `D1` kèm dữ liệu `A73` (`-0.0444 mAP50` so với `D1`, đổi lại nhẹ hơn `7.7×` FLOPs). |


