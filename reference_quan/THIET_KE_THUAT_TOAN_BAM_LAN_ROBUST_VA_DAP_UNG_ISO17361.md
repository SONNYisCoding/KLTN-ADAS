# THIẾT KẾ THUẬT TOÁN BÁM LÀN MẠNH MẼ (ROBUST LANE TRACKING) & ĐÁP ỨNG TIÊU CHUẨN ISO 17361
## Báo Cáo Phân Tích Kỹ Thuật, Đối Chuẩn Khoa Học & Thiết Kế Kiến Trúc Module Chuẩn Hóa - Phân Hệ 2 ADAS

---

### TÓM TẮT ĐIỀU HÀNH (EXECUTIVE SUMMARY)

Tài liệu này là đặc tả kỹ thuật và cơ sở lý thuyết chuẩn mực của **Phân hệ 2: Phát hiện Làn đường & Cảnh báo Chệch làn (Lane Detection & LDW)** thuộc Hệ thống Trợ lái Nâng cao (ADAS). 

Dựa trên kết quả thực nghiệm đối soát trực quan từ video Replay 834 khung hình (`replay_master_pipeline_demo.mp4`) và tệp dữ liệu nhật ký khung hình (`pipeline_replay_frames.jsonl`) thu được từ bộ dữ liệu KITTI Tracking (3 chuỗi: `0000` = 154f, `0001` = 447f, `0002` = 233f), hệ thống đã chỉ ra những tồn tại cốt lõi của thuật toán cũ:
1. Tỷ lệ cảnh báo lệch làn sai quá lớn (306/834 khung hình, chiếm 36.7% thời lượng, trong khi trạng thái an toàn chỉ đạt 9.0%).
2. Hiện tượng vạch làn chĩa lên trời do giải mã vượt quá đường chân trời quang học.
3. Hiện tượng hành lang xe chủ bị co rúm thành thảm xanh 24 pixel (chiều cao chỉ 24 px) do nhận diện mẩu rác vạch đứt quãng trên đường không vạch.
4. Hiện tượng đóng băng bộ lọc thời gian khi xe chủ tránh chướng ngại vật (độ lệch tâm đạt -1.20m hoặc +0.95m bị bộ lọc từ chối cập nhật).
5. Hiện tượng vặn xoắn hình học Parabol/B-Spline tạo góc nhọn đâm ngang ngã tư (bán kính cong ảo R = 63m).

Nhằm khắc phục triệt để các hạn chế trên, tài liệu này thiết lập:
- Quy chuẩn hóa theo tiêu chuẩn quốc tế **ISO 17361:2019** về cảnh báo chệch làn đường (LDW).
- Quy trình xử lý khép kín **10 bước logic** từ tiếp nhận ảnh thô đến kết xuất HUD hiển thị.
- Đặc tả toán học và kiến trúc các hàm xử lý trong **Cell 6** (Logic thuật toán phân hệ) và **Cell 7** (Kiến trúc tách rời hai pha Benchmark & Render HUD).

---

### PHẦN I: PHÂN TÍCH THỰC NGHIỆM VÀ NGUYÊN NHÂN GỐC RỄ CÁC LỖI TRONG VIDEO BASELINE

Đối soát dữ liệu 834 khung hình trích xuất từ tệp `pipeline_replay_frames.jsonl` cho thấy các lỗi kỹ thuật cụ thể:

```
+----------------------------------------------------------------------------------------------------+
|                THỐNG KÊ PHÂN BỐ TRẠNG THÁI LDW TRÊN 834 KHUNG HÌNH THỰC NGHIỆM                    |
+----------------------------------------------------------------------------------------------------+
|  Trạng thái ghi nhận trong Log cũ   |  Số lượng frames  |  Tỷ lệ %  |  Đánh giá kỹ thuật ADAS     |
+-------------------------------------+-------------------+-----------+------------------------------+
|  WARNING_RIGHT (Cảnh báo đỏ phải)   |    183 frames     |   21.9%   |  Báo động sai (False Alert)  |
|  WARNING_LEFT (Cảnh báo đỏ trái)    |    123 frames     |   14.8%   |  Báo động sai (False Alert)  |
|  CAUTION (Cảnh báo vàng áp sát mép) |    294 frames     |   35.3%   |  Dao động do nhiễu lề đường  |
|  SAFE (Trạng thái xe chạy an toàn)  |     75 frames     |    9.0%   |  Quá thấp so với thực tế     |
|  STANDBY / UNMARKED                 |    159 frames     |   19.0%   |  Chưa bao phủ hết ngã tư     |
+-------------------------------------+-------------------+-----------+------------------------------+
|  TỔNG CỘNG                          |    834 frames     |  100.0%   |  36.7% BÁO ĐỘNG ĐỎ SAI       |
+-------------------------------------+-------------------+-----------+------------------------------+
```

#### 1. Lỗi vạch chĩa lên trời và đâm vào nóc nhà (Skyward Projection)
- **Biểu hiện**: Trên video replay, tại các đoạn đường thẳng (Sequence 0001, 0002), hai vạch màu xanh lá hoặc vàng kéo dài vượt qua ranh giới mặt đường, đâm thẳng lên ngọn cây và tòa nhà phía chân trời.
- **Nguyên nhân gốc rễ**: 
  + Camera KITTI P2 có tâm quang học trục dọc là `c_v = 172.8 px`.
  + Thuật toán cũ cho phép điểm neo của vạch kéo dài đến `y_norm = 0.507` (tương đương `y_px = 190.1 px`), chỉ cách chân trời quang học 17.3 pixels.
  + Theo mô hình phối cảnh lỗ kim, khi `dy = y_px - c_v` tiến sát 0, chiều sâu Z tiến tới vô cực (`Z > 80m`). Tại cự ly này, chỉ cần một sai số 1 pixel trên ảnh 2D sẽ bị phóng đại thành sai số hàng chục mét trên không gian 3D, khiến đường cong Parabol bị uốn cong ngược lên nền trời.
- **Giải pháp**: Khóa trần tầm nhìn quang học tiếp đất tại `y_min = 215.0 px` (cách chân trời ít nhất `42.2 px`, tương ứng cự ly vật lý tối đa `Z_max ≈ 28.2 mét`).

#### 2. Lỗi "thảm xanh 24 pixel" trên đường không vạch (24-Pixel Carpet)
- **Biểu hiện**: Tại Sequence 0000 (khung hình 001 đến 080), mặt đường hoàn toàn không có vạch kẻ sơn (Unmarked Urban Street). Tuy nhiên, trên video xuất hiện một dải thảm màu xanh lá cây cụt ngủn, chỉ cao vỏn vẹn 24 pixels (`y` từ 304 px đến 328 px), nằm lọt thỏm trước đầu xe và giật cục liên tục.
- **Nguyên nhân gốc rễ**:
  + Mạng UFLDv2 bắt nhầm các vệt dầu loang, rãnh nứt bê tông hoặc bóng râm gờ đá có chiều dài rất ngắn (chỉ 15 điểm neo).
  + Thuật toán cũ chỉ kiểm tra điều kiện thô sơ `len(pts) >= 3` mà không kiểm tra độ trải dài chiều dọc (`vertical span: dy = y_max - y_min`). Khi `dy` chỉ đạt 24 pixels, thuật toán vẫn coi là một vạch sơn hợp lệ và vẽ hành lang, tạo ra ảo ảnh thị giác cụt ngủn.
