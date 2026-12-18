# Q&A 04 — Sai Số Ước Lượng Khoảng Cách Đơn Mục (`V2-M`), Ảnh Hưởng Đến `TTC` Và Nguyên Nhân Cảnh Báo Trễ (`RQ2`)

> **Ngữ cảnh tài liệu**: Tổng hợp câu hỏi và lời giải đáp bảo vệ đồ án **Only-Vision Real-Time ADAS** (`/KLTN-ADAS/`), bám sát trực tiếp nhánh **Smart Phone GPU (`FA26AI50_GFA26AI09`)** tại các mục `Section IV.3.1–IV.3.2`, `Section VI.1.1`, `Section VI.1.3` cùng `Table 6.2`, `Table 6.3`, `Table 6.6` và `Figure 6.4`.

---

## Câu Hỏi

> **"Trong phần Feature Engineering (mục 3.1, 3.2), nhóm dùng phương pháp 'Monocular range' (Ước lượng khoảng cách từ ảnh đơn). Sai số của phương pháp này là bao nhiêu? Nó ảnh hưởng trực tiếp thế nào đến việc tính `TTC` và tại sao cảnh báo lại bị trễ (như kết quả `RQ2`)?"**

> **Slide Chiếu Minh Họa Khi Trả Lời (`FA26AI50 GFA26AI09 Presentation`, 64 slides)**:
> - **Chiếu chính (bật ngay)**: **Slide 26** (*Distance from Box Height V2-M*), **Slide 27** (*TTC Filter EKF-h*), **Slide 45** (*Range & TTC — KITTI & External*), **Slide 46** (*Laser Check: 2.34 % Error up to 40 m*), **Slide 52** (*RQ2 CARLA — Oracle Ladder & NHTSA 0/7*).
> - **Chiếu phụ (nếu hỏi sâu)**: **Slide 14** (*Distance, TTC and Warning Standards*), **Slide 28** (*Lead Selection*), **Slide 29** (*Map Gate S12*), **Slide 53** (*Closed Loop Rule E4*).

---

## Nội Dung Trả Lời Chi Tiết

### 1. Sai số của phương pháp ước lượng khoảng cách đơn mục (`V2-M` / `v2m`) là bao nhiêu?

Trên nhánh điện thoại (`Samsung Galaxy A73`), bộ ước lượng khoảng cách được triển khai là **`V2-M` (`v2m`)** dựa trên hình học lỗ kim `Z = f_y · H_c / h`, với chiều cao hiệu dụng `H_c` khớp theo mặt gần nhất `Z_near` của hộp 3D (`car 1.544 m`, `truck 2.881 m`, `pedestrian 1.717 m`, `cyclist 1.761 m`).

#### 1.1. Sai số trên các tập benchmark công khai (`Table 6.2`, `Slide 45`)

| Bộ dữ liệu / Cấu hình kiểm thử | Sai số tương đối (`AbsRel`) | Ghi chú đánh giá |
| :--- | :---: | :--- |
| **`Phone replay` (`16` clip `KITTI`, `YOLO11n D-d`, `on40` off)** | **`9.05%` (`0.0905`)** | `V2-M` độc lập: `8.96%` (`0.0896`) |
| **`KITTI PC replay` (`21` chuỗi, `YOLOv8s D1 + ByteTrack`)** | **`9.34%` (`0.0934`)** | Đánh giá mô tả toàn 21 chuỗi |
| **`nuScenes` (nghiên cứu)** | **`14.28%` (`0.1428`)** | 95% CI: `[0.1198, 0.1683]` |
| **`KITTI Object validation` (`19,723` vật thể)** | **`23.92%` (`0.2392`)** | Gồm nhiều vật thể bị che khuất / cắt cụt |

- **Phân rã sai số `AbsRel` theo từng lớp trên `Phone replay`**:
  - `Car`: **`7.8%` (`0.078`)**
  - `Pedestrian`: **`7.0%` (`0.070`)**
  - `Truck`: **`14.6%` (`0.146`)**
  - `Van`: **`19.8%` (`0.198`)**
  - **`Cyclist`**: **`25.4%` (`0.254`)**

#### 1.2. Kiểm chứng thực tế ngoài trời bằng máy đo khoảng cách Laser (`Table 6.3`, `Slide 46`)
Đo trên 1 ô tô đứng yên ở 8 mốc khoảng cách từ `10 m` đến `100 m` (so với trung bình 4 lần đo laser tại vị trí đặt điện thoại):
- **Trong phạm vi cảnh báo `<= 40 m` (`10, 20, 30, 40 m`)**: **`MAE = 0.444 m`**, sai số tương đối trung bình **`2.34%`** (mọi điểm đều lệch dưới `6%`; cụ thể `10 m`: `+5.98%`, `20 m`: `+0.96%`, `30 m`: `-0.64%`, `40 m`: `-1.76%`).
- **Phạm vi `<= 70 m`**: `MAE = 1.296 m`, sai số tương đối `3.24%`.
- **Tầm xa `90–100 m`**: Sai số tăng đột biến (`-15.72 m` ở `90 m` và `-21.02 m` ở `100 m`, tương ứng `17.60%` và `20.82%`), do ở khoảng cách này ô tô chỉ cao vài chục pixel nên sai lệch `1 px` khung bao gây lệch hàng mét. Tính chung cả 8 mốc: `MAE = 5.564 m` (`7.23%`).

