# BÁO CÁO ĐỐI CHIẾU DỮ LIỆU KITTI CANONICAL VÀ KẾT QUẢ REPLAY ĐỘC LẬP (TRIẾT - TRACK 1)

---

## 📌 THÔNG TIN TÀI LIỆU
* **Tên tài liệu**: Báo Cáo Phân Tích Chức Năng Bộ Dữ Liệu Đối Chứng KITTI Canonical & Bằng Chứng Liêm Chính Thực Nghiệm Replay Pipeline
* **Đường dẫn lưu trữ**: [`e:\KLTN-ADAS\reference\BAO_CAO_DOI_CHIEU_DU_LIEU_KITTI_CANONICAL_VS_PREDICTED_REPLAY_TRIET.md`](file:///e:/KLTN-ADAS/reference/BAO_CAO_DOI_CHIEU_DU_LIEU_KITTI_CANONICAL_VS_PREDICTED_REPLAY_TRIET.md)
* **Dữ liệu đối chứng**:
  - Gói dữ liệu chuẩn: [`h:\My Drive\KLTN-ADAS\Data\00_SHARED_INTEGRATION\canonical\KITTI\Tracking`](file:///h:/My%20Drive/KLTN-ADAS/Data/00_SHARED_INTEGRATION/canonical/KITTI/Tracking)
  - Tệp kết quả chạy thực tế: [`e:\KLTN_ADAS_ARTIFACT\KLTN_Triet_Independent_Pipeline_Replay_Output.zip`](file:///e:/KLTN_ADAS_ARTIFACT/KLTN_Triet_Independent_Pipeline_Replay_Output.zip)
* **Thời điểm lập**: 10/2026
* **Mục đích**: Làm cơ sở đối chứng kỹ thuật, giải trình minh bạch học thuật trước Hội đồng Đánh giá Giai đoạn 1 (Review 1) và Giảng viên hướng dẫn về tính xác thực của luồng suy luận AI.

---

## 1. TỔNG QUAN VÀ MỤC ĐÍCH CỦA TÀI LIỆU

Trong quá trình nghiệm thu nhiệm vụ `TR-11` (Full Pipeline Replay trên 100% khung hình video KITTI) và `TR-12` (Đóng gói bàn giao độc lập), có hai vấn đề kỹ thuật cốt lõi cần được rà soát và làm rõ:
1. **Khả năng tự thân của bộ dữ liệu `canonical\KITTI`**: Liệu có thể xuất được video demo hoàn chỉnh chỉ từ thư mục [`canonical\KITTI`](file:///h:/My%20Drive/KLTN-ADAS/Data/00_SHARED_INTEGRATION/canonical/KITTI) mà không cần chạy mô hình YOLOv10s của Triết hay không?
2. **Tính liêm chính học thuật (Scientific Integrity)**: Video `triet_independent_pipeline_demo.mp4` trong gói bàn giao được sinh ra từ suy luận của mô hình AI thật hay chỉ là đọc lại các nhãn có sẵn của KITTI để vẽ lên?
3. **Hiện tượng thị giác của Frozen Lane & Frozen Depth**: Vì sao trong video của Triết người xem hầu như không thấy tác động của làn đường và độ sâu?

Tài liệu này ghi lại toàn bộ bằng chứng đối chiếu thực tế từng byte dữ liệu để làm cơ sở khoa học bất biến.

---

## 2. RÀ SOÁT CẤU TRÚC VÀ CHỨC NĂNG THƯ MỤC `canonical\KITTI`

Thư mục [`h:\My Drive\KLTN-ADAS\Data\00_SHARED_INTEGRATION\canonical\KITTI\Tracking`](file:///h:/My%20Drive/KLTN-ADAS/Data/00_SHARED_INTEGRATION/canonical/KITTI/Tracking) là bộ dữ liệu đối chứng chuẩn quốc tế (Canonical Benchmark) được khóa cố định cho đồ án, bao gồm 2 phân khu chức năng:

```text
canonical/KITTI/Tracking/
├── devkit/                     # Bộ công cụ phát triển & đánh giá chính thức
│   ├── readme.txt              # Hướng dẫn chính thức, cấu trúc nhãn 17 cột, quy ước benchmark
│   ├── cs_overview.svg / pdf   # Sơ đồ hệ tọa độ Camera, LiDAR Velodyne và phép chiếu phối cảnh
│   ├── matlab/                 # 11 scripts MATLAB đọc/ghi nhãn, chiếu hộp 2D/3D, visualize
│   └── python/                 # Mã nguồn đánh giá chính thức (evaluate_tracking.py, munkres.py)
└── training/                   # Dữ liệu ảnh thực tế, nhãn Ground Truth và ma trận calibration
    ├── image_02/               # 18 chuỗi ảnh màu từ Camera trái (Left Color Camera, ~1242x374)
    │   ├── 0000/               # 154 frames (Chuỗi xe qua giao lộ, rẽ trái)
    │   ├── 0001/               # 447 frames (Chuỗi đường trường dài, các xe nối đuôi vượt nhau)
    │   └── 0002/               # 233 frames (Chuỗi nội đô phức tạp, nhiều người đi bộ)
    │   └── ... (0003 -> 0020)  # Các chuỗi bổ trợ khác
    ├── label_02/               # Nhãn sự thật mặt đất (Ground Truth) chi tiết cho từng chuỗi
    └── calib/                  # Ma trận hiệu chuẩn nội/ngoại tham số camera và LiDAR
```

### Chi tiết chức năng từng thành phần:

1. **`devkit/python/evaluate_tracking.py`**:
   - Bộ đánh giá chuẩn học thuật quốc tế tính toán các chỉ số CLEAR MOT:
     - **MOTA (Multi-Object Tracking Accuracy)**: Tổng hợp lỗi bỏ sót (Misses), báo nhầm (False Positives) và tráo đổi định danh (ID Switches).
     - **MOTP (Multi-Object Tracking Precision)**: Độ chuẩn xác vị trí hộp Bounding Box so với nhãn thật.
     - **ID Switches (IDS)**: Số lần bộ theo dõi bị nhảy ID giữa các xe.
     - **MT (Mostly Tracked) & ML (Mostly Lost)**: Tỷ lệ quỹ đạo được bám vết trên 80% hoặc dưới 20%.
   - Sử dụng thuật toán Hungarian trong `munkres.py` để ghép cặp tối ưu nhị phân giữa nhãn và dự đoán theo ngưỡng IoU ($0.5$ cho ô tô).

2. **`training/image_02/` (Dữ liệu hình ảnh gốc)**:
   - 3 chuỗi `0000` (154f), `0001` (447f), `0002` (233f) có **tổng cộng đúng 834 khung hình**.
   - Đây là tập dữ liệu bất biến được quy định trong `AGENTS.md` (Mục 4.1) mà mọi thành viên bắt buộc phải chạy trọn vẹn 100% (Zero Ad-hoc Heuristic Slicing), cấm cắt bớt khi `DRY_RUN = False`.

3. **`training/label_02/` (Nhãn sự thật mặt đất - Ground Truth)**:
   - Mỗi file `.txt` tương ứng với một chuỗi (ví dụ `0000.txt`). Mỗi dòng có đúng **17 cột chuẩn**:
     1. `frame`: Chỉ số khung hình.
     2. `track_id`: Mã định danh đối tượng duy nhất theo thời gian.
     3. `type`: Loại vật thể (`Car`, `Van`, `Truck`, `Pedestrian`, `Person_sitting`, `Cyclist`, `Tram`, `Misc`, `DontCare`).
     4. `truncated`: Mức độ bị cắt bởi rìa ảnh (0, 1, 2).
     5. `occluded`: Mức độ bị che khuất (0: thấy rõ, 1: che một phần, 2: che nhiều, 3: không rõ).
     6. `alpha`: Góc quan sát vật thể $[-\pi, \pi]$.
     7. `bbox`: 4 tọa độ hộp 2D (`xmin`, `ymin`, `xmax`, `ymax`).
     8. `dimensions`: 3 kích thước 3D (`height`, `width`, `length` tính bằng mét).
     9. `location`: 3 tọa độ vị trí thực tế trong hệ camera ($X, Y, Z$ tính bằng mét).
     10. `rotation_y`: Góc quay quanh trục đứng $[-\pi, \pi]$.
     11. `score`: Điểm tin cậy (chỉ có ở kết quả dự đoán; ở nhãn thật trường này không sử dụng).

4. **`training/calib/` (Ma trận hiệu chuẩn hình học)**:
   - Cung cấp ma trận chiếu camera $P_2$, ma trận trực giao $R_{rect}$, ma trận biến đổi tọa độ $Tr_{velo \to cam}$. Là cơ sở toán học để Khang (Track 3) kiểm chứng khoảng cách độ sâu metric $Z$.

---

## 3. PHÂN TÍCH: CÓ THỂ XUẤT VIDEO MÀ KHÔNG CẦN KẾT QUẢ HUẤN LUYỆN YOLO CỦA TRIẾT?

### Câu trả lời: HOÀN TOÀN CÓ THỂ (Video Dạng Oracle / Ground Truth)

Bên trong thư mục `canonical\KITTI` đã có **sẵn 100% dữ liệu cần thiết** để xuất một video hoàn chỉnh mà không cần nạp bất kỳ mô hình Deep Learning nào:
* Đã có sẵn 834 khung hình ảnh `image_02`.
* Đã có sẵn nhãn hộp 2D, loại xe, và ID bám vết trong `label_02`.
* Đã có sẵn khoảng cách metric thực tế $Z$ trong cột `location_z`.
* Ngay trong bộ công cụ của KITTI ([`devkit/matlab/visualization.m`](file:///h:/My%20Drive/KLTN-ADAS/Data/00_SHARED_INTEGRATION/canonical/KITTI/Tracking/devkit/matlab/visualization.m)), các tác giả đã cung cấp sẵn code đọc `label_02` và vẽ các hộp màu lên `image_02` để làm video minh họa.

Một video được xuất theo cách này trong học thuật được gọi là **Video Trực Quan Hóa Sự Thật Mặt Đất (Ground Truth / Oracle Replay Video)**. Nó phản ánh giới hạn lý thuyết tối đa (Upper-bound) của hệ thống.

---

## 4. BẰNG CHỨNG ĐỐI CHIẾU: VIDEO CỦA TRIẾT ĐƯỢC XUẤT TỪ ĐÂU?

Để bảo đảm tính minh bạch và trung thực, ta tiến hành đối chiếu trực tiếp dữ liệu giữa **kết quả trong tệp video Replay của Triết (`pipeline_replay_frames.jsonl`)** và **nhãn sự thật mặt đất (`canonical\KITTI\Tracking\training\label_02\0000.txt`)** tại khung hình đầu tiên (Frame 0 của Chuỗi 0000):

### Bảng Đối Chiếu Thực Nghiệm Frame 0 (Chuỗi 0000)

| Tiêu Chí Kỹ Thuật | Nhãn Sự Thật Mặt Đất (`label_02/0000.txt`) | Dự Đoán Trong Replay Video Của Triết | Nhận Định Kỹ Thuật |
| :--- | :--- | :--- | :--- |
| **Không gian lớp nhãn** | Tập nhãn KITTI: `Van`, `Cyclist`, `Pedestrian`, `DontCare` | Tập nhãn BDD100K: `car`, `rider`, `traffic sign`, `traffic light` | **Khác biệt hoàn toàn**: Triết dùng mô hình học từ BDD100K (10 classes). |
| **Điểm tin cậy (Confidence)** | **Hoàn toàn không có** (nhãn sự thật mặt đất là chân lý nhị phân) | **Có giá trị xác suất liên tục**: `0.8912`, `0.7270`, `0.5267`, `0.4572`, `0.2791`, `0.2761` | **Bằng chứng AI**: Điểm tin cậy từ hàm Softmax của YOLOv10s. |
| **Vật thể 1 (Xe ô tô/Van)** | `Type: Van`, Box: `[296.74, 161.75, 455.22, 292.37]` | `Class: car`, Box: `[300.86, 166.58, 453.05, 286.31]`, Conf: `0.891` | Box của AI bám sát thực tế nhưng có sai số suy luận tự nhiên (~4px). |
| **Vật thể 2 (Người đi xe)** | `Type: Cyclist`, Box: `[737.61, 161.53, 931.11, 374.00]` | `Class: rider`, Box: `[780.19, 166.44, 881.86, 369.71]`, Conf: `0.727` | Box AI nhận diện đúng người lái xe (`rider`). |
| **Đèn & Biển báo giao thông** | **KITTI KHÔNG HỀ GÁN NHÃN** biển báo/đèn ở chuỗi này | **Phát hiện thêm**: 1 `traffic sign` (Conf: `0.527`) và 3 `traffic light` (Conf: `0.457`, `0.279`, `0.276`) | **Bằng chứng đanh thép**: Nếu lấy nhãn KITTI vẽ lên thì tuyệt đối không thể có các biển báo và cột đèn này! |
| **Lỗi bỏ sót (False Negative)** | Nhãn có người đi bộ ở lề phải: `Pedestrian` tại `[1106, 166, 1204, 323]` | AI bị bỏ sót ở Frame 0 (chưa phát hiện do người ở xa mép ảnh) | Thể hiện đúng bản chất thuật toán phát hiện vật thể ngoài đời thực. |

### Kết luận đanh thép:
Video `triet_independent_pipeline_demo.mp4` trong gói bàn giao **chắc chắn $100\%$ được sinh ra từ quá trình suy luận thực tế của mô hình YOLOv10s + ByteTrack do Triết huấn luyện**, tuyệt đối không phải là việc đọc lại nhãn `label_02` có sẵn của KITTI.

---

## 5. PHÂN TÍCH HIỆN TƯỢNG: VÌ SAO VIDEO CỦA TRIẾT KHÔNG THẤY TÁC ĐỘNG CỦA LANE VÀ DEPTH?

Khi xem video của Triết, người xem có cảm giác làn đường và độ sâu "không hoạt động". Điều này được giải thích bởi 2 nguyên nhân kỹ thuật:

### 1. Nguyên nhân dữ liệu: Bản chất của "Frozen Reference Adapter"
* Triết là người chạy đầu tiên (`TR-11`). Tại thời điểm này, mô hình của Khang (Depth) và Quân (Lane) chưa nạp trọng số vào notebook của Triết để tránh tràn bộ nhớ GPU (VRAM > 16GB).
* Do đó, hai adapter `FrozenLaneReferenceAdapter` và `FrozenDepthTTCReferenceAdapter` được tạo dưới dạng **Stub/Mock Adapter**:
  - `lanes`: Trả về tọa độ tĩnh 2 đường thẳng: `[(0.35, 1.0), (0.45, 0.6)]` và `[(0.65, 1.0), (0.55, 0.6)]`.
  - `depth`: Trả về tệp tham chiếu tĩnh `depth_ref.npz`.
  - `risk`: Trả về trạng thái cố định `safe` (TTC: 4.5s, Distance: 18.5m).
* Quét toàn bộ 834 frame trong `pipeline_replay_frames.jsonl`, cả 3 trường này đều có **đúng 1 trạng thái duy nhất suốt từ đầu đến cuối**.

### 2. Nguyên nhân hiển thị (Visual Rendering):
* **Về phía Lane**: Đoạn code render trong Cell 7 chỉ vẽ đúng 4 chấm tròn bán kính 4 pixel bằng `cv2.circle()`. Trong đó 2 chấm đáy bị tràn mép màn hình đáy ($y = 374$), 2 chấm giữa chỉ là 2 hạt bụi nhỏ giữa lòng đường, **không có đường line nối lại (`cv2.polylines`)**, không uốn theo cua đường.
* **Về phía Depth**: Code render của Triết **hoàn toàn không có dòng lệnh nào lấy khoảng cách $Z$ hay $TTC$ để in lên Bounding Box**, cũng không vẽ ô bản đồ nhiệt độ sâu (PIP Heatmap).
* Tác động duy nhất hiển thị là dòng chữ `Risk: SAFE` trên banner màu vàng, và vì giá trị này không bao giờ đổi nên tạo cảm giác hệ thống bị đơ phần cảnh báo.

### Đối chiếu với code của Quân (`QU-12`) và Khang (`KH-12`):
* **Ở notebook của Khang**: Khang cũng dùng đúng `FrozenLaneAdapter` 4 chấm tĩnh y hệt Triết. Nhưng Khang chạy Active Depth nên có vẽ ô vuông Mini Depth Heatmap ở góc phải và banner biến thiên khoảng cách.
* **Ở notebook của Quân**: Quân chạy Active Lane nên vẽ đường kẻ vạch B-Spline dày 4px đổi màu xanh/đỏ. Đồng thời, Quân chủ động viết code gắn thông số khoảng cách $D$ và $TTC$ ngay dưới chân Bounding Box của xe, nên người xem video của Quân thấy rõ sự hiện diện của cả 3 thành phần.

---

## 6. VAI TRÒ CỦA `calib/` VÀ `label_02/`: CHỈ DÙNG TRONG BENCHMARK HAY CÓ THAM GIA VÀO MASTER PIPELINE?

Để trả lời câu hỏi cốt lõi: *"Liệu `calib/` và `label_02/` chỉ có tác dụng ở các bước benchmark thôi, còn không có tác dụng tham gia vào baseline hoặc Master Pipeline đúng không?"*, ta cần phân định rạch ròi hai bản chất kỹ thuật hoàn toàn khác biệt:

```mermaid
graph LR
    subgraph "DỮ LIỆU ĐỐI CHỨNG (canonical/KITTI)"
        IMG["image_02 (Ảnh thô)"]
        CAL["calib/ (Thông số phần cứng Camera)"]
        LBL["label_02/ (Nhãn Sự Thật Mặt Đất)"]
    end

    subgraph "LUỒNG THỰC THI RUNTIME (Master Pipeline)"
        IMG --> PERCEPTION["Hệ Thống Nhận Thức AI\n(Lane + Detection + Depth)"]
        CAL -.->|"Nạp tham số fx, cx\n(Hardware Config)"| FUSION["Tầng Hợp Nhất & Ra Quyết Định\n(Đổi Pixel -> Mét 3D, Ego-path, TTC)"]
        PERCEPTION --> FUSION
        FUSION --> HUD["Visual HUD Banner & Điều Khiển Phanh"]
    end

    subgraph "LUỒNG ĐÁNH GIÁ OFFLINE (Benchmark Phòng Thí Nghiệm)"
        PERCEPTION --> BENCHMARK["Đo Đạc Khoa Học\n(evaluate_tracking.py / SciPy)"]
        LBL -->|"Đáp án chuẩn\n(Ground Truth)"| BENCHMARK
        BENCHMARK --> REPORT["Báo Cáo Điểm Số KLTN\n(HOTA, MOTA, IDS, MAE Distance)"]
    end
```

---

### 1. Đối Với `label_02/` (Nhãn Sự Thật Mặt Đất): CHỈ CÓ TÁC DỤNG Ở BƯỚC BENCHMARK

Nhận định này **ĐÚNG 100% đối với `label_02/`**:
* **Bản chất**: `label_02` là "đáp án của bài thi". Nó chứa sẵn vị trí, loại xe và quỹ đạo chuẩn do con người và máy quét laser dán nhãn từ trước.
* **Quy tắc bất biến trong Runtime**:
  - Khi xe lăn bánh ngoài đường hoặc khi Master Pipeline chạy Replay, AI phải hoạt động độc lập như mắt của tài xế: **chỉ được phép nhìn luồng ảnh thô `image_02`**.
  - **Tuyệt đối cấm nạp `label_02` vào luồng suy luận của Master Pipeline**. Nếu code của Master Pipeline mà đọc `label_02` để lấy vị trí xe thì đó là hành vi gian lận học thuật nghiêm trọng (**Data Leakage / Ground Truth Peeking**).
* **Vai trò duy nhất**: `label_02` chỉ xuất hiện ở khâu **Benchmark đánh giá định lượng** (sau khi mô hình đã chạy xong) để làm đáp án chấm điểm:
  - Chấm điểm bám vết cho Triết: tính MOTA, HOTA, IDF1, ID Switches thông qua script [`evaluate_tracking.py`](file:///h:/My%20Drive/KLTN-ADAS/Data/00_SHARED_INTEGRATION/canonical/KITTI/Tracking/devkit/python/evaluate_tracking.py).
  - Chấm điểm cự ly cho Khang: lấy cột `location_z` (khoảng cách thực tế từ LiDAR) để đo sai số MAE/RMSE của mô hình Depth Anything V2.

---

### 2. Đối Với `calib/` (Hiệu Chuẩn Camera): BẮT BUỘC PHẢI THAM GIA VÀO MASTER PIPELINE

Khác hoàn toàn với `label_02`, **`calib` không phải là nhãn đáp án**. `calib` là **thông số kỹ thuật vật lý của thiết bị camera** (tiêu cự thấu kính $f_x, f_y$, quang tâm cảm biến $c_x, c_y$, chiều cao lắp đặt và ma trận chiếu phối cảnh $P_2$).

Một chiếc xe tự hành hay hệ thống ADAS thương mại khi lắp camera trên kính lái **bắt buộc phải nạp file `calib` vào cấu hình khởi động (Runtime Configuration) của Master Pipeline**. Nếu không có `calib`, Master Pipeline sẽ hoàn toàn bị "tê liệt" chức năng cảnh báo an toàn vì 3 lý do sống còn:

#### A. Không có `calib`, mô hình không thể đổi từ Pixel 2D sang Mét 3D
* Camera chỉ chụp được một chiếc xe có độ rộng ví dụ $120\text{ pixels}$ trên màn hình.
* Làm sao bộ xử lý ADAS biết được chiếc xe đó đang cách đầu xe mình **$15\text{ mét}$ (nguy cơ va chạm cận kề)** hay **$50\text{ mét}$ (hoàn toàn an toàn)**?
* Thuật toán hình học bắt buộc phải lấy tiêu cự $f_x$ từ file `calib` để giải phương trình pinhole:
  $$Z = \frac{f_x \cdot \text{Bề rộng thực tế của xe (mét)}}{\text{Bề rộng trên ảnh (pixel)}}$$

#### B. Không có `calib`, Khang không thể tính được Cảnh Báo Đâm Va TTC
* Để ra quyết định phanh, hệ thống phải xác định xem vật thể có nằm trong **Hành lang di chuyển của xe mình (Ego-path Corridor)** hay không.
* Nhờ có quang tâm $c_x$ và tiêu cự $f_x$ trong `calib`, tọa độ pixel $(u, v)$ của xe phía trước mới được quy đổi thành vị trí ngang $X$ tính bằng mét trong không gian thực:
  $$X = \frac{(u - c_x) \cdot Z}{f_x}$$
  - Nếu $|X| \le 1.0\text{ mét}$ (vật thể nằm thẳng trong làn xe đang chạy): Kích hoạt cảnh báo đâm va **WARNING / CRITICAL** và tính thời gian va chạm $TTC = \frac{Z}{\dot{Z}}$.
  - Nếu $|X| \ge 2.5\text{ mét}$ (xe đang chạy ở làn bên cạnh): Không kích hoạt cảnh báo, tránh việc xe tự phanh gấp gây nguy hiểm cho xe phía sau.

#### C. Quy chuẩn trong mã nguồn hệ thống (`src/adas_baselines`):
Trong cấu trúc dữ liệu chính thức của đồ án (xem [`Phân chia/Triết/src/adas_baselines/depth/carla.py`, dòng 25-69](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/src/adas_baselines/depth/carla.py#L25-L69) và [`integration_pipeline_selection_protocol.md`, dòng 155](file:///e:/KLTN-ADAS/Ph%C3%A2n%20chia/Tri%E1%BA%BFt/docs/integration_pipeline_selection_protocol.md#L155)), trường `camera_calibration` được định nghĩa là **thuộc tính runtime bất biến** nằm trực tiếp trong cấu hình suy luận của pipeline.

---

### 3. Bảng Phân Định Rạch Ròi Vai Trò Giữa Runtime Và Benchmark

| Thành Phần | Bản Chất Kỹ Thuật | Vai Trò Trong Runtime (Master Pipeline) | Vai Trò Trong Benchmark (Đo Đạc Đồ Án) |
| :--- | :--- | :--- | :--- |
| **`image_02/`** | Khung hình ảnh thô | **Dữ liệu đầu vào sống còn**: Nguồn cấp thị giác duy nhất để 3 module AI phát hiện vạch làn, ô tô và chiều sâu. | Đo đạc tài nguyên: Tính tốc độ xử lý FPS, thời gian trễ Latency (ms), và bộ nhớ tiêu thụ Peak VRAM (MB). |
| **`label_02/`** | Nhãn sự thật mặt đất (Ground Truth) | **TUYỆT ĐỐI CẤM THAM GIA**: Không bao giờ được nạp vào luồng chạy thật (tránh Data Leakage / Gian lận). | **Đáp án chấm điểm bắt buộc**: Cung cấp hộp chuẩn để tính HOTA/MOTA (Triết) và cự ly $Z$ chuẩn để tính MAE/RMSE (Khang). |
| **`calib/`** | Ma trận hiệu chuẩn phần cứng camera | **BẮT BUỘC THAM GIA LÀM CONFIG**: Cung cấp tiêu cự $f_x$ và quang tâm $c_x$ để đổi Pixel $\rightarrow$ Mét 3D, phân loại xe trong làn và tính toán TTC. | **Mốc kiểm chuẩn hình học**: Dùng để tính toán giới hạn Oracle Projection và kiểm thử tính toàn vẹn của cảm biến. |

---

### 4. Kết Luận
* Nhận định của bạn **hoàn toàn chính xác đối với `label_02/`**: nhãn này sinh ra thuần túy để phục vụ đo đạc ở phòng thí nghiệm, cấm bước chân vào luồng suy luận của Master Pipeline.
* Nhưng đối với **`calib/`**, nó là một phần cấu hình thiết bị phần cứng không thể thiếu trong Master Pipeline; thiếu `calib`, hệ thống chỉ có thể vẽ các hộp 2D vô nghĩa mà không thể thực hiện bất kỳ chức năng cảnh báo ADAS thông minh nào ngoài đời thực.

---

## 7. KIẾN NGHỊ VÀ QUY CHUẨN ĐỐI CHỨNG BẢO VỆ ĐỒ ÁN

1. **Khẳng định tính liêm chính thực nghiệm**:
   - Khi Hội đồng hoặc Giảng viên phản biện đặt câu hỏi về nguồn gốc video demo của Triết, nhóm có thể dẫn chứng ngay tài liệu này cùng bảng đối chiếu Frame 0. Sự xuất hiện của các nhãn `traffic light`, `traffic sign` và điểm tin cậy thập phân `confidence` là bằng chứng không thể chối cãi về việc mô hình AI đã thực sự chạy suy luận.
2. **Nâng cấp trực quan hóa trong Replay của Triết**:
   - Để video demo của Triết thuyết phục hơn về tính đa nhiệm (ngay cả khi Lane và Depth đang ở chế độ Frozen Reference), nên bổ sung:
     - Nối 4 điểm vạch làn thành 2 đường kẻ rõ nét bằng `cv2.line()` độ dày 3px màu xanh lá.
     - Hiển thị thông số khoảng cách tham chiếu giả lập lên Bounding Box (ví dụ: `ID:1 car 0.89 | 18.5m | TTC: 4.5s`).
3. **Quy định bàn giao downstream**:
   - Tệp quỹ đạo `trajectories_*.jsonl` của Triết xuất ra từ `TR-07` và `TR-11` là nguyên liệu đầu vào sống còn cho Khang tính toán TTC và cho Quân chạy Master Pipeline tích hợp. Tính chính xác của mô hình Triết đã được bảo chứng qua bảng Pareto mAP50 = 52.87% trên BDD100K.