- **Giải pháp**: Thiết lập ngưỡng bao phủ chiều dọc tối thiểu `dy_span >= 0.35` (tương đương tối thiểu 131 pixels trên ảnh KITTI, tương ứng độ dài tối thiểu 32 điểm neo). Nếu không đạt, lập tức chuyển sang chế độ hành lang xe chủ tiêu chuẩn.

#### 3. Lỗi kẹp chướng ngại vật làm lệch vạch và đóng băng bộ lọc Kalman (Lockout Freeze)
- **Biểu hiện**: Tại Sequence 0001 (khung hình 050 đến 120), khi xe đi qua đoạn có dãy ô tô đỗ bên phải lề đường, vạch xanh bên phải bị co thắt đột ngột, toàn bộ hành lang bị kéo lệch hẳn sang trái. Sau đó, xe tiếp tục đi thẳng nhưng cảnh báo đỏ `WARNING_LEFT` bị treo cứng suốt hơn 100 khung hình liên tiếp.
- **Nguyên nhân gốc rễ**:
  + Cơ chế cũ dùng hàm `clamp_corridor_with_parked_obstacles` can thiệp thô bạo vào tọa độ vạch đường thật: Khi xe đỗ ở lề đường, thuật toán ép vạch phải thụt vào trong lòng đường.
  + Việc bẻ cong vạch khiến tâm làn tính toán bị trôi dạt mạnh sang trái (`d_offset` nhảy vọt lên -1.20m).
  + Bộ lọc Kalman trong `TemporalLaneTracker` có điều kiện an toàn: `if abs(d_meas - d_pred) < gate_thresh (0.45m): update() else: reject()`. Vì sai số vượt quá 0.45m, Kalman từ chối cập nhật vĩnh viễn (Lockout Freeze), khiến hệ thống bị treo ở trạng thái cảnh báo chệch làn sai.
- **Giải pháp**: 
  + **Tách rời tuyệt đối hai khái niệm**: Vạch làn đường (`lane markings`) và Hành lang lưu thông an toàn (`safe drivable corridor`). Vạch sơn đường giữ nguyên vẹn tọa độ hình học do mô hình phát hiện. Chướng ngại vật chỉ dùng để thu hẹp vùng lưu thông an toàn cho cảnh báo va chạm, tuyệt đối không dùng để bẻ vạch sơn và không dùng để tính độ lệch tâm bánh xe.
  + Tích hợp cơ chế tự phục hồi đồng bộ (Self-Resynchronization) trong bộ lọc thời gian khi sai số kéo dài quá 3 khung hình.

#### 4. Lỗi vặn xoắn hình học và cảnh báo góc cua giả tại ngã tư (Intersection Kinking)
- **Biểu hiện**: Tại Sequence 0002 (khung hình 140 đến 180), xe di chuyển qua ngã tư giao lộ. Trên video, vạch làn bỗng nhiên bị bẻ gập ngang một góc 90 độ, còi báo động hiển thị `CURVE CAUTION (R = 63m)` và `WARNING_LEFT` đỏ rực.
- **Nguyên nhân gốc rễ**:
  + Tại ngã tư, vạch kẻ dọc bị ngắt quãng hoàn toàn, nhưng xuất hiện các vạch sang đường cho người đi bộ (vạch ngang) hoặc gờ phân cách đảo giao thông.
  + Mạng nơ-ron bắt nhầm các điểm nằm ngang này. Khi khớp đa thức Parabol bậc 2 tự do mà không có ràng buộc độ dốc, hệ số cong `a` tăng vọt, bán kính cong tính theo công thức `R = 0.5 / |a|` sụt giảm xuống còn 63 mét.
- **Giải pháp**:
  + Áp dụng bộ lọc độ dốc không gian: Loại bỏ toàn bộ các điểm có `|dx/dy| > 0.85` (vạch nằm ngang).
  + Khi điểm neo bắt đầu ở cao độ quá xa (`y_min > 0.68`), xác định đây là vạch ngã tư, kích hoạt chế độ quán tính đi thẳng và chuyển trạng thái LDW sang `STANDBY (INTERSECTION)`.

---

### PHẦN II: NGUYÊN LÝ THIẾT KẾ ADAS CÔNG NGHIỆP & TIÊU CHUẨN QUỐC TẾ ISO 17361

#### 2.1. Quy Định Cốt Lõi Của Tiêu Chuẩn Quốc Tế ISO 17361:2019
Tiêu chuẩn ISO 17361 quy định các yêu cầu kỹ thuật và quy trình thử nghiệm đối với Hệ thống Cảnh báo Chệch làn đường (Lane Departure Warning Systems - LDW):

1. **Phạm vi áp dụng của Cảnh báo Chệch làn (Clause 5.2 - Operational Requirements)**:
   - Cảnh báo chệch làn chỉ được phép phát ra khi xe đang lưu thông trên các đoạn đường có vạch sơn kẻ đường rõ ràng, có thể nhận diện được (Visible Lane Markings).
   - Điểm đánh giá độ lệch bánh xe phải được đo tại **mặt phẳng tiếp đất của trục bánh xe trước** (Front Axle Contact Plane), tương ứng với vị trí `y_eval = H - 30 px` trên ảnh.
   
2. **Quy tắc ức chế cảnh báo (Warning Suppression & Standby Modes - Clause 5.4)**:
   - Hệ thống BẮT BUỘC phải tự động ức chế cảnh báo (Suppression / Standby Mode) trong các tình huống sau:
     + Khi xe lưu thông trong khu vực giao lộ, ngã ba, ngã tư (Intersections / Junctions).
     + Khi xe di chuyển trên đường không có vạch sơn kẻ đường (Unmarked Roads / Rural Streets).
     + Khi bán kính cong của đường quá nhỏ hoặc xe đang thực hiện chuyển làn chủ động có xi-nhan.
   - Khi ở trạng thái Standby, màn hình hiển thị màu trung tính (xanh lam, xám nhạt hoặc trắng), cấm tuyệt đối việc kích hoạt còi và thông báo đỏ `DEPARTURE ALERT`.

#### 2.2. Phân Định Minh Bạch: Vạch Sơn Đường vs. Hành Lang Xe Chủ
Trong các hệ thống ADAS công nghiệp (như Mobileye EyeQ, Tesla Autopilot, comma.ai openpilot), hệ thống phân tách rõ hai tầng thông tin:

1. **Tầng Thực Thể Hạ Tầng (Infrastructure Layer - Lane Markings)**:
   - Là các vạch sơn nhân tạo cố định trên mặt đường (Làn 1 trái, Làn 2 phải).
   - Tọa độ hình học của vạch phản ánh hiện trạng hạ tầng giao thông. Độ lệch tâm xe `d_offset` phục vụ tính năng Cảnh báo Chệch làn LDW **BẮT BUỘC PHẢI TÍNH TỪ VẠCH SƠN NÀY**.
   - Nếu không có vạch sơn hạ tầng: `LDW = STANDBY`.

2. **Tầng Hành Lang Chuyển Động (Kinematic Driving Corridor Layer - Ego Path)**:
   - Là không gian an toàn ước lượng mà thân xe sẽ đi qua trong 2 đến 3 giây tiếp theo.
   - Trên đường không vạch hoặc ngã tư, hành lang này được chiếu thẳng theo trục tâm xe và hướng lái với bề rộng tiêu chuẩn 3.5 mét.
   - Khi có xe đỗ tĩnh ở lề đường, hành lang lưu thông an toàn bị co hẹp lại để cảnh báo va chạm (Forward Collision Warning - FCW), nhưng không làm biến dạng vạch sơn hạ tầng.