#### 1.3. Điểm yếu lớn nhất — Xe hai bánh (`CARLA`, `Section VI.1.3.1`)
Đối với **xe hai bánh (`two-wheelers`)**, phương pháp khoảng cách đơn mục ước lượng **quá xa so với thực tế**:
- Dưới `10 m`: lệch **`+73%`** (so với ô tô `+35%`).
- Từ `10–20 m`: lệch **`+39%`** (so với ô tô `+12%`).
- Từ `20–40 m`: lệch **`+30%`** (so với ô tô `-2%`).
Do đó tại thời điểm phát cảnh báo âm thanh, khoảng cách của app cho xe hai bánh chưa bao giờ nằm trong biên `30%` so với khoảng cách thật.

---

### 2. Sai số khoảng cách ảnh hưởng như thế nào đến việc tính `TTC`?

#### 2.1. KHÔNG ảnh hưởng trực tiếp vào công thức `TTC` cốt lõi của `EKF-h`
- Theo Phương trình `(7)` (`Section IV.3.1`), khi lấy đạo hàm theo thời gian của `Z = f_y · H_c / h` (với `H_c` không đổi), chiều cao lớp `H_c` và khoảng cách `Z` bị triệt tiêu hoàn toàn:
  $$\frac{d(\ln h)}{dt} = -\frac{1}{Z}\frac{dZ}{dt} = \frac{v}{Z} = \frac{1}{\text{TTC}} \implies \text{TTC} = \frac{1}{d(\ln h)/dt}$$
- Bộ lọc **`EKF-h`** hoạt động trên trạng thái `[ln h, 1/TTC]^T` chỉ đo chiều cao hộp `h_k` (kèm cổng ngoại lai `NIS <= 9.0`). Nhờ tách khỏi sai số khoảng cách tuyệt đối, `EKF-h` giảm `TTC MAE` trên `Phone replay` từ **`37.23 s`** (đạo hàm khoảng cách thô) xuống còn **`~0.60–0.63 s`** và nâng `FCW Recall` từ `0.145` lên **`0.664–0.709`**.

#### 2.2. NHƯNG ảnh hưởng GIÁN TIẾP rất mạnh qua 4 cơ chế lọc & chọn mục tiêu
1. **Cổng `on40` (`Section IV.3.2`, Phương trình 14)**: Hủy cảnh báo (`level = 0`) nếu `Z` không xác định, `Z > 40 m`, hoặc tốc độ tiếp cận suy diễn `Z / TTC > 25 m/s`. Khi `Z` bị ước lượng quá xa (đặc biệt ở xe hai bánh `+30% đến +73%`), cổng `on40` sẽ **chặn hoặc làm chậm thời điểm mở cảnh báo**.
2. **Tham số vận hành của `EKF-h` (Phương trình 10)**: Nhiễu quá trình phụ thuộc `Z` qua `s_a = clip(σ_a / Z, 0.05, 1.0)` và hệ thống chỉ xuất `TTC` khi tốc độ tiếp cận `r · Z > 0.5 m/s`.
3. **Chọn xe dẫn đầu (`Lead selection`)**: Hệ thống chọn vật thể có `Z` nhỏ nhất bên trong làn ego; sai số `Z` có thể làm chọn nhầm mục tiêu dẫn đầu.
4. **Cổng bản đồ `S12` (Phương trình 16)**: Tính tốc độ tiếp cận `v_c = -dZ/dt` trong cửa sổ `1.0 s` để chặn cảnh báo xe ngược chiều trên đường có dải phân cách.

---

### 3. Tại sao cảnh báo lại bị trễ ở kết quả `RQ2`? *(Chiếu `Slide 52` & `Slide 14`)*

Trên mô phỏng `CARLA` (`Section VI.1.3.1`, `Table 6.6`):
- Trong `123` tình huống có thể cảnh báo (`warnable episodes`), không có ca nào đạt yêu cầu âm thanh sớm `>= 1.2 s` hay mức 1 sớm `>= 2.0 s` (`0/123`).
- Trên 3 kịch bản mô phỏng chuẩn `NHTSA NCAP` ở `72.4 km/h` (`stopped 2.1 s`, `slower 2.0 s`, `decelerating 2.4 s`), cảnh báo âm thanh đều thất bại (`0/7` mỗi kịch bản; trung vị `TTC` thật lúc kêu chỉ đạt **`0.88–1.07 s`**).

Khi dùng **Oracle Ladder (`Figure 6.4` & `Table 6.6`)** trên `31` vụ va chạm để bóc tách thời gian bị mất so với mốc tham chiếu `2.4 s`, nhóm chứng minh được **3 nguyên nhân theo đúng thứ tự đóng góp**:

