# BÁO CÁO PHÂN TÍCH KỸ THUẬT & SO SÁNH CÁC MÔ HÌNH DEPTH VÀ THUẬT TOÁN TTC

> **Tài liệu tham chiếu chuyên sâu**: Phân tích lý thuyết, công thức toán học, nguyên lý biến số thực nghiệm và sự thể hiện giữa 3 mô hình Metric Depth (`Depth Anything V2`, `Metric3D`, `UniDepth`) và 4 thuật toán TTC (`finite_difference`, `linear_regression`, `theil_sen`, `kalman_constant_velocity`) trong Đồ án KLTN ADAS.

---

## 1. SO SÁNH 3 MÔ HÌNH MONOCULAR METRIC DEPTH

| Tiêu chí / Mô hình | `Depth Anything V2 Metric Small` | `Metric3D` | `UniDepth` |
| :--- | :--- | :--- | :--- |
| **Kiến trúc cốt lõi** | Vision Transformer (ViT-Small backbone) | Deep Metric ResNet/Swin | Universal Monocular Depth Backbone |
| **Đặc tính sản phẩm** | Mỏng nhẹ, suy luận siêu nhanh, tốn ít VRAM | Độ chính xác mét cao, nhạy với camera intrinsics | Ước lượng độ sâu và camera parameters đồng thời |
| **Đơn vị đầu ra** | Mét (Metric depth $Z > 0$) | Mét (Metric depth $Z > 0$) | Mét (Metric depth $Z > 0$) |
| **Đóng góp trong ADAS Pipeline** | Cấu hình **`Fast / Balanced Pipeline`** | Cấu hình **`Accurate Pipeline`** | Cấu hình **`Universal / Proposed Pipeline`** |

### Nguyên tắc Đánh giá Standalone Depth Metrics (Tiêu chuẩn KITTI):
- **`AbsRel` (Absolute Relative Error)**: $\frac{1}{N} \sum \frac{|d - \hat{d}|}{d^*}$ (chỉ số sai số tỷ lệ cơ bản).
- **`SqRel` (Squared Relative Error)**: $\frac{1}{N} \sum \frac{(d - \hat{d})^2}{d^*}$.
- **`RMSE` (Root Mean Squared Error)**: $\sqrt{\frac{1}{N} \sum (d - \hat{d})^2}$ (nhạy với các sai số lớn).
- **`RMSE-log`**: $\sqrt{\frac{1}{N} \sum (\log d - \log \hat{d})^2}$.
- **$\delta_1, \delta_2, \delta_3$**: Tỷ lệ pixel thỏa mãn $\max(\frac{d}{\hat{d}}, \frac{\hat{d}}{d}) < 1.25^i$ với $i \in \{1, 2, 3\}$.

---

## 2. SO SÁNH 4 THUẬT TOÁN ƯỚC LƯỢNG THỜI GIAN VA CHẠM (TTC METHODS)

TTC (Time-to-Collision) được tính từ lịch sử khoảng cách $d(t)$ của đối tượng: $TTC = \frac{d(t)}{v_{closing}}$, với $v_{closing} = -\frac{dd}{dt}$.

| Thuật toán TTC | Nguyên lý Toán học | Ưu điểm cốt lõi | Nhược điểm |
| :--- | :--- | :--- | :--- |
| **`finite_difference`** | $v_{closing} = -\frac{d_k - d_{k-1}}{t_k - t_{k-1}}$ | Đơn giản, không tốn tính toán | Rất nhạy với nhiễu Bounding Box & Depth jitter |
| **`linear_regression`** | Least-squares slope trên cửa sổ thời gian | Làm mịn nhiễu ngẫu nhiên nhỏ | Chậm đáp ứng khi xe phanh gấp đột ngột |
| **`theil_sen`** | Median của tất cả các cặp độ dốc $(d_j - d_i)/(t_j - t_i)$ | **Kháng nhiễu Outlier cực tốt** (tới 29% outliers) | Tốn độ phức tạp $O(N^2)$ tính toán |
| **`kalman_constant_velocity`** | Lọc Kalman 1-D trạng thái vị trí & vận tốc | Làm mịn chuỗi thời gian, dự báo trạng thái | Cần chỉnh tham số nhiễu quá trình $Q$ & đo $R$ |

### Quy tắc xử lý TTC Null (`not_closing`):
- Khi $v_{closing} \le 0.05\text{ m/s}$ (đối tượng đi ra xa hoặc di chuyển cùng tốc độ), thuật toán bắt buộc trả về `ttc_seconds = None` với mã lý do `reason = "not_closing"`.

---

## 3. PHÂN LOẠI MỨC ĐỘ CẢNH BÁO VA CHẠM (WARNING CLASSIFICATION)

Hàm `classify_warning` phân loại rủi ro dựa trên khoảng cách $d$ và $TTC$:
- **`warning` (Đỏ - Cảnh báo nguy hiểm)**: Nếu $d \le 3.0\text{m}$ (Emergency Distance) HOẶC $TTC \le 1.5\text{s}$.
- **`caution` (Vàng - Thận trọng)**: Nếu $1.5\text{s} < TTC \le 3.0\text{s}$.
- **`safe` (Xanh - An toàn)**: Đối tượng ngoài đường đi của xe (`in_ego_path = False`), đối tượng không tiến lại gần (`TTC = None`), hoặc $TTC > 3.0\text{s}$.

---

## 4. Ý NGHĨA TRONG ĐỒ ÁN KLTN ADAS

Ma trận $3 \text{ Depth Models} \times 4 \text{ TTC Methods} = 12 \text{ tổ hợp}$ giúp nhóm tìm ra điểm cân bằng tối ưu giữa **Độ chính xác cảnh báo (Warning Precision/Recall)**, **Thời gian cảnh báo sớm (Warning Lead Time)** và **Độ trễ thời gian thực (End-to-End Latency $\le 33\text{ms}$ trên RTX 4060)**.