---

### PHẦN III: QUY TRÌNH XỬ LÝ LOGIC CHI TIẾT 10 BƯỚC THEO TỪNG TRƯỜNG HỢP HIỆN TRƯỜNG

Quy trình xử lý khép kín của Phân hệ 2 được chuẩn hóa thành chuỗi 10 bước tuần tự:

```
+----------------------------------------------------------------------------------------------------+
|                      SƠ ĐỒ QUY TRÌNH 10 BƯỚC XỬ LÝ PHÂN HỆ 2 (LANE DETECTION & LDW)                |
+----------------------------------------------------------------------------------------------------+
|  [Bước 1] Tiếp nhận Frame ảnh gốc BGR (1242 x 375) & Khởi tạo Bộ đếm Thời gian GPU Synchronize    |
|                                     │                                                              |
|  [Bước 2] Tiền xử lý Tensor: Cắt 40% Bầu trời (y >= 150px) -> Resize (320, 1600) -> Chuẩn hóa FP16 |
|                                     │                                                              |
|  [Bước 3] Suy luận Mô hình UFLDv2-ResNet18 Thuần PyTorch (FP16 Tensor Cores, Latency ~4.5ms)       |
|                                     │                                                              |
|  [Bước 4] Giải mã Neo Lai (Hybrid Anchor Decoding) -> Trả về Dictionary 4 Làn: {0, 1, 2, 3}        |
|                                     │                                                              |
|  [Bước 5] Cắt gọt Chân trời Tiếp đất Vật lý: Khóa trần y_top >= 215.0 px (53 Hàng neo mặt đất)    |
|                                     │                                                              |
|  [Bước 6] Cổng Kiểm Định Hình Học: |dx/dy| <= 0.85, dy_span >= 0.35 (len >= 32), Vùng nắp ca-pô    |
|                                     │                                                              |
|  [Bước 7] Phân luồng 4 Kịch bản Hiện trường (Dual Lines / Single Line / Intersection / Unmarked)   |
|                                     │                                                              |
|  [Bước 8] Kẹp Biên An Toàn Vật Cản Độc Lập (Tách rời vạch sơn và hành lang lưu thông)              |
|                                     │                                                              |
|  [Bước 9] Bộ Lọc Thời Gian Thích Nghi & Động Học Lệch Làn ISO 17361 (Self-Resync, 5-frame FIFO)   |
|                                     │                                                              |
|  [Bước 10] Đóng gói Hợp đồng Bất biến v1.0.0 (JSONL) & Tách Rời Pha Render Video HUD Độc Lập       |
+----------------------------------------------------------------------------------------------------+
```

#### Bước 1: Tiếp nhận Khung hình Thô & Khởi tạo Cơ chế Đo đạc GPU
- **Đầu vào**: Khung hình màu định dạng OpenCV BGR kích thước chuẩn KITTI: `W = 1242 px`, `H = 375 px`.
- **Cơ chế đo thời gian thuần**: Khởi tạo sự kiện CUDA hoặc đồng bộ phần cứng:
  `torch.cuda.synchronize()`
  `t_start = time.perf_counter()`
- Đảm bảo đo đạc thuần túy thời gian xử lý AI trên GPU, tách biệt hoàn toàn khỏi thời gian đọc/ghi ổ đĩa và mã hóa video.

#### Bước 2: Tiền xử lý Tensor Đầu vào (Input Tensor Preprocessing)
- **Bản chất kỹ thuật**: Mạng UFLDv2 ResNet-18 được huấn luyện trên CULane với kích thước ảnh `1600 x 320 px` (chiều cao 320 px tương ứng với phần dưới nắp ca-pô lên đến chân trời, loại bỏ phần bầu trời).
- **Thực thi**:
  1. Cắt bỏ 40% phần trên của ảnh KITTI (bầu trời và tán cây): Lấy vùng ảnh từ `y = 150 px` đến `y = 375 px` (chiều cao còn lại `225 px`).
  2. Thay đổi kích thước (Resize bilinear) vùng cắt về đúng chuẩn `(width=1600, height=320)`.
  3. Chuyển đổi hệ màu BGR sang RGB, chuẩn hóa ImageNet:
     `mean = [0.485, 0.456, 0.406]`, `std = [0.229, 0.224, 0.225]`.
  4. Đưa lên GPU dưới định dạng FP16 (`torch.float16`) để tối ưu hóa Tensor Cores trên GPU Turing T4.

#### Bước 3: Suy luận Mô hình UFLDv2-ResNet18 Thuần PyTorch
- **Thực thi**: Chạy forward pass trực tiếp trên mạng nơ-ron thuần PyTorch không phụ thuộc thư viện ngoài:
  `with torch.no_grad():`
  `    loc_row, loc_col, exist_row, exist_col = model(input_tensor)`
- **Đầu ra trích xuất trực tiếp từ GPU**:
  - `loc_row`: Tensor kích thước `[1, 200, 72, 4]` (200 ô rời rạc, 72 hàng neo ngang, 4 làn).
  - `loc_col`: Tensor kích thước `[1, 100, 81, 4]` (100 ô rời rạc, 81 cột neo dọc, 4 làn).
  - `exist_row`: Tensor xác suất tồn tại `[1, 2, 72, 4]`.
  - `exist_col`: Tensor xác suất tồn tại `[1, 2, 81, 4]`.
- Thời gian suy luận GPU thuần đạt xấp xỉ `4.5 ms` trên GPU T4.

#### Bước 4: Giải mã Neo Lai (Hybrid Anchor Decoding) & Khóa Chặt Danh Tính Làn
- **Quy tắc bất biến Rule 5.14 trong AGENTS.md**:
  1. **Khóa danh tính làn dạng Từ điển**: Trả về cấu trúc `{lane_idx: pts}` với `lane_idx in {0, 1, 2, 3}`:
     - `Làn 0`: Làn biên ngoài bên trái (Left-outer) -> Giải mã qua Cột neo `loc_col[:, :, :, 0]`.
     - `Làn 1`: Làn chủ bên trái xe (Left-ego) -> Giải mã qua Hàng neo `loc_row[:, :, :, 1]`.
     - `Làn 2`: Làn chủ bên phải xe (Right-ego) -> Giải mã qua Hàng neo `loc_row[:, :, :, 2]`.
     - `Làn 3`: Làn biên ngoài bên phải (Right-outer) -> Giải mã qua Cột neo `loc_col[:, :, :, 3]`.
  2. **Thứ tự điểm neo chuẩn CULane (Canonical Anchor Order)**:
     - Sắp xếp theo chiều tung độ tăng dần từ chân trời xuống nắp ca-pô:
       `lane_pts.sort(key=lambda p: p[1], reverse=False)`.
     - Điểm đầu tiên `pts[0]` luôn có tung độ `y` nhỏ nhất (gần chân trời), điểm cuối cùng `pts[-1]` có tung độ `y` lớn nhất (sát nắp ca-pô).
  3. **Giải mã tọa độ dưới-pixel (Soft-Argmax Sub-Pixel Decoding)**:
     - Áp dụng Softmax trên dải 200 ô định vị để tính kỳ vọng toán học của tọa độ hoành độ `x`, đạt độ chính xác dưới-pixel mượt mà, loại bỏ hiện tượng răng cưa bậc thang.