| Hạng mục gây trễ | Ký hiệu | Thời gian bị mất (so với `2.4 s`) | Giải thích kỹ thuật cốt lõi |
| :--- | :---: | :---: | :--- |
| **1. Thiết kế ngưỡng cảnh báo (Lớn nhất)** | `d_rule` | **`1.4 s`** | Mức âm thanh đặt ở **`TTC <= 1.5 s`** (muộn hơn mọi chuẩn `NHTSA 2.0–2.4 s` và `Euro NCAP 1.7 s`). Ngay cả **Oracle biết 100% khoảng cách & TTC thật (`R2`)** cũng chỉ có trung vị báo trước **`1.0 s`**. Khoảng tin cậy bootstrap 95% của `d_rule - d_perc` là `[0.4, 1.4] s` (khác 0 có ý nghĩa thống kê). |
| **2. Nhận diện, chọn lead & khoảng cách** | `d_perc` | **`0.6 s` chung** (`0.0 s` ô tô / **`1.0 s` xe hai bánh**) | Với ô tô gần như không mất thêm thời gian (`0.0 s`), nhưng với **xe hai bánh mất tới `1.0 s`** do khoảng cách đơn mục đọc quá xa (`+30%` đến `+73%`) và khó bắt hộp sớm. Ngoài ra ở `72.4 km/h` (`20.1 m/s`) gặp xe dừng, ngay cả cổng `on40` (`40 m`) hoàn hảo cũng chỉ cho báo sớm tối đa `40 / 20.1 ≈ 2.0 s < 2.1 s` của NHTSA. |
| **3. Bộ lọc `EKF-h` & `hysteresis`** | `d_est` | **`0.0 s` chung** (`0.3 s` ô tô) | `EKF-h` cần tối thiểu **`5` khung cập nhật** mới xuất `TTC`, cộng độ trễ làm mượt và `hysteresis`, gây mất trung vị `0.3 s` trên ô tô. |

**Lý do không thể đơn giản kéo ngưỡng cảnh báo lên sớm hơn**:
- Nhóm đã thử nghiệm có đăng ký hai mô hình cảnh báo sớm hơn (`ETTC` và `CAMP`) cùng tầng cảnh báo `imminent` trên dữ liệu lái xe thực tế `A73`, nhưng báo động giả lập tức tăng vọt vượt trần cho phép (`56.5–67.9` cảnh báo mức 1/giờ so với giới hạn `28.83`; `38.65–77.29` cảnh báo âm thanh/giờ so với `10.72`). Do đó, độ trễ cảnh báo ở `RQ2` phản ánh trực tiếp **sự đánh đổi cốt lõi giữa báo sớm và kìm báo động giả** trong hệ thống ADAS một camera trên điện thoại.

---

### 4. Tóm tắt ngắn gọn để trả lời hội đồng (30–45 Giây)

| Vế câu hỏi | Trả lời ngắn gọn kèm số liệu chốt |
| :--- | :--- |
| **1. Sai số ước lượng khoảng cách (`V2-M`)** | Trên `KITTI Phone replay` đạt **`AbsRel = 9.05%`** (`Car 7.8%`, `Pedestrian 7.0%`, `Cyclist 25.4%`); kiểm chứng **Laser thực tế `<= 40 m`** đạt **`2.34%` (`MAE = 0.444 m`)**, chỉ tăng mạnh ở `90–100 m` (`17.6–20.8%`). Điểm yếu lớn nhất là **xe hai bánh trên `CARLA`** bị ước lượng xa hơn thực tế **`+30%` đến `+73%`**. |
| **2. Ảnh hưởng lên phép tính `TTC`** | **Không ảnh hưởng trực tiếp** vào công thức `EKF-h` (`TTC = 1 / d(ln h)/dt` tự triệt tiêu `H_c` và `Z`, hạ `TTC MAE` từ `37.23 s` xuống **`~0.60–0.63 s`**). Tuy nhiên, ảnh hưởng **gián tiếp mạnh** qua 4 khâu: cổng **`on40`** (`Z > 40 m` hoặc `Z/TTC > 25 m/s`), chọn **lead** nhỏ nhất, tham số nhiễu `s_a = σ_a / Z` và cổng bản đồ **`S12`**. |
| **3. Vì sao cảnh báo bị trễ (`RQ2`)** | Oracle Ladder (`CARLA`, `31` vụ va chạm so với `2.4 s`) chỉ ra nguyên nhân lớn nhất là **ngưỡng cảnh báo đặt muộn `d_rule = 1.4 s`** (`TTC <= 1.5 s`, muộn hơn NHTSA `2.0–2.4 s`), kế đến là nhận diện/khoảng cách **`d_perc = 0.6 s`** (`0.0 s` ô tô / **`1.0 s` xe hai bánh**) và độ trễ lọc **`d_est = 0.3 s`** (`EKF-h` cần `5` khung + `hysteresis`). Thử kéo sớm bằng `ETTC / CAMP` làm báo động giả trên `A73` vọt lên `56.5–67.9` lần/giờ (vượt trần `28.83`). |