#### Bước 5: Cắt gọt Chân trời Tiếp đất Vật lý (Physical Ground Horizon Cutoff)
- **Bản chất vật lý**: Camera KITTI P2 có tâm quang học `c_v = 172.8 px`. Các hàng neo có tung độ pixel `y_px <= 214 px` (tương đương `y_norm < 0.573`) có cự ly mặt đất `Z > 30 mét`, nơi các vạch sơn đã quy tụ sát điểm tụ và nhiễu pixel bị khuếch đại nghiêm trọng.
- **Quy tắc lọc**:
  - Khóa trần tầm nhìn tiếp đất tại `y_min = 215.0 px`.
  - Trên lưới 72 hàng neo của UFLDv2, loại bỏ 19 hàng neo trên cao (`Idx = 0` đến `Idx = 18`), chỉ giữ lại **53 hàng neo tiếp đất thực tế** (`Idx = 19` đến `Idx = 71`, tương ứng `y_px` từ 215 px đến 375 px).
  - Mọi điểm neo có `y_px < 215.0 px` đều bị loại bỏ, triệt tiêu 100% hiện tượng vạch chĩa lên bầu trời.

#### Bước 6: Cổng Kiểm Định Hình Học & Vùng Bao Phủ (Geometric Plausibility Gating)
Mỗi làn đường trong từ điển được kiểm định qua 3 bộ lọc khắt khe:
1. **Bộ lọc độ dốc không gian (`filter_spatial_lateral_drift`)**:
   - Vạch kẻ đường nhìn từ góc phối cảnh xe luôn có phương gần như thẳng đứng.
   - Với mỗi cặp điểm neo liên tiếp, tỷ số biến thiên hoành độ so với tung độ phải thỏa mãn:
     `|dx| / max(1, dy) <= 0.85` (tương đương góc lệch so với phương thẳng đứng không vượt quá ~40 độ).
   - Nếu vi phạm, loại bỏ điểm neo hoặc kẹp về tiếp tuyến cho phép, triệt tiêu hiện tượng bắt nhầm vạch sang đường nằm ngang ở ngã tư.
2. **Bộ lọc độ trải dài chiều dọc (Vertical Span Coverage)**:
   - Một vạch sơn hợp lệ của làn đường xe chạy phải kéo dài trên một cự ly quan sát tối thiểu:
     `dy_span = y_max - y_min >= 0.35` (tương đương tối thiểu 131 pixels trên ảnh KITTI).
     `num_points >= 32` điểm neo.
   - Loại bỏ triệt để các mảnh rác vạch đứt quãng chỉ dài 10-15 điểm neo (nguyên nhân gây ra lỗi thảm xanh 24 pixel).
3. **Cổng không gian nắp ca-pô (Hood Spatial Gating)**:
   - Điểm chân vạch tại đáy ảnh (`y = 1.0` hoặc `y = 375 px`) phải nằm trong phạm vi lòng đường hợp lý:
     Vạch trái Làn 1: `350 px <= x_bottom <= 620 px`.
     Vạch phải Làn 2: `600 px <= x_bottom <= 1050 px`.
   - Các vạch xuất hiện ngoài phạm vi này (như gờ vỉa hè ở mép ảnh `x > 1150 px`) bị loại bỏ ngay từ cổng lọc.

#### Bước 7: Phân Luồng 4 Kịch Bản Hiện Trường (4-Scenario Routing Engine)
Dựa trên tính hợp lệ của hai vạch chủ Làn 1 và Làn 2 sau khi qua cổng lọc, hệ thống điều hướng xử lý theo 4 kịch bản chuyên biệt:

```
+----------------------------------------------------------------------------------------------------+
|                                    BẢNG ĐIỀU HƯỚNG 4 KỊCH BẢN HIỆN TRƯỜNG                          |
+----------------------------------------------------------------------------------------------------+
| Kịch bản | Điều kiện nhận diện                        | Cơ chế khôi phục & xử lý | Trạng thái LDW  |
+----------+--------------------------------------------+--------------------------+-----------------+
| KỊCH BẢN A: Cả Làn 1 và Làn 2 đều hợp lệ              | Khớp Parabol bậc 2 cho   | Cho phép đánh   |
| (Dual Real  Bề rộng làn: 2.5m <= W <= 4.5m            | cả 2 vạch; làm mượt      | giá SAFE/       |
|  Lines)    (300 px <= W_px <= 550 px tại đáy)         | phối cảnh về chân trời   | CAUTION/ALERT   |
+----------+--------------------------------------------+--------------------------+-----------------+
| KỊCH BẢN B: Chỉ có 1 vạch hợp lệ (Làn 1 hoặc Làn 2)   | Kiểm tra mũi tên rẽ;     | Cho phép đánh   |
| (Single Real Kiểm tra khoảng cách: W < 2.2m (Loại trừ)| Chiếu biên ảo song song  | giá SAFE/       |
|  Line)     Vạch còn lại mất do mòn/bị che khuất       | cách 3.5m theo phối cảnh | CAUTION/ALERT   |
+----------+--------------------------------------------+--------------------------+-----------------+
| KỊCH BẢN C: Xe đi vào ngã tư giao lộ                  | Khóa hành lang quán tính | STANDBY         |
| (Inter-     Vạch dọc mất, y_min > 0.68, xuất hiện     | đi thẳng theo trục xe;   | (INTERSECTION)  |
|  section)   vạch ngang người đi bộ                    | duy trì hướng lái cũ     | (Ức chế cảnh báo)|
+----------+--------------------------------------------+--------------------------+-----------------+
| KỊCH BẢN D: Đường đô thị không vạch sơn               | Thiết lập hành lang xe   | STANDBY         |
| (Unmarked   Cả hai vạch đều không thỏa mãn            | chủ chuẩn 3.5m đối xứng  | (UNMARKED ROAD) |
|  Road)      độ bao phủ chiều dọc (dy_span < 0.35)     | qua tâm quang học c_u    | (Ức chế cảnh báo)|
+----------------------------------------------------------------------------------------------------+
```

- **Chi tiết Kịch bản B (Ghép cặp vạch ảo & Khử mũi tên chỉ hướng)**:
  + Nếu phát hiện 1 vạch thật và 1 vạch phụ có khoảng cách đáy quá hẹp (`W_bottom < 2.2m` tương đương `< 270 px`): Đây là trường hợp vạch sơn mũi tên chỉ hướng rẽ hoặc vệt vá đường nằm trong lòng làn. Hệ thống tự động loại bỏ vạch phụ hẹp này.
  + Từ vạch thật duy nhất (ví dụ Làn 1), hệ thống chiếu biên ảo đối ứng (Làn 2 ảo) theo đúng bề rộng tiêu chuẩn `W_lane = 3.5 mét` thông qua công thức phối cảnh:
    `x_R_virtual(y) = x_L_real(y) + (W_lane / h_cam) * (y_px - c_v) / W_img`.
  + Đảm bảo hai vạch luôn song song tuyệt đối trong không gian 3D và cùng quy tụ về điểm chân trời.

#### Bước 8: Kẹp Biên An Toàn Vật Cản Độc Lập (Decoupled Obstacle Clamping)
- **Nguyên lý phân tách độc lập**:
  - Vạch sơn kẻ đường (`smooth_l`, `smooth_r`) được giữ nguyên vẹn 100% tọa độ hình học từ Bước 7.
  - Hành lang lưu thông xe chạy an toàn (`corr_l`, `corr_r`) được khởi tạo ban đầu trùng với vạch sơn kẻ đường.
- **Kẹp biên khi có xe đỗ tĩnh lề đường (Narrow Street Parked Cars)**:
  - Tiếp nhận danh sách Bounding Box từ Phân hệ 1 (Tracking).
  - Lọc các xe đỗ tĩnh ở lề đường bên trái (`parked_left`) và bên phải (`parked_right`).
  - Nếu xe đỗ lấn vào lòng đường:
    `corr_l(y) = max(corr_l(y), x_max_box_left + margin)`.
    `corr_r(y) = min(corr_r(y), x_min_box_right - margin)`.
- **Hệ quả kỹ thuật**:
  - Vạch sơn kẻ đường không bị bẻ méo, độ lệch tâm xe `d_offset` tính từ vạch sơn không bị nhảy số đột ngột.
  - Hành lang an toàn `corr_l, corr_r` thu hẹp lại giúp Phân hệ 3 tính toán nguy cơ va chạm chính xác, hiển thị trực quan thông minh mà không gây lỗi khóa cứng bộ lọc.

#### Bước 9: Bộ Lọc Thời Gian Thích Nghi & Động Học Lệch Làn ISO 17361
- **Bộ nhớ đệm trung vị 5 khung hình (5-Frame FIFO Median)**:
  - Tọa độ hoành độ của vạch tại nắp ca-pô được đưa vào hàng đợi 5 khung hình gần nhất để lấy giá trị trung vị (Median), triệt tiêu hoàn toàn các bước nhảy đột biến do nhiễu gờ đá hoặc bóng cây.
- **Bộ lọc EMA Thích nghi (Adaptive Exponential Moving Average)**:
  - Hệ số làm mượt: `alpha = 0.70`.
  - Cập nhật vị trí vạch: `x_smooth = alpha * x_curr + (1 - alpha) * x_prev`.
- **Cơ chế Tự Phục Hồi Đồng Bộ (Self-Resynchronization - Anti-Lockout Guard)**:
  - Khi xe đánh lái tránh chướng ngại vật hoặc chuyển làn thật, độ lệch đo đạc `d_meas` có thể khác xa giá trị dự đoán `d_pred`.
  - Nếu sai số `|d_meas - d_pred| > 0.80m`:
    + Khung hình 1: Nghi ngờ nhiễu, sử dụng giá trị nội suy quán tính.
    + Khung hình 2: Tiếp tục ghi nhận sai số lớn, tăng biến đếm `drift_count`.
    + Khung hình >= 3: Xác định đây là chuyển động thực của xe chủ. Hệ thống kích hoạt **Hard Re-sync**, đặt lại trạng thái bộ lọc về trực tiếp giá trị đo mới, chấm dứt hoàn toàn hiện tượng treo cứng cảnh báo đỏ kéo dài hàng trăm khung hình.
- **Chính sách Cảnh báo Chệch làn LDW Chuẩn ISO 17361**:
  - Đo khoảng cách lệch tâm tại vị trí tiếp đất trục bánh xe trước `y_eval = H - 30 px = 345 px`:
    `d_center = (x_L(y_eval) + x_R(y_eval)) / 2.0 - c_u` quy đổi ra mét.
  - Ngưỡng đánh giá với xe con (bề rộng xe `W_car = 1.85m`, nửa bề rộng `0.925m`, làn đường rộng `3.50m`):
    + `|d_center| <= 0.35m`: Trạng thái `SAFE` (Màu xanh lá cây trên HUD).
    + `0.35m < |d_center| <= 0.65m`: Trạng thái `CAUTION` (Màu vàng trên HUD).
    + `|d_center| > 0.65m` (bánh xe chạm hoặc đè vạch): Kích hoạt `WARNING_LEFT` hoặc `WARNING_RIGHT` (Màu đỏ rực rỡ kèm âm thanh cảnh báo).
  - Trong Kịch bản C (Ngã tư) và Kịch bản D (Đường không vạch): Ép buộc trạng thái LDW về `STANDBY`, bảo đảm tuân thủ nghiêm ngặt Clause 5.4 của tiêu chuẩn ISO 17361.

#### Bước 10: Đóng Gói Hợp Đồng Bất Biến v1.0.0 & Tách Rời Pha Render Video
- **Pha 1 (AI Pipeline thuần GPU)**:
  - Kết xuất siêu dữ liệu từng khung hình ra tệp JSON Lines (`pipeline_replay_frames.jsonl`) tuân thủ schema bất biến:
    `frame_id`, `timestamp_s`, `subsystem_runtimes_ms` (`lane_detection_ms`, `yolo_detection_ms`, `bytetrack_ms`, `depth_anything_ms`, `ttc_engine_ms`), `ego_lane` (`left_pts`, `right_pts`, `lane_width_m`, `d_center_m`, `curvature_radius_m`), `ldw_state` (`SAFE`, `CAUTION`, `WARNING_LEFT`, `WARNING_RIGHT`, `STANDBY`).
  - Ghi nhận `peak_vram_mb` bằng lệnh `torch.cuda.max_memory_allocated() / (1024**2)`.
- **Pha 2 (Render Demo Video / HUD Độc Lập)**:
  - Đọc lại video gốc và tệp JSONL đã lưu từ Pha 1.
  - Sử dụng CPU để vẽ giao diện kính mờ (Glassmorphic HUD) 2 tầng độc lập, xuất video MP4 `replay_master_pipeline_demo.mp4`.
  - Tách bạch minh bạch trên banner: Thời gian trễ suy luận AI GPU thuần (ví dụ `24.5 ms - 40.8 FPS`) và thời gian render đồ họa hiển thị CPU (ví dụ `14.2 ms - CPU Async`).

---

### PHẦN IV: THIẾT KẾ CÁC HÀM XỬ LÝ TOÁN HỌC & ĐẶC TẢ API CHO CELL 6

Nhằm đảm bảo tính tái sử dụng tối đa và loại bỏ mã nguồn trùng lặp (DRY Principle), Phân hệ 2 chuẩn hóa 5 hàm chức năng cốt lõi cho Cell 6:

#### 1. Hàm `filter_spatial_lateral_drift(pts, max_slope_ratio=0.85)`
- **Mục đích**: Loại bỏ hiện tượng trôi ngang cục bộ, khử các đoạn gấp khúc do bóng râm hoặc vạch đi bộ sang đường nằm ngang.
- **Đặc tả thuật toán**:
  - Đầu vào: Danh sách tọa độ `pts = [(x0, y0), (x1, y1), ...]` đã sắp xếp `reverse=False` (từ chân trời xuống nắp ca-pô).
  - Duyệt tuần tự từ điểm đầu đến điểm cuối. Với mỗi bước, tính khoảng cách tung độ `dy = y_{i+1} - y_i` và độ lệch hoành độ `dx = x_{i+1} - x_i`.
  - Giới hạn độ lệch tối đa: `max_dx = max(6.0, dy * max_slope_ratio * W_img)`.
  - Nếu `|dx| * W_img > max_dx`: Ép tọa độ `x_{i+1}` về giới hạn cho phép theo tiếp tuyến độ dốc.
- **Giá trị trả về**: Danh sách điểm đã được nắn mượt độ dốc hình học.

#### 2. Hàm `select_best_ego_lanes_from_dict(decoded_lanes_dict, H_img, W_img)`
- **Mục đích**: Tiếp nhận từ điển 4 làn `{0: pts, 1: pts, 2: pts, 3: pts}`, áp dụng Cắt chân trời vật lý (`y >= 215 px`), lọc độ dốc và kiểm tra độ bao phủ chiều dọc để chọn ra cặp vạch chủ tốt nhất.
- **Đặc tả logic**:
  - Ưu tiên thẩm định Làn 1 (trái chủ) và Làn 2 (phải chủ).
  - Áp dụng `filter_spatial_lateral_drift` cho từng làn.
  - Kiểm tra điều kiện:
    `len(pts) >= 32` và `(max(y) - min(y)) >= 0.35`.
  - Xác thực vùng nắp ca-pô: Chân vạch Làn 1 phải nằm bên trái tâm xe (`x_bottom < 620 px`), chân vạch Làn 2 phải nằm bên phải tâm xe (`x_bottom > 600 px`).
- **Giá trị trả về**: Cặp danh sách điểm `(valid_left_pts, valid_right_pts, scenario_type)`.

#### 3. Hàm `couple_and_synthesize_lanes_with_canonical_matrix(valid_left, valid_right, H_img, W_img, calib_params)`
- **Mục đích**: Thực thi Kịch bản B (tạo vạch ảo song song 3.5m khi mất 1 vạch) và Kịch bản D (tạo hành lang xe chủ 3.5m khi mất cả 2 vạch) trên hệ 53 hàng neo tiếp đất.
- **Đặc tả toán học**:
  - Lưới 53 hàng neo tung độ `y_px` chạy từ 215 px đến 375 px.
  - Bề rộng phối cảnh tại mỗi hàng neo:
    `W_px(y) = (W_standard / h_cam) * (y_px - c_v)`.
    Với KITTI P2: `W_standard = 3.5m`, `h_cam = 1.65m`, `c_v = 172.8 px`.
  - Nếu chỉ có vạch trái: `x_R(y) = x_L(y) + W_px(y) / W_img`.
  - Nếu chỉ có vạch phải: `x_L(y) = x_R(y) - W_px(y) / W_img`.
  - Nếu mất cả 2 vạch: `x_L(y) = (c_u - W_px(y) / 2) / W_img`, `x_R(y) = (c_u + W_px(y) / 2) / W_img`.
- **Giá trị trả về**: Cặp vạch hoàn chỉnh `(smooth_left_pts, smooth_right_pts)`.

#### 4. Hàm `clamp_corridor_with_parked_obstacles(left_pts, right_pts, tracked_obstacles, W_img)`
- **Mục đích**: Kẹp biên độc lập cho hành lang lưu thông an toàn khi có xe đỗ tĩnh ở lề đường, bảo toàn nguyên vẹn vạch sơn kẻ đường.
- **Đặc tả logic**:
  - Sao chép tọa độ vạch sơn thành hành lang lưu thông: `corr_l = copy(left_pts)`, `corr_r = copy(right_pts)`.
  - Duyệt danh sách chướng ngại vật có vận tốc xấp xỉ 0 nằm ở lề đường.
  - Thu hẹp mép hành lang an toàn tương ứng với mép thân xe đỗ có chừa lề an toàn 1.5%.
  - Trả về riêng biệt hai cấu trúc: `lane_markings` (dùng cho LDW) và `safe_corridor` (dùng cho cảnh báo va chạm Phân hệ 3).

#### 5. Lớp `TemporalLaneTracker` (Bộ Theo Dõi Thời Gian Đa Tầng)
- **Mục đích**: Quản lý lịch sử bám làn, lọc rung giật EMA, lưu bộ nhớ đệm trung vị 5 khung hình và thực thi cơ chế tự phục hồi chống treo cứng (Anti-Lockout Re-sync).
- **Thuộc tính trạng thái**:
  - `history_x_left`: Hàng đợi deque kích thước 5.
  - `history_x_right`: Hàng đợi deque kích thước 5.
  - `drift_count`: Biến đếm số khung hình sai lệch liên tiếp.
  - `last_valid_ldw_state`: Trạng thái LDW của khung hình trước.
- **Phương thức `update(left_pts, right_pts, scenario_type)`**:
  - Tính toán độ lệch tâm bánh xe `d_center`.
  - Nếu sai số vượt ngưỡng an toàn trong 3 khung hình liên tiếp: Thực hiện Hard Re-sync.
  - Trả về bộ thông số đã làm mượt: `(smoothed_left, smoothed_right, d_offset_m, ldw_state, R_curve_m)`.

---

### PHẦN V: KIẾN TRÚC TÁCH RỜI 2 PHA & QUY CHUẨN HIỂN THỊ HUD CHO CELL 7

Nhằm tuân thủ tuyệt đối **Rule 5.11 trong AGENTS.md** về việc tách rời đo đạc hiệu năng GPU thuần và kết xuất giao diện đồ họa, Cell 7 được thiết kế theo cấu trúc hai pha độc lập:

#### 5.1. Pha 1: Trích Xuất Dữ Liệu & Đo Hiệu Năng GPU Thuần (AI Engine Benchmarking)
- Chạy trọn vẹn 100% dữ liệu thực tế (834 khung hình KITTI).
- Toàn bộ luồng xử lý thực hiện thuần túy trên GPU:
  + YOLOv10s Object Detection (FP16).
  + ByteTrack Association (Kalman 2D).
  + UFLDv2 Lane Detection (FP16 Standalone ResNet-18).
  + Depth Anything V2 Monocular Depth (FP16 Upper-bound 518px).
  + Kinematic TTC Engine.
- Đo thời gian từng phân hệ bằng `torch.cuda.synchronize()` và xuất kết quả ra file JSON Lines `pipeline_replay_frames.jsonl`.
- GPU duy trì liên tục ở xung nhịp tối đa (P-State P0), không bị gián đoạn bởi các tác vụ đồ họa CPU.

#### 5.2. Pha 2: Thiết Kế Giao Diện Kính Mờ (Glassmorphic HUD) & Render Video
Pha 2 đọc lại video gốc và file JSONL để vẽ giao diện chất lượng cao với bố cục 2 tầng:

```
+----------------------------------------------------------------------------------------------------+
|                                 THIẾT KẾ BANNER HUD TRÊN KHUNG HÌNH DEMO                           |
+----------------------------------------------------------------------------------------------------+
| [TẦNG 1: HIỆU NĂNG THỜI GIAN THỰC ĐỘC LẬP]                                                        |
| AI Pipeline E2E Latency: 24.5ms (40.8 FPS)  |  Det: 4.8ms | Track: 1.2ms | Lane: 4.5ms | ...       |
| Display/Render Overhead: 14.2ms (CPU Async) |  Peak VRAM: 1,428 MB (T4 P0 Boost)                  |
+----------------------------------------------------------------------------------------------------+
| [TẦNG 2: TRẠNG THÁI AN TOÀN ADAS & TIÊU CHUẨN ISO 17361]                                          |
| SCENARIO: DUAL_LANE_CITY  |  LDW: [ SAFE ] (Offset: +0.08m)  |  ROAD R: 450m  |  TTC MIN: 4.2s     |
+----------------------------------------------------------------------------------------------------+
|                                                                                                    |
|           [Vật thể lọt vào làn: Khung VÀNG/ĐỎ kèm khoảng cách mét Z và TTC]                        |
|                                                                                                    |
|                  /                                             \                                   |
|                 /        [VÙNG HÀNH LANG LƯU THÔNG XANH LAM]     \                                 |
|                /                                                   \                               |
|               / [Vạch sơn thật: Nét liền]  [Vạch ảo: Nét đứt song song]\                           |
|              /                                                           \                         |
+----------------------------------------------------------------------------------------------------+
```

- **Màu sắc chỉ báo an toàn chuẩn mực**:
  - `SAFE`: Màu xanh ngọc lục bảo (Emerald Green `#00FF7F`), hiển thị khi xe chạy ổn định giữa làn.
  - `CAUTION`: Màu vàng cam hổ phách (Amber `#FFA500`), hiển thị khi xe chớm áp sát mép vạch 15-30 cm.
  - `WARNING_LEFT` / `WARNING_RIGHT`: Màu đỏ rực rỡ (`#FF0000`), hiển thị kèm viền nhấp nháy khi bánh xe đè lên vạch.
  - `STANDBY (INTERSECTION)` / `STANDBY (UNMARKED)`: Màu xanh dương dịu (`#1E90FF`), hiển thị khi xe qua giao lộ hoặc đường không vạch, khẳng định tính tuân thủ tiêu chuẩn ISO 17361.
- **Hiển thị vật thể thông minh**:
  - Xe đỗ tĩnh ở lề đường nằm ngoài làn lưu thông hiển thị khung màu xanh lá nhạt (Neutral Safe).
  - Chỉ các chướng ngại vật thực sự nằm trong hành lang di chuyển mới được dán nhãn `[IN-LANE]`, hiển thị cự ly mét Z và giá trị thời gian va chạm TTC chính xác.

---

### PHẦN VI: THIẾT KẾ HỆ THỐNG THÔNG SỐ HIỆU CHUẨN ĐA HỒ SƠ `spec_setup.yaml` (PROFILES: KITTI, CULANE & VIETNAM CUSTOM DASHCAM)

Nhằm đảm bảo tính độc lập tối đa giữa mã nguồn thuật toán và các thông số vật lý thay đổi theo hiện trường (loại xe, độ phân giải camera, góc đặt camera, tiêu chuẩn làn đường quốc gia), toàn bộ hệ thống bám làn và cảnh báo chệch làn ADAS chuyển dịch sang cơ chế cấu hình tập trung bằng file YAML đa hồ sơ: `spec_setup.yaml`.

#### 6.1. Bảng Đối Chuẩn Kỹ Thuật: KITTI vs. CULane vs. Camera Hành Trình Thực Tế (Vietnam Custom Dashcam)

| Hạng mục thông số | Ý nghĩa vật lý / Kỹ thuật | Cấu hình KITTI Tracking (Replay) | Cấu hình CULane (Benchmark) | Cấu hình Camera Hành Trình Thực Tế (Vietnam Dashcam) |
| :--- | :--- | :---: | :---: | :---: |
| **Độ phân giải gốc (`W x H`)** | Kích thước frame ảnh camera | `1242 x 375 px` (tỷ lệ dẹp) | `1640 x 590 px` (chuẩn CULane) | `1920 x 1080 px` (Full HD 16:9 phổ biến) |
| **Vị trí lắp đặt camera** | Giá đỡ vật lý | Giá nóc xe (Roof Rack) | Trong xe sau gương chiếu hậu | Trong xe sát kính chắn gió giữa xe |
| **Chiều cao camera `h_cam`** | Khoảng cách tới mặt đường | `1.65 mét` | `1.28 mét` | `1.35 mét` (chuẩn xe con 4-7 chỗ) |
| **Khoảng lùi cản trước** | Cự ly camera tới mép đầu xe | `1.80 mét` | `1.30 mét` | `1.40 mét` |
| **Đường chân trời `c_v`** | Tâm quang học trục dọc | `172.85 px` (`46.1% H`) | `262.50 px` (`44.5% H`) | `518.40 px` (`48.0% H` sau khi cân chỉnh) |
| **Khóa trần tiếp đất `y_min`** | Giới hạn không chĩa lên trời | `215.0 px` (cách chân trời 42px)| `286.0 px` (Idx = 63) | `580.0 px` (cách chân trời ~60px) |
| **Cắt bỏ bầu trời `crop_top`**| Cắt ảnh trước khi nạp model | Cắt `y < 150 px` (chiều cao 225) | Cắt `y < 270 px` (chiều cao 320) | Cắt `y < 432 px` (chiều cao 648 px) |
| **Độ lệch trục bánh trước** | `y_eval = H - 30 px` | `y_eval = 345 px` | `y_eval = 560 px` | `y_eval = 1050 px` (`H - 30`) |
| **Bề rộng xe `W_vehicle`** | Chiều ngang vỏ kim loại xe | `1.85 mét` (sedan VW Passat) | `1.80 mét` (sedan CULane) | `1.75 - 1.85 mét` (Vios / Accent / CX-5) |
| **Lề an toàn mỗi bên** | Đệm an toàn tránh xe đậu | `0.325 mét` | `0.30 mét` | `0.30 mét` (lòng đường đô thị hẹp) |
| **Bề rộng làn danh định** | Tiêu chuẩn vạch sơn mặt đường | `3.50 mét` (chuẩn châu Âu) | `3.50 mét` (chuẩn cao tốc) | `3.00 - 3.25 mét` (đô thị Việt Nam) |

#### 6.2. Cấu Trúc Toàn Diện File `spec_setup.yaml`

File `spec_setup.yaml` được khởi tạo độc lập tại thư mục gốc của phân hệ hoặc nạp từ giao diện người dùng (App GUI) khi chạy thực tế:

```yaml
# ==============================================================================
# HỆ THỐNG THÔNG SỐ HIỆU CHUẨN ĐA MÔI TRƯỜNG ADAS (SPEC_SETUP.YAML)
# ==============================================================================

# HỒ SƠ ĐANG KÍCH HOẠT: "kitti_tracking" | "culane_benchmark" | "vietnam_custom_dashcam"
active_profile: "kitti_tracking"

# ------------------------------------------------------------------------------
# HỒ SƠ 1: DỮ LIỆU THỬ NGHIỆM TÍCH HỢP KITTI (CAMERA GIÁ NÓC XE VW PASSAT B6)
# ------------------------------------------------------------------------------
kitti_tracking:
  description: "Cấu hình chuẩn xe thử nghiệm KITTI P2 (Camera giá nóc xe)"
  camera_calibration:
    f_u_px: 721.5377                 # Tiêu cự trục dọc (KITTI P2)
    f_v_px: 721.5377                 # Tiêu cự trục ngang
    c_u_px: 609.5593                 # Tọa độ tâm quang học trục ngang (tim xe trên ảnh)
    c_v_px: 172.8540                 # Tọa độ tâm quang học trục dọc (đường chân trời quang học)
    h_cam_m: 1.6500                  # Chiều cao lắp đặt camera so với mặt đường (mét)
    d_cam_to_bumper_m: 1.8000        # Khoảng lùi từ camera tới mép cản trước (mét)
    pitch_deg: 0.0                   # Góc dốc nhún đầu xe (độ)
  image_preprocessing:
    raw_width: 1242                  # Chiều rộng ảnh gốc camera
    raw_height: 375                  # Chiều cao ảnh gốc camera
    crop_top_y_px: 150               # Cắt bỏ 40% bầu trời phía trên (y >= 150 px)
    model_input_width: 1600          # Chiều rộng tensor nạp vào mô hình UFLDv2
    model_input_height: 320          # Chiều cao tensor nạp vào mô hình UFLDv2
    ground_horizon_cutoff_y_px: 215  # Khóa trần tiếp đất (53 hàng neo mặt đất, khử vạch chĩa lên trời)
    y_eval_offset_from_bottom_px: 30 # y_eval = 375 - 30 = 345 px (vị trí trục bánh xe trước)
  vehicle_geometry:
    vehicle_type: "sedan"            # Chủng loại: sedan VW Passat
    vehicle_width_m: 1.8500          # Chiều rộng thân xe (mét)
    safe_clearance_margin_m: 0.3250  # Lề đệm an toàn mỗi bên (hành lang an toàn: W = 2.50m)

# ------------------------------------------------------------------------------
# HỒ SƠ 2: DỮ LIỆU ĐÁNH GIÁ BENCHMARK CULANE (CAMERA NỘI THẤT SAU GƯƠNG CHIẾU HẬU)
# ------------------------------------------------------------------------------
culane_benchmark:
  description: "Cấu hình chuẩn bộ dữ liệu CULane (Camera trong xe sau gương)"
  camera_calibration:
    f_u_px: 1100.0000                # Ước lượng tiêu cự danh định CULane
    f_v_px: 1100.0000
    c_u_px: 820.0000                 # Tâm quang học ngang CULane (1640 / 2)
    c_v_px: 262.5000                 # Chân trời quang học trích xuất từ 63 hàng neo
    h_cam_m: 1.2800                  # Camera gắn sau kính chắn gió
    d_cam_to_bumper_m: 1.3000
    pitch_deg: 0.0
  image_preprocessing:
    raw_width: 1640
    raw_height: 590
    crop_top_y_px: 270               # Cắt 270 px bầu trời, giữ nguyên 320 px mặt đất
    model_input_width: 1600
    model_input_height: 320
    ground_horizon_cutoff_y_px: 286  # Khóa trần tiếp đất tại Idx = 63
    y_eval_offset_from_bottom_px: 30 # y_eval = 590 - 30 = 560 px
  vehicle_geometry:
    vehicle_type: "sedan"
    vehicle_width_m: 1.8000
    safe_clearance_margin_m: 0.3000

# ------------------------------------------------------------------------------
# HỒ SƠ 3: CAMERA HÀNH TRÌNH XE THỰC TẾ VIỆT NAM (VIETNAM CUSTOM DASHCAM)
# ------------------------------------------------------------------------------
vietnam_custom_dashcam:
  description: "Cấu hình camera hành trình Full HD gắn trên xe con lưu thông thực tế tại Việt Nam"
  camera_calibration:
    f_u_px: 1350.0000                # Tiêu cự quang học camera Full HD góc nhìn FOV ~70 độ
    f_v_px: 1350.0000
    c_u_px: 960.0000                 # Tâm ảnh ngang Full HD (1920 / 2)
    c_v_px: 518.4000                 # Đường chân trời quang học danh định (48.0% chiều cao)
    h_cam_m: 1.3500                  # Chiều cao camera gắn sau kính chắn gió xe 5-7 chỗ
    d_cam_to_bumper_m: 1.4000        # Khoảng cách từ camera tới mép cản trước
    pitch_deg: 0.0
  image_preprocessing:
    raw_width: 1920                  # Full HD 1080p
    raw_height: 1080
    crop_top_y_px: 432               # Cắt bỏ 40% bầu trời phía trên (y >= 432 px)
    model_input_width: 1600
    model_input_height: 320
    ground_horizon_cutoff_y_px: 580  # Khóa trần tiếp đất (cách chân trời ~60px)
    y_eval_offset_from_bottom_px: 30 # y_eval = 1080 - 30 = 1050 px
  vehicle_geometry:
    vehicle_type: "sedan"            # Xe con phổ biến (Vios / Accent / Mazda 3 / CX-5)
    vehicle_width_m: 1.8000          # Chiều rộng thân xe
    safe_clearance_margin_m: 0.3000  # Lề đệm an toàn đường hẹp (hành lang an toàn: W = 2.40m)

# ------------------------------------------------------------------------------
# HỆ THỐNG QUY CHUẨN CHUNG (DÙNG CHUNG CHO MỌI HỒ SƠ)
# ------------------------------------------------------------------------------
common_standards:
  infrastructure:
    standard_lane_width_m: 3.5000    # Tiêu chuẩn làn đường thiết kế danh định
    min_valid_lane_width_m: 2.2000   # Ngưỡng dưới loại trừ vạch mũi tên chỉ hướng rẽ
    max_valid_lane_width_m: 4.5000   # Ngưỡng trên loại trừ vỉa hè
    narrow_street_threshold_m: 2.80  # Ngưỡng nhận diện lòng đường hẹp có xe đỗ
  ldw_policy:
    safe_offset_m: 0.35              # |d_center| <= 0.35m -> SAFE (Xanh ngọc lục bảo)
    caution_offset_m: 0.65           # 0.35m < |d_center| <= 0.65m -> CAUTION (Vàng hổ phách)
    alert_offset_m: 0.65             # |d_center| > 0.65m (chạm vạch) -> WARNING (Đỏ)
    auto_suppress_scenarios:         # Kịch bản tự động ức chế cảnh báo đỏ theo ISO 17361
      - "INTERSECTION"               # Khi qua giao lộ ngã tư
      - "UNMARKED_ROAD"              # Khi đường không có vạch sơn rõ nét
      - "NARROW_OBSTACLE_STREET"     # Khi lách đường hẹp có xe đỗ tĩnh
  temporal_filter:
    median_window: 5                 # Lọc trung vị 5 khung hình nắp ca-pô
    ema_alpha: 0.70                  # Hệ số làm mượt trung bình trượt thời gian
    hard_resync_drift_m: 0.80        # Ngưỡng sai số kích hoạt tự phục hồi đồng bộ (mét)
    hard_resync_frames: 3            # Số khung hình sai lệch liên tiếp trước khi Re-sync
```

---

### PHẦN VII: KẾ HOẠCH TỔNG HỢP VÀ ĐỒNG BỘ HÓA MÃ NGUỒN

Tài liệu thiết kế thuật toán này là kim chỉ nam bất biến để thực hiện các bước tiếp theo:
1. **Bổ sung Cell 2.1**: Tạo cell chuyên trách tự động sinh hoặc nạp file `spec_setup.yaml` và xuất ra đối tượng cấu hình `ADAS_CONFIG` trong [THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md](/KLTN-ADAS/reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md).
2. **Tổng hợp vào Cell 6**: Cập nhật toàn bộ 5 hàm toán học chuẩn mực vào Cell 6, tiếp nhận các tham số trực tiếp từ `ADAS_CONFIG`.
3. **Đồng bộ hóa Cell 7**: Tối ưu hóa bộ vẽ giao diện HUD và bộ ghi video MP4 tách rời hai pha độc lập đọc trực tiếp từ `ADAS_CONFIG`.
4. **Đồng bộ định dạng HTML**: Cập nhật song song sang tệp báo cáo hiển thị [THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.html](/KLTN-ADAS/reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.html).
5. **Kiểm tra cú pháp & tính toàn vẹn**: Chạy kiểm thử ngoại tuyến cục bộ bằng Python để đảm bảo không có lỗi cú pháp trước khi chuyển giao chạy thử nghiệm trên Kaggle.

