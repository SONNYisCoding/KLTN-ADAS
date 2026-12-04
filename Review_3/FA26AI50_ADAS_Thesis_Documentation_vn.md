<table>
<colgroup>
<col style="width: 36%" />
<col style="width: 63%" />
</colgroup>
<thead>
<tr>
<th style="text-align: center;"><img src="./media/image1.png" style="width:1.53846in;height:0.6in" /></th>
<th style="text-align: center;"><blockquote>
<p><strong>BỘ GIÁO DỤC VÀ ĐÀO TẠO</strong></p>
</blockquote></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

| **TRƯỜNG ĐẠI HỌC FPT** |
|:---:|
| **BÁO CÁO ĐỒ ÁN TỐT NGHIỆP (BẢN TIẾNG VIỆT ĐỐI CHIẾU)** |
| **Hệ thống hỗ trợ lái xe thời gian thực dựa trên thị giác máy tính: nhận diện làn đường, vật cản và cảnh báo va chạm** |

<table style="width:97%;">
<colgroup>
<col style="width: 36%" />
<col style="width: 60%" />
</colgroup>
<tbody>
<tr>
<td colspan="2" style="text-align: center;"><strong>FA26AI50 — Nhóm Only-Vision Real-Time ADAS</strong></td>
</tr>
<tr>
<td style="text-align: right;"><strong>Thành viên nhóm</strong></td>
<td style="text-align: left;"><p>Nguyễn Trần Minh Quân — SE194342 (Nhóm trưởng)</p>
<p>Nguyễn Minh Triết — SE194257 (Thành viên)</p>
<p>Đỗ Khang — SE196305 (Thành viên)</p></td>
</tr>
<tr>
<td style="text-align: right;"><strong>Giảng viên hướng dẫn 1</strong></td>
<td style="text-align: left;">Thầy Nguyễn Xuân Huy (Huynx23@fe.edu.vn)</td>
</tr>
<tr>
<td style="text-align: right;"><strong>Giảng viên hướng dẫn 2</strong></td>
<td style="text-align: left;">Thầy Nguyễn Quốc Trung (trungnq46@fe.edu.vn)</td>
</tr>
<tr>
<td style="text-align: right;"><strong>Mã đồ án tốt nghiệp</strong></td>
<td style="text-align: left;">FA26AI50</td>
</tr>
</tbody>
</table>

> \- TP. Hồ Chí Minh, 12/2026 -

<!-- pagebreak -->

# **Mục lục**

- [Tóm tắt (Abstract)](#tóm-tắt-abstract)
- [Lời cảm ơn (Acknowledgement)](#lời-cảm-ơn-acknowledgement)
- [Danh mục chữ viết tắt và thuật ngữ](#danh-mục-chữ-viết-tắt-và-thuật-ngữ)
- [Danh mục Bảng](#danh-mục-bảng)
- [Danh mục Hình](#danh-mục-hình)
- [I. Giới thiệu Đề tài](#i-giới-thiệu-đề-tài)
  - [1. Tổng quan](#1-tổng-quan)
  - [2. Bối cảnh đề tài](#2-bối-cảnh-đề-tài)
  - [3. Mục tiêu đề tài](#3-mục-tiêu-đề-tài)
  - [4. Phát biểu bài toán](#4-phát-biểu-bài-toán)
  - [5. Ý nghĩa của đề tài](#5-ý-nghĩa-của-đề-tài)
  - [6. Phạm vi và giới hạn đề tài](#6-phạm-vi-và-giới-hạn-đề-tài)
- [II. Kế hoạch Quản lý Dự án](#ii-kế-hoạch-quản-lý-dự-án)
  - [1. Làm việc nhóm](#1-làm-việc-nhóm)
  - [2. Phương pháp quản lý dự án](#2-phương-pháp-quản-lý-dự-án)
- [III. Các Hệ thống Hiện có / Tổng quan Nghiên cứu (State of the Art)](#iii-các-hệ-thống-hiện-có--tổng-quan-nghiên-cứu-state-of-the-art)
  - [1. Tổng quan lĩnh vực](#1-tổng-quan-lĩnh-vực)
  - [2. Bối cảnh lịch sử](#2-bối-cảnh-lịch-sử)
  - [3. Các nghiên cứu và lý thuyết nền tảng](#3-các-nghiên-cứu-và-lý-thuyết-nền-tảng)
  - [4. Các tiến bộ công nghệ](#4-các-tiến-bộ-công-nghệ)
  - [5. So sánh các hệ thống hiện có](#5-so-sánh-các-hệ-thống-hiện-có)
  - [6. Khoảng trống nghiên cứu và công nghệ](#6-khoảng-trống-nghiên-cứu-và-công-nghệ)
  - [7. Lý do lựa chọn và tính cấp thiết của đề tài](#7-lý-do-lựa-chọn-và-tính-cấp-thiết-của-đề-tài)
- [IV. Phương pháp luận](#iv-phương-pháp-luận)
  - [1. Câu hỏi nghiên cứu và mục tiêu](#1-câu-hỏi-nghiên-cứu-và-mục-tiêu)
  - [2. Thu thập và tiền xử lý dữ liệu](#2-thu-thập-và-tiền-xử-lý-dữ-liệu)
  - [3. Lựa chọn và kỹ thuật đặc trưng](#3-lựa-chọn-và-kỹ-thuật-đặc-trưng)
  - [4. Huấn luyện và kiểm định mô hình](#4-huấn-luyện-và-kiểm-định-mô-hình)
  - [5. Chỉ số đánh giá](#5-chỉ-số-đánh-giá)
  - [6. Kế hoạch triển khai kỹ thuật](#6-kế-hoạch-triển-khai-kỹ-thuật)
  - [7. Các khía cạnh đạo đức và an toàn](#7-các-khía-cạnh-đạo-đức-và-an-toàn)
- [V. Thiết kế và Triển khai Hệ thống](#v-thiết-kế-và-triển-khai-hệ-thống)
  - [1. Tích hợp mô hình AI](#1-tích-hợp-mô-hình-ai)
  - [2. Luồng dữ liệu và xử lý](#2-luồng-dữ-liệu-và-xử-lý)
  - [3. Chiến lược triển khai](#3-chiến-lược-triển-khai)
  - [4. Khả năng mở rộng và bảo trì](#4-khả-năng-mở-rộng-và-bảo-trì)
- [VI. Kết quả Thực nghiệm và Thảo luận](#vi-kết-quả-thực-nghiệm-và-thảo-luận)
  - [1. Kết quả và phân tích](#1-kết-quả-và-phân-tích)
  - [2. Thảo luận](#2-thảo-luận)
  - [3. Khuyến nghị kỹ thuật](#3-khuyến-nghị-kỹ-thuật)
  - [4. Chiêm nghiệm cá nhân](#4-chiêm-nghiệm-cá-nhân)
- [VII. Kết luận](#vii-kết-luận)
  - [1. Tóm tắt các phát hiện chính](#1-tóm-tắt-các-phát-hiện-chính)
  - [2. Đóng góp và nhìn nhận về dự án](#2-đóng-góp-và-nhìn-nhận-về-dự-án)
  - [3. Hạn chế và hướng phát triển tương lai](#3-hạn-chế-và-hướng-phát-triển-tương-lai)
- [VIII. Tài liệu Tham khảo (Chuẩn IEEE)](#viii-tài-liệu-tham-khảo-chuẩn-ieee)
- [IX. Phụ lục](#ix-phụ-lục)

<!-- pagebreak -->

# Tóm tắt (Abstract)

Các Hệ thống Hỗ trợ Lái xe Nâng cao (ADAS) đóng vai trò thiết yếu trong việc giảm thiểu tai nạn giao thông thông qua cảnh báo sớm va chạm phía trước (FCW) và cảnh báo chệch làn đường (LDW). Trong khi các hệ thống ADAS thương mại thường phụ thuộc vào cụm đa cảm biến đắt đỏ kết hợp LiDAR, radar sóng milimet và camera stereo, việc triển khai năng lực an toàn tương đương chỉ từ một camera đơn sắc RGB giá rẻ vẫn đối mặt nhiều thách thức: nhập nhằng tỷ lệ độ sâu đơn mục, xung đột gradient ở các mạng đa nhiệm dùng chung, và ràng buộc độ trễ thời gian thực nghiêm ngặt ($\le 35.0\text{ ms}$/khung hình, $\ge 30\text{ FPS}$).

Đồ án tốt nghiệp này (`FA26AI50`) thiết kế, kiểm chứng và triển khai hoàn chỉnh một hệ thống **Only-Vision Real-Time ADAS** dựa trên **Kiến trúc Mô-đun Cộng hưởng Tách rời (`1 -> 3 -> 2 -> 4`, `synergistic_v3`)**. Hệ thống tích hợp ba phân hệ nhận thức chuyên biệt—(1) mô hình `YOLOv10s` không NMS huấn luyện trên 10 lớp BDD100K kết hợp bộ bám vết thuần NumPy `StandaloneByteTracker` (`track_low_thresh = 0.30`), (2) phát hiện làn đường theo neo lai `UFLDv2 ResNet-18`, và (3) ước lượng độ sâu mét đơn mục `Depth Anything V2 Metric ViT-S` (`max_edge = 518 px`) hiệu chuẩn theo LiDAR 64 tia kèm bộ lọc `1D Adaptive Kalman` và `Optical Looming` tính Thời gian tới va chạm (TTC)—vào lõi hợp nhất 3D thống nhất (`ClothoidDepthVOEngine v5.1`) tích hợp hình học mặt đường 3D có mặt nạ vật thể, tổng hợp làn ảo lề phải (`VL2`), cổng lọc hành lang làn xe nghiêm ngặt và tự động hiệu chuẩn đường chân trời (`Auto-FOE`).

Để đáp ứng yêu cầu độ trễ thực tế mà không hy sinh độ chính xác số học, các mô hình được tăng tốc thông qua bộ định tuyến suy luận ONNX/TensorRT đa nền tảng kiểm soát bằng Cổng Tương đương Số học (Parity Gate) và Cổng Tốc độ (Speed Gate) tự động (`Det Recall@IoU50 = 94.64%`, `Depth MAE = 0.0217 m`, `0 NaN`). Đánh giá toàn tuyến trên **100% toàn bộ 21 chuỗi KITTI Tracking (`8,008` khung hình liên tiếp)** trên GPU NVIDIA Tesla T4 (`Master Pipeline v6.0`), hệ thống đạt độ trễ AI trung bình **`25.98 ms`** (**`38.50 FPS`**), độ trễ `P95` đạt **`29.52 ms`**, VRAM đỉnh **`1738.88 MB`** (`< 2.0 GB`), độ tương quan đo hành trình thị giác OXTS GPS/IMU cao ($r_{\omega} = 0.960$, khóa tĩnh `97.41%`), **triệt tiêu `98.73%` cảnh báo giả FCW ở làn bên cạnh** (`2,905 -> 37`), và vượt qua toàn bộ 11 cổng kiểm chứng vi sai an toàn & động học trên tập chuẩn 834 khung (`UNIFIED MASTER ALL_PASS = True`, `0002_stat_drift = 0.000 px`, `vru_draw_over = 0`, `G1_sign_flips = 0`, `G4_c2_exit_lag_frames = 0`, `G5_free_space_pct = 97.1%`). Cuối cùng, toàn bộ hệ thống được đóng gói thành ứng dụng PySide6 độc lập đa nền tảng (`adas_app v1.0.0`) hỗ trợ Windows x64 (`DirectML` và `CUDA/TensorRT`) cùng NVIDIA Jetson Orin Nano (`JetPack 6 aarch64`), được xác thực bởi bộ kiểm thử tự động (`28/28 pytest`) và tích hợp liên tục (`CI`).

# Lời cảm ơn (Acknowledgement)

Chúng em xin gửi lời cảm ơn chân thành và sâu sắc đến hai Giảng viên hướng dẫn, **Thầy Nguyễn Xuân Huy** và **Thầy Nguyễn Quốc Trung**, Bộ môn Trí tuệ Nhân tạo, Trường Đại học FPT, vì sự định hướng kỹ thuật tận tình, những góp ý phương pháp luận sắc bén và các buổi phản biện chuyên môn nghiêm túc xuyên suốt đồ án tốt nghiệp `FA26AI50`. Sự khắt khe của các Thầy về tính tái lập thực nghiệm, kiểm chứng định lượng và kỷ luật kỹ thuật đã định hình chất lượng cho từng giai đoạn của công trình này.

Chúng em cũng trân trọng ghi nhận cộng đồng nghiên cứu mã nguồn mở đằng sau BDD100K, CULane, KITTI, Ultralytics/YOLOv10, ByteTrack, UFLDv2, Depth Anything V2, ONNX Runtime và NVIDIA TensorRT — những bộ dữ liệu và nền tảng công khai đã giúp việc đối sánh và kiểm chứng diễn ra khách quan, minh bạch. Cuối cùng, chúng em xin cảm ơn gia đình và bạn bè đã luôn động viên, đồng hành trong suốt học kỳ.

# Danh mục chữ viết tắt và thuật ngữ

| **Viết tắt** | **Giải nghĩa** |
|:---:|---|
| ADAS | Advanced Driver Assistance System — Hệ thống Hỗ trợ Lái xe Nâng cao |
| ADE | Average Displacement Error — Sai số dịch chuyển trung bình (mét, trên góc nhìn BEV) |
| AEB | Autonomous Emergency Braking — Phanh khẩn cấp tự động |
| BEV | Bird's-Eye View — Góc nhìn từ trên xuống mặt phẳng đường |
| BBox | 2D Bounding Box — Hộp giới hạn 2D (`[x1, y1, x2, y2]` theo pixel ảnh) |
| CI/CD | Continuous Integration / Continuous Delivery — Tích hợp và triển khai liên tục |
| CSI | Camera Serial Interface — Giao tiếp camera MIPI CSI-2 trên NVIDIA Jetson |
| DA-V2 | Depth Anything V2 — Mô hình nền tảng ước lượng độ sâu mét đơn mục |
| E2E | End-to-End — Toàn tuyến từ đầu vào nhận thức đến quyết định cảnh báo |
| FCW | Forward Collision Warning — Cảnh báo va chạm phía trước (ngưỡng tham chiếu theo ISO 15623) |
| FOE | Focus of Expansion — Tâm giãn nở quang học (điểm tụ khi xe đi thẳng) |
| FPS | Frames Per Second — Số khung hình trên giây |
| HUD | Head-Up Display — Lớp hiển thị cảnh báo trực quan phủ trên video camera |
| IoU | Intersection over Union — Tỷ lệ giao trên hợp |
| ISO | International Organization for Standardization — Tổ chức Tiêu chuẩn hóa Quốc tế |
| KLT | Kanade–Lucas–Tomasi — Thuật toán bám vết luồng quang học thưa |
| LDW | Lane Departure Warning — Cảnh báo chệch làn đường (ngưỡng tham chiếu theo ISO 17361) |
| MAE | Mean Absolute Error — Sai số tuyệt đối trung bình |
| mAP | Mean Average Precision — Độ chính xác trung bình (`mAP50`, `mAP50-95`) |
| MOT | Multi-Object Tracking — Bám vết đa đối tượng (`MOTA`, `IDF1`, `HOTA`) |
| NMS | Non-Maximum Suppression — Triệt tiêu cực đại không cục bộ |
| NVMM | NVIDIA Memory Management — Bộ đệm phần cứng zero-copy trên Jetson |
| ONNX | Open Neural Network Exchange — Định dạng trao đổi mạng nơ-ron mở |
| ORT | ONNX Runtime (`CUDAExecutionProvider`, `DmlExecutionProvider`, `CPUExecutionProvider`) |
| PMP | Project Management Plan — Kế hoạch Quản lý Dự án |
| RMSE | Root Mean Squared Error — Căn bậc hai sai số toàn phương trung bình |
| ROI | Region of Interest — Vùng quan tâm |
| SOTA | State of the Art — Công nghệ / mô hình tiên tiến nhất hiện nay |
| TRT | NVIDIA TensorRT — Trình biên dịch suy luận GPU hiệu năng cao |
| TTC | Time-to-Collision — Thời gian dự kiến tới va chạm (giây) |
| UFLDv2 | Ultra Fast Lane Detection v2 — Mô hình phát hiện làn đường siêu nhanh v2 |
| VL2 | Virtual Lane 2 — Làn ảo lề phải suy diễn từ độ sâu 3D |
| VO | Visual Odometry — Đo hành trình thị giác |
| VRAM | Video Random Access Memory — Bộ nhớ GPU |
| VRU | Vulnerable Road User — Người tham gia giao thông dễ tổn thương (người đi bộ, xe đạp, người lái xe máy) |
| WBS | Work Breakdown Structure — Cấu trúc phân rã công việc |

<!-- pagebreak -->

# Danh mục Bảng

- **Bảng 1.1**: Thông tin đăng ký Đề tài Khóa luận (`FA26AI50`)
- **Bảng 2.1**: Cơ cấu nhóm, phân quyền phụ trách phân hệ và trách nhiệm
- **Bảng 2.2**: Cấu trúc phân rã công việc (WBS) qua các cột mốc dự án
- **Bảng 2.3**: Danh mục rủi ro kỹ thuật và biện pháp giảm thiểu
- **Bảng 3.1**: So sánh SOTA cấp hệ thống giữa các kiến trúc ADAS thị giác tích hợp
- **Bảng 3.2**: Tóm tắt đối sánh và lựa chọn mô hình lõi theo từng phân hệ
- **Bảng 4.1**: Các bộ dữ liệu chuẩn sử dụng cho huấn luyện, hiệu chuẩn và đánh giá toàn tuyến
- **Bảng 4.2**: Tham số quyết định an toàn theo chuẩn ISO 15623 (FCW) và ISO 17361 (LDW)
- **Bảng 5.1**: Kiến trúc đa luồng 5-Thread Không trễ hàng đợi của `adas_app v1.0.0`
- **Bảng 5.2**: Ma trận định tuyến phần cứng và đóng gói phát hành đa nền tảng
- **Bảng 5.3**: Kết quả xác thực 12 Cổng nghiệm thu ứng dụng (`adas_app v1.0.0`)
- **Bảng 6.1**: So sánh đa thế hệ mô hình phát hiện vật cản (Phân hệ 1) trên BDD100K (100 Epochs, 10 lớp)
- **Bảng 6.2**: Đánh giá bám vết lọc lớp, Xác thực 3 hạt giống & Ablation `track_low_thresh` của ByteTrack (KITTI 21 chuỗi / 8,008f & 834f)
- **Bảng 6.3**: Kết quả thực nghiệm phát hiện làn đường (Phân hệ 2) trên CULane & KITTI Replay
- **Bảng 6.4**: Kết quả độ sâu đơn mục & TTC hiệu chuẩn theo LiDAR (Chế độ chuẩn 518 px & Chế độ nén 21 chuỗi không rò rỉ)
- **Bảng 6.5**: So sánh Trước vs. Sau tối ưu ONNX/TensorRT của Master Pipeline `v6.0` (Parity & Speed Gates trên Tesla T4)
- **Bảng 6.6**: Phân rã độ trễ thời gian thực theo từng công đoạn của Master Pipeline `v6.0` (21 chuỗi KITTI / 8,008 Frames, Tesla T4)
- **Bảng 6.7**: Kết quả xác thực 11 Cổng vi sai & động học Clothoid hợp nhất (`offline_replay_benchmark.py`, 834 Frames)
- **Bảng 6.8**: Thực nghiệm Ablation Toàn tuyến 9 Biến thể Cùng Phiên GPU (834 Khung KITTI, NVIDIA Tesla T4)
- **Bảng A.1**: Sổ đăng ký các lần chạy thực nghiệm chính thức và bằng chứng toàn vẹn mật mã (`SHA-256`)

# Danh mục Hình

- **Hình 3.1**: So sánh SOTA cấp hệ thống giữa các kiến trúc ADAS thị giác tích hợp
- **Hình 4.1**: Kiến trúc Master Pipeline Cộng hưởng Tách rời (`1 -> 3 -> 2 -> 4`, `v6.0`)
- **Hình 5.1**: Hộp thoại khởi tạo động cơ khởi động nguội & làm nóng Warmup x10 (`adas_app v1.0.0`)
- **Hình 5.2**: Chế độ Desktop Split-View — Nguồn đầu vào, GPU Backend & Ngân sách độ trễ 6 công đoạn (Tab `Source`)
- **Hình 5.3**: Điều khiển nhận thức trực tiếp & Bảng xếp hàng mục tiêu ISO 8 dòng thống nhất trên HUD
- **Hình 5.4**: Hiệu chuẩn tham số ngoại camera tương tác & Tự động hiệu chuẩn chân trời Auto-FOE (Tab `Calib`)
- **Hình 5.5**: Điều khiển các chế độ HUD & Công tắc bật/tắt độc lập `[EGO]` / `[OUT]` (Tab `HUD`)
- **Hình 5.6**: Cấu hình ngưỡng an toàn ISO 15623 / ISO 17361 có khóa biên an toàn (Tab `Safety`)
- **Hình 5.7**: Chế độ Buồng lái Toàn màn hình (`F11`) kèm thanh điều khiển cảm ứng phía dưới
- **Hình 6.1**: Đường cong hội tụ huấn luyện `YOLOv10s` 100 Epochs trên BDD100K (10 lớp)
- **Hình 6.2**: Đường cong Precision-Recall (`BoxPR`) 10 lớp của `YOLOv10s` trên tập kiểm định BDD100K
- **Hình 6.3**: Ma trận nhầm lẫn chuẩn hóa 10 lớp của `YOLOv10s` trên BDD100K
- **Hình 6.4**: Đường biên Pareto phát hiện vật thể đa thế hệ YOLO (`mAP` vs. Độ trễ suy luận)
- **Hình 6.5**: Thí nghiệm Ablation `track_low_thresh` của ByteTrack trên 834 khung hình KITTI
- **Hình 6.6**: Chỉ số F1 của `UFLDv2 ResNet-18` trên 9 kịch bản lái xe CULane
- **Hình 6.7**: Biểu đồ đánh đổi Pareto phát hiện làn đường (Độ chính xác `F1` vs. Tốc độ GPU)
- **Hình 6.8**: Kiểm chứng chéo độ sâu `Depth Anything V2 Metric ViT-S` với LiDAR Velodyne 64 tia
- **Hình 6.9**: Phân tích độ chính xác vận tốc tiếp cận và TTC của bộ lọc `1D Adaptive Kalman`
- **Hình 6.10**: Ma trận đánh đổi 12 tổ hợp Bộ ước lượng Độ sâu × TTC
- **Hình 6.11**: Dòng thời gian rủi ro va chạm & TTC chuẩn ISO 15623 liên tục trên KITTI Tracking
- **Hình 6.12**: Biểu đồ phân rã độ trễ thời gian thực & Cổng Tối ưu hóa trên 21 chuỗi KITTI (8,008 Khung, Tesla T4)
- **Hình 6.13**: Kiểm chứng trực quan thoát cua của `ClothoidDepthVOEngine v5.1` (`Seq 0001`, Khung `0242`)
- **Hình 6.14**: Thư viện tình huống biên định tính từ bản chạy Tesla T4 (Che khuất gần & Hành lang hẹp, Bóng râm tương phản cao, Giao lộ không vạch & Vật thể nhỏ cự ly xa)

<!-- pagebreak -->

# I. Giới thiệu Đề tài

## 1. Tổng quan

### 1.1 Thông tin Đề tài

**Bảng 1.1**: Thông tin đăng ký Đề tài Khóa luận (`FA26AI50`).

| Thuộc tính | Chi tiết |
| :--- | :--- |
| **Mã đề tài** | `FA26AI50` (Môn học: `AIP491` — Đồ án Tốt nghiệp Trí tuệ Nhân tạo) |
| **Tên tiếng Anh** | Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance |
| **Tên tiếng Việt** | Hệ thống hỗ trợ lái xe thời gian thực dựa trên thị giác máy tính: nhận diện làn đường, vật cản và cảnh báo va chạm |
| **Thời gian thực hiện** | Tháng 09/2026 – Tháng 12/2026 |
| **Giảng viên hướng dẫn** | Thầy Nguyễn Xuân Huy (`Huynx23@fe.edu.vn`), Thầy Nguyễn Quốc Trung (`trungnq46@fe.edu.vn`) |
| **Thành viên nhóm** | Nguyễn Trần Minh Quân (`SE194342`, Nhóm trưởng), Nguyễn Minh Triết (`SE194257`), Đỗ Khang (`SE196305`) |
| **Nền tảng mục tiêu** | NVIDIA Tesla T4 (Kiểm định Cloud), Windows 10/11 `x64` (`RTX CUDA/TRT` & `DirectML`), NVIDIA Jetson Orin Nano (`JetPack 6 aarch64`) |

### 1.2 Tổng quan Đề tài

Đồ án tốt nghiệp này nghiên cứu, xây dựng và triển khai trọn vẹn một **Hệ thống Hỗ trợ Lái xe Nâng cao Thời gian thực Chỉ dùng Thị giác (Only-Vision Real-Time ADAS)** vận hành duy nhất từ một camera RGB đơn mục hướng về phía trước. Thay vì chỉ đánh giá các mô hình học sâu rời rạc trong kịch bản tĩnh, dự án hợp nhất ba phân hệ nhận thức đã được kiểm chứng độc lập—Phát hiện & Bám vết đa vật thể, Phát hiện làn đường & LDW, và Ước lượng độ sâu mét đơn mục & TTC—vào một lõi hợp nhất động học 3D tất định (`ClothoidDepthVOEngine v5.1`) và một ứng dụng desktop/nhúng đa nền tảng độc lập (`adas_app v1.0.0`).

Cấu trúc các phần tiếp theo của báo cáo gồm:
- **Chương I** trình bày bối cảnh an toàn giao thông, mục tiêu đo lường được, phát biểu bài toán, ý nghĩa và phạm vi giới hạn của đề tài.
- **Chương II** mô tả tổ chức nhóm, Cấu trúc phân rã công việc (WBS), quản trị rủi ro và quy trình đảm bảo chất lượng.
- **Chương III** tổng quan các công trình tiên tiến (SOTA) ở cả cấp phân hệ đơn lẻ lẫn mạng lái xe đa nhiệm tích hợp.
- **Chương IV** trình bày các bộ dữ liệu, công thức toán học, kiến trúc mô-đun cộng hưởng tách rời và quy trình huấn luyện/đánh giá.
- **Chương V** chi tiết hóa kiến trúc phần mềm `adas_app v1.0.0`, bộ định tuyến tối ưu ONNX/TensorRT, thiết kế giao diện UI/UX, đóng gói triển khai và kiểm thử tự động.
- **Chương VI** báo cáo toàn bộ số liệu thực nghiệm đo trên phần cứng GPU thật, các thí nghiệm ablation, phân tích ca lỗi và đánh đổi kỹ thuật.
- **Chương VII** tổng kết kết quả, đóng góp kỹ thuật, các giới hạn trung thực và hướng phát triển, tiếp theo là **Tài liệu tham khảo chuẩn IEEE (Chương VIII)** và **Phụ lục (Chương IX)**.

## 2. Bối cảnh đề tài

Tai nạn giao thông đường bộ vẫn là mối lo ngại y tế công cộng lớn trên toàn cầu, trong đó yếu tố con người như mất tập trung thoáng qua, phản xạ phanh chậm và chệch làn ngoài ý muốn chiếm tỷ trọng lớn trong các va chạm có thể phòng tránh. Các Hệ thống Hỗ trợ Lái xe Nâng cao hiện đại—đặc biệt là **Cảnh báo va chạm phía trước (FCW)** và **Cảnh báo chệch làn đường (LDW)**—giảm thiểu rủi ro này bằng cách giám sát liên tục hành lang lái phía trước và cảnh báo tài xế trước khi tình huống nguy hiểm trở nên không thể đảo ngược.

Trên các dòng ô tô thương mại, gói ADAS thường dựa vào tổ hợp LiDAR, radar sóng milimet và cụm camera stereo hiệu chuẩn. Dù hiệu quả, phần cứng đa cảm biến làm tăng mạnh chi phí linh kiện, độ phức tạp dây dẫn và chi phí hiệu chuẩn, hạn chế khả năng tiếp cận trên xe phổ thông, camera hành trình hậu mãi và các thị trường đang phát triển như Việt Nam. Những bước tiến mới của các bộ phát hiện nhẹ (`YOLOv10`), mạng làn neo lai (`UFLDv2`) và mô hình nền tảng độ sâu mét đơn mục (`Depth Anything V2`) nay cho phép khôi phục đồng thời ngữ nghĩa giao thông 2D, hình học mặt đường và khoảng cách mét vật lý từ **một camera RGB tiêu chuẩn duy nhất**—với điều kiện các mô hình được hiệu chuẩn chuẩn xác, hợp nhất trong không gian 3D và tăng tốc đạt ngân sách thời gian thực.

## 3. Mục tiêu đề tài

Đề tài xác lập 6 mục tiêu kỹ thuật cụ thể, có thể kiểm chứng định lượng:

1. **Phát hiện & Bám vết đa vật thể giao thông thời gian thực (Phân hệ 1)**: Tinh chỉnh bộ phát hiện không NMS (`YOLOv10s`) trên tập dữ liệu đô thị 10 lớp BDD100K kết hợp bộ bám vết 2 tầng gọn nhẹ (`StandaloneByteTracker`) đạt độ trễ tất định (`<= 10 ms` PyTorch / `<= 5 ms` TensorRT) với số lần đổi nhãn ID tối thiểu.
2. **Phát hiện làn đường & Cảnh báo chệch làn (Phân hệ 2)**: Tích hợp `UFLDv2 ResNet-18` kèm làm mượt thời gian và nhận thức ngữ cảnh đường (giao lộ, đường hẹp) để trích xuất ranh giới làn vật lý và tính độ lệch ngang theo ngưỡng tham chiếu **ISO 17361**.
3. **Ước lượng độ sâu mét đơn mục & TTC (Phân hệ 3)**: Tích hợp `Depth Anything V2 Metric ViT-S` (`max_edge = 518 px`), hiệu chuẩn tỷ lệ mét với dữ liệu chuẩn LiDAR Velodyne 64 tia (`MAE_Z <= 1.0 m` ở chế độ độc lập độ phân giải đầy đủ; hiệu chuẩn Huber không rò rỉ dữ liệu ở chế độ nén thời gian thực), và tính vận tốc tiếp cận cùng Thời gian tới va chạm (`TTC`) qua bộ lọc `1D Adaptive Kalman` kèm dự phòng `Optical Looming` theo ngưỡng tham chiếu **ISO 15623**.
4. **Hợp nhất động học 3D cộng hưởng (`ClothoidDepthVOEngine v5.1`)**: Hợp nhất cả 3 phân hệ thành lõi hành lang xe thống nhất ước lượng vận tốc/tốc độ xoay góc xe từ luồng quang học + độ sâu đơn mục, triệt tiêu trôi hành lang khi xe dừng (`0.000 px`), tuyệt đối không vẽ đè lên VRU (`vru_draw_over = 0`) và siết chặt cổng lọc trong làn nhằm loại bỏ báo động giả FCW.
5. **Tăng tốc thời gian thực đa nền tảng (`<= 35.0 ms` / `>= 30 FPS`)**: Xuất các mô hình ONNX Mixed-FP16 khả chuyển và xây dựng bộ định tuyến suy luận ONNX/TensorRT tự động được bảo vệ bởi Cổng Tương đương Số học (`Depth MAE <= 0.04 m`, `0 NaN`) và Cổng Tốc độ, giữ bộ nhớ GPU đỉnh dưới `2.0 GB VRAM`.
6. **Ứng dụng đa nền tảng sẵn sàng vận hành (`adas_app v1.0.0`)**: Bàn giao ứng dụng PySide6 độc lập song ngữ (`EN`/`VI`) hỗ trợ Windows x64 (`DirectML` và `CUDA/TensorRT`) cùng NVIDIA Jetson Orin Nano (`JetPack 6 aarch64`), tích hợp nạp nóng YAML, hiệu chuẩn tương tác, cảnh báo âm thanh ISO, ghi hộp đen 5 tệp (`REC`), truyền phát MJPEG không màn hình và kiểm thử hồi quy tự động.

## 4. Phát biểu bài toán

Xây dựng một hệ thống Only-Vision ADAS tin cậy từ một camera đơn mục đặt ra 4 thách thức kỹ thuật đan xen mà các nguyên mẫu nghiên cứu mã nguồn mở hiện nay chưa giải quyết đồng thời:

1. **Thiếu độ sâu mét trong các mạng lái xe đa nhiệm**: Các mô hình hợp nhất phổ biến (`YOLOP`, `HybridNets`, `YOLOPv2`) xuất mặt nạ vùng đi được 2D và phân đoạn làn nhưng **không xuất bản đồ độ sâu mét**. Thiếu khoảng cách vật lý tính bằng mét ($Z$) và vận tốc tiếp cận ($v_z$), không thể tính toán cảnh báo FCW chuẩn ISO 15623.
2. **Báo động va chạm giả khi thiếu cổng lọc hành lang làn xe**: Ngược lại, các mô hình ước lượng khoảng cách đơn mục theo khung hình (`Dist-YOLO`, `DECADE`) dự đoán khoảng cách từng hộp mà không mô hình hóa hành lang cong của xe. Trên đường cong, giao lộ hoặc phố đô thị có xe đỗ ven đường, việc xét gần theo hộp 2D gây báo động giả FCW liên tục với xe ở làn bên cạnh.
3. **Bất ổn định theo thời gian & nhập nhằng tỷ lệ ở thị giác đơn mục**: Dự đoán độc lập từng khung hình thường bị rung hộp giới hạn, nhấp nháy vạch làn, nhiễu độ sâu ở mép vật thể và hiện tượng "vẫy đuôi" hành lang khi vào/thoát cua. Các chỉ số tĩnh từng khung (`mAP`, `F1`) che khuất hoàn toàn các lỗi thời gian này nếu không có các cổng kiểm chứng liên khung.
4. **Ràng buộc nghiêm ngặt về độ trễ thời gian thực & bộ nhớ thiết bị biên**: Chạy tuần tự 3 mạng nơ-ron sâu cùng đo hành trình thị giác 3D bằng Python/PyTorch thuần dễ vượt `50–80 ms`/khung (`< 20 FPS`) và tràn VRAM thiết bị biên. Đạt `<= 35.0 ms` (`>= 30 FPS`) và `< 2.0 GB VRAM` trên một GPU đòi hỏi tối ưu hóa kỷ luật (TensorRT/ONNX-CUDA, chồng lấn CPU–GPU, bộ đệm không trễ và bám vết thuần NumPy).

## 5. Ý nghĩa của đề tài

- **Ý nghĩa học thuật**: Chứng minh định lượng rằng **Kiến trúc Mô-đun Cộng hưởng Tách rời** kết hợp các mô hình chuyên biệt giai đoạn 2022–2024 (`YOLOv10s`, `UFLDv2`, `Depth Anything V2`) với động học Clothoid 3D vừa triệt tiêu xung đột gradient của mạng đa nhiệm, vừa giải quyết lỗ hổng thiếu độ sâu mét, mà vẫn giữ được tốc độ thời gian thực (**`38.50 FPS` / `25.98 ms`** trên toàn bộ 21 chuỗi KITTI với Tesla T4). Đề tài đồng thời đóng góp bộ kiểm chứng vi sai thời gian 11 cổng (`H1–H5`, `G1–G6`, `SAFETY`) cùng bộ ablation 9 biến thể trên cùng GPU đánh giá tính nhất quán vật lý liên khung thay vì trung bình rời rạc.
- **Ý nghĩa thực tiễn & công nghiệp**: Cung cấp nền tảng phần mềm ADAS chi phí thấp chỉ dùng camera, vận hành không cần LiDAR/radar trên laptop Windows phổ thông (`DirectML`), máy trạm RTX (`CUDA/TensorRT`) và máy tính biên giá hợp lý (`NVIDIA Jetson Orin Nano 8 GB`). Hệ thống cấu hình YAML mô-đun (`16:9` Active Driving ROI Band + tự hiệu chuẩn `Auto-FOE`) cho phép thích nghi nhanh với nhiều loại xe (sedan, SUV, camera hành trình) mà không cần huấn luyện lại trọng số.

## 6. Phạm vi và giới hạn đề tài

### Phạm vi thực hiện (Bao gồm)
- Nhận thức hướng trước từ camera RGB đơn mục phủ 10 lớp giao thông BDD100K (phương tiện và VRU), ranh giới làn vật lý/ảo, độ sâu mét dày đặc (`0.5–80.0 m`) và bám vết hành lang Clothoid 3D.
- Hiển thị HUD trực quan, cảnh báo âm thanh không chặn luồng theo ngưỡng tham chiếu ISO 15623 (FCW) / ISO 17361 (LDW), hiệu chuẩn tương tác, ghi hộp đen 5 tệp có băm kiểm chứng (`REC`) và truyền phát MJPEG không màn hình.
- Kiểm định định lượng trên **100% toàn bộ 21 chuỗi KITTI Tracking (`8,008` khung hình liên tiếp)** kèm bộ ablation 9 biến thể và 11 cổng vi sai trên tập chuẩn 834 khung (`0000`, `0001`, `0002`), tập kiểm định BDD100K, tập kiểm chứng tương đương FP16 9 kịch bản CULane và bộ kiểm thử phần mềm tự động (`28/28 pytest`).

### Các giới hạn minh bạch (Ngoài phạm vi hiện tại)
- **Chỉ dừng ở mức Cảnh báo Tư vấn (SAE Level 0)**: Hệ thống chỉ phát cảnh báo hình ảnh và âm thanh; **không** can thiệp vào bus CAN điều khiển vô-lăng hay chân phanh (không thực thi AEB hay LKA).
- **Chuyển dịch miền thời tiết xấu & ban đêm**: Đánh giá toàn tuyến chính tập trung vào điều kiện ban ngày của KITTI Tracking và BDD100K/CULane; mưa lớn, sương mù dày, tuyết và chói đèn pha ban đêm cực đoan vẫn là điều kiện biên thách thức với thị giác chỉ dùng camera.
- **Đo đạc phần cứng mục tiêu**: Độ trễ GPU toàn tuyến trên 21 chuỗi (`8,008` khung hình: **`25.98 ms / 38.50 FPS`**, `P95 = 29.52 ms`) được đo thực tế trên **NVIDIA Tesla T4**; trong khi gói triển khai `jetson-bundle` (`aarch64` JetPack 6), trần VRAM (`1.70 GB < 8 GB`) và luồng GStreamer CSI đã được xây dựng và kiểm chứng cấu trúc, nhật ký đo FPS thực địa trên bo mạch NVIDIA Jetson Orin Nano gắn xe thật được xếp vào bước kiểm thử thực địa sau Review 3.
- **Khảo sát người dùng chính thức (UAT)**: Việc kiểm chứng tập trung vào 12 cổng nghiệm thu kỹ thuật và các chuẩn đối sánh tất định; khảo sát trải nghiệm tài xế quy mô lớn (SUS/CSAT) nằm ngoài khung thời gian học kỳ và được ghi nhận ở phần hướng phát triển tương lai.

<!-- pagebreak -->

# II. Kế hoạch Quản lý Dự án

## 1. Làm việc nhóm

### 1.1 Cơ cấu nhóm và phân công vai trò

Nhóm `FA26AI50` gồm ba sinh viên năm cuối ngành Trí tuệ Nhân tạo, được tổ chức theo mô hình phụ trách phân hệ rõ ràng nhưng dùng chung hợp đồng dữ liệu thống nhất (`FrameRecord v1.0.0`) và kho mã nguồn duy nhất (`/KLTN-ADAS`).

**Bảng 2.1**: Cơ cấu nhóm, phân quyền phụ trách phân hệ và trách nhiệm.

| Thành viên | Mã SV | Vai trò | Phạm vi kỹ thuật phụ trách chính |
| :--- | :---: | :--- | :--- |
| **Nguyễn Trần Minh Quân** | `SE194342` | Nhóm trưởng & Phụ trách Phân hệ 2 | Phát hiện làn đường (`UFLDv2 ResNet-18`), đánh giá 9 kịch bản CULane, làm mượt làn theo thời gian, logic LDW (ISO 17361), điều phối tiến độ cột mốc. |
| **Nguyễn Minh Triết** | `SE194257` | Phụ trách Phân hệ 1 & Tích hợp Hệ thống | Phát hiện vật thể (`YOLOv10s` huấn luyện BDD100K & so sánh đa thế hệ), `StandaloneByteTracker`, `ClothoidDepthVOEngine v5.1`, tối ưu ONNX/TRT, phát triển & đóng gói `adas_app v1.0.0`. |
| **Đỗ Khang** | `SE196305` | Phụ trách Phân hệ 3 | Độ sâu mét đơn mục (`Depth Anything V2 ViT-S`), hiệu chuẩn OLS LiDAR 64 tia, trích xuất ROI 20%, bộ ước lượng TTC `1D Adaptive Kalman` & `Optical Looming` (ISO 15623). |

### 1.2 Kế hoạch giao tiếp và phối hợp

- **Kiểm tra tiến độ hàng tuần cùng GVHD**: Họp định kỳ với Thầy Nguyễn Xuân Huy và Thầy Nguyễn Quốc Trung để rà soát nhật ký thực nghiệm, điều chỉnh kiến trúc và bảo vệ các mốc Review 1 / Review 2 / Review 3.
- **Đồng bộ kỹ thuật**: Quy trình Git trên kho mã chung (`/KLTN-ADAS`) tuân thủ bộ bất biến kỹ thuật gốc (`AGENTS.md`, `.agents/rules/00..04`), hợp đồng dữ liệu liên phân hệ và kiểm toán tĩnh tự động (`scripts/audit_adas_rules.py`).
- **Tài liệu bàn giao**: Mọi chặng phát triển đều lưu kế hoạch triển khai và báo cáo nghiệm thu tại `implementation_plans/` kèm bảng băm mật mã (`SHA256SUMS.txt`) cho toàn bộ đầu ra thực nghiệm.

## 2. Phương pháp quản lý dự án

### 2.1 Cấu trúc phân rã công việc (WBS)

Dự án tuân theo vòng đời kỹ thuật lặp 4 giai đoạn—từ kiểm định độc lập từng phân hệ đến hợp nhất 3D, tăng tốc suy luận và bàn giao ứng dụng đa nền tảng.

**Bảng 2.2**: Cấu trúc phân rã công việc (WBS) qua các cột mốc dự án.

| Giai đoạn | Cột mốc / Nhóm công việc | Sản phẩm bàn giao chính | Cổng xác thực (Verification Gate) |
| :--- | :--- | :--- | :--- |
| **Giai đoạn 1: Nghiên cứu & Phân hệ** | Review 1 & Benchmark phân hệ (`TR`, `QU`, `KH`) | Huấn luyện YOLO đa thế hệ (BDD100K), ablation ByteTrack, đánh giá UFLDv2 CULane, hiệu chuẩn LiDAR DA-V2 & ma trận 12 tổ hợp TTC. | Replay độc lập 834 khung hình KITTI & tài liệu đối sánh SOTA. |
| **Giai đoạn 2: Hợp nhất 3D Master** | Master Pipeline `v3.0 -> v5.1` (`synergistic_v3`) | `ClothoidDepthVOEngine v5.1`, Hình học mặt đường 3D có mặt nạ vật thể, `VL2`, Hành lang 5 làn, Cổng lọc làn xe nghiêm ngặt, `Auto-FOE`. | `offline_replay_benchmark.py`: `UNIFIED MASTER ALL_PASS (H1–H5 + G1–G6 + SAFETY)`. |
| **Giai đoạn 3: Tăng tốc & Kiểm định Toàn tập** | Master Pipeline `v5.4 -> v6.0` (ONNX / TensorRT) | Xuất `.onnx` Mixed-FP16 khả chuyển (`YOLOv10s`, `DA-V2`, `UFLDv2`), `UnifiedInferenceBackend`, Parity/Speed Gates, kiểm định 21 chuỗi (`8,008f`) & ablation 9 biến thể trên Tesla T4. | `mean_ai_latency_ms = 25.98 ms` (`38.50 FPS`), `P95 = 29.52 ms`, `Depth MAE = 0.0217 m`, `Peak VRAM = 1.70 GB`. |
| **Giai đoạn 4: Ứng dụng & Đóng gói** | `adas_app v1.0.0` (Chặng `M1 -> M6`) | Ứng dụng PySide6 độc lập (Desktop Split-View & Cockpit), song ngữ EN/VI, âm thanh ISO, hộp đen 5 tệp `REC`, MJPEG server, đóng gói 3 mục tiêu `package_release.py`, CI & Hướng dẫn song ngữ. | `28/28 pytest PASSED`, `12/12` Cổng nghiệm thu, `audit_adas_rules.py` mã thoát `0`. |

### 2.2 Quản trị rủi ro

**Bảng 2.3**: Danh mục rủi ro kỹ thuật và biện pháp giảm thiểu.

| Mã rủi ro | Mô tả rủi ro | Mức độ | Biện pháp giảm thiểu đã triển khai |
| :---: | :--- | :---: | :--- |
| **R1** | Độ trễ thời gian thực vượt quá `35.0 ms` khi chạy tuần tự 3 mạng nơ-ron sâu. | Cao | Xuất mô hình Mixed-FP16 ONNX/TensorRT, thay tracker phụ thuộc `ultralytics`/`scipy` bằng `StandaloneByteTracker` thuần NumPy, tối ưu chồng lấn CPU–GPU (đạt `25.98 ms` trên 8,008 khung). |
| **R2** | Tràn số TensorRT FP16 ở nhánh `RefineNet` của `UFLDv2` hoặc lệch độ chính xác ở `DepthAnythingV2`. | Cao | Tự động hóa `Depth Numerical Parity Gate` (`MAE <= 0.04 m`, `0 NaN`) và `Speed Gate` có fallback theo từng mô hình + bảo vệ ép kiểu FP32 cho `UFLDv2` trên Jetson TRT. |
| **R3** | Tích tụ độ trễ hàng đợi camera hoặc ngắt kết nối đột ngột USB/CSI làm sập ứng dụng. | Trung bình | Bộ đệm không khóa `LatestFrameSlot (maxsize = 1, Drop-Oldest)` triệt tiêu trễ hàng đợi; trạng thái `CAMERA_RECONNECTING` tự tắt âm thanh và kết nối lại an toàn. |
| **R4** | Xung đột không gian tên `onnxruntime-gpu` vs. `onnxruntime-directml` trên Windows, hoặc `opencv-python` từ PyPI ghi đè GStreamer trên Jetson. | Cao | Cô lập 3 cấu hình đóng gói (`win-dml`, `win-rtx`, `jetson-bundle`) và cơ chế bảo vệ `--system-site-packages` trong `setup_jetson.sh`. |
| **R5** | Báo động giả FCW/LDW khi xe dừng đèn đỏ, qua giao lộ hoặc vào đường cong. | Cao | Khóa trôi tĩnh (`0.000 px`), chuyển LDW sang Standby tại giao lộ/đường hẹp, cổng lọc hành lang Clothoid nghiêm ngặt và tự động tắt còi khi `is_ego_stationary == True`. |

### 2.3 Quản lý chất lượng

Chất lượng kỹ thuật được bảo đảm qua 4 lớp kiểm chứng tự động, tất định:
1. **Quy tắc Liêm chính Khoa học (`AGENTS.md` + `scripts/audit_adas_rules.py`)**: Cấm gán cứng/giả lập số liệu, cấm cắt xén khung hình heuristic (`100%` toàn bộ 21 chuỗi / `8,008` khung hình KITTI và bộ đối chứng 834 khung), Fail-Fast khi đầu ra bất hợp lệ và đường dẫn khả chuyển.
2. **Bộ đối chứng vi sai động học (`scripts/offline_replay_benchmark.py`)**: Mọi thay đổi lõi hợp nhất bắt buộc vượt qua toàn bộ 11 cổng hồi quy (`H1–H5`, `G1–G6`, `SAFETY`).
3. **Bộ kiểm thử phần mềm tự động (`adas_app/tests/`)**: Kiểm thử đơn vị, tích hợp, giao diện Qt6 không màn hình, suy luận ONNX trực tiếp và đóng gói phát hành qua `pytest`.
4. **Tích hợp liên tục (`.github/workflows/ci.yml`)**: Tự động chạy `scripts/audit_adas_rules.py` và `pytest adas_app/tests/ -v` trên mỗi lần đẩy mã và pull request vào nhánh `main`.

### 2.4 Ngân sách và nguồn lực (Tùy chọn)

Dự án được triển khai với chi phí tiền mặt bằng không nhờ tận dụng tài nguyên GPU đám mây miễn phí (Kaggle NVIDIA Tesla T4 16 GB) cho huấn luyện và đánh giá 834 khung hình, laptop Windows cá nhân cho lập trình/kiểm thử cục bộ (`DirectML`/CPU) và ngăn xếp mã nguồn mở (`Python`, `PySide6`, `OpenCV`, `ONNX Runtime`, `TensorRT`). Việc triển khai lên bo mạch NVIDIA Jetson Orin Nano Developer Kit (`~249–499 USD` phần cứng giáo dục) được hỗ trợ trực tiếp qua gói `jetson-bundle`.

### 2.5 Quy trình quản lý thay đổi

Mọi thay đổi kiến trúc hoặc mô hình nền (như chuyển sang `Depth Anything V2 Metric` thay `Dist-YOLO`, chuyển từ `Theil-Sen` sang `1D Adaptive Kalman + Optical Looming`, nâng cấp từ lọc đa thức lên `ClothoidDepthVOEngine v5.1`) đều phải có luận chứng kỹ thuật bằng văn bản, thống nhất với GVHD và vượt qua kiểm chứng lại trên bộ đối chứng 834 khung hình KITTI trước khi hợp nhất vào nhánh `main`.

### 2.6 Đóng dự án và nghiệm thu

Sau khi hoàn thành cột mốc `M6` (`adas_app v1.0.0`), công tác đóng dự án bao gồm: (1) đóng băng mã nguồn đã kiểm chứng và bảng băm mật mã `SHA256SUMS.txt`, (2) xuất các gói phát hành độc lập (`win-dml`, `win-rtx`, `jetson-bundle`) kèm Hướng dẫn sử dụng song ngữ, (3) kết xuất video demo đầy đủ 834 khung hình ở chế độ Desktop và Cockpit từ dữ liệu thật `Pipeline_test_v5.4`, và (4) hoàn thiện quyển Báo cáo Khóa luận Tốt nghiệp cùng bài thuyết trình bảo vệ Review 3.

<!-- pagebreak -->

# III. Các Hệ thống Hiện có / Tổng quan Nghiên cứu (State of the Art)

## 1. Tổng quan lĩnh vực

Hệ thống Hỗ trợ Lái xe Nâng cao dựa trên thị giác (Vision-based ADAS) là nhánh trọng tâm của giao thông thông minh và thị giác máy tính, tập trung vào hiểu ngữ cảnh mặt đường thời gian thực từ camera gắn trên xe. Ở cấp độ SAE Level 0 (Hỗ trợ / Cảnh báo tài xế), hai chức năng an toàn có tác động lớn nhất được chuẩn hóa quốc tế là **Cảnh báo va chạm phía trước (FCW — ISO 15623)** [1] và **Cảnh báo chệch làn đường (LDW — ISO 17361)** [2].

Để cung cấp đồng thời cả FCW và LDW tin cậy từ một camera đơn mục hướng trước, hệ thống cần điều phối bốn tác vụ nhận thức và suy luận khác biệt trong cùng một trần độ trễ thời gian thực nghiêm ngặt ($\le 35.0\text{ ms}$/khung hình):
1. **Phát hiện vật thể giao thông & Bám vết đa đối tượng (MOT)**: Định vị phương tiện và VRU, duy trì định danh ID ổn định qua các khung hình liên tiếp.
2. **Phát hiện ranh giới làn đường**: Khôi phục hình học làn trái/phải của xe dưới điều kiện bị che khuất, bóng đổ, vạch mờ và đường cong.
3. **Ước lượng độ sâu mét đơn mục**: Suy luận khoảng cách vật lý tính bằng mét ($Z$) tới mọi vật cản và điểm mặt đường mà không cần LiDAR hay sai khác stereo.
4. **Hợp nhất không-thời gian & Đánh giá rủi ro**: Chiếu các vật thể vào hành lang lái của xe, ước lượng vận tốc tiếp cận ($v_z$) và Thời gian tới va chạm ($TTC$), đồng thời loại bỏ báo động giả tại giao lộ, lúc dừng xe và ở các làn bên cạnh.

## 2. Bối cảnh lịch sử

Các hệ thống ADAS thị giác giai đoạn đầu (2000–2015) dựa vào đặc trưng thị giác thủ công: dò biên Canny và biến đổi Hough cho vạch làn, bộ phân loại Haar/HOG+SVM cho phương tiện, và ánh xạ phối cảnh ngược mặt phẳng (IPM) hoặc khớp stereo (`StereoSGBM` [3]) để ước lượng khoảng cách. Dù nhẹ về tính toán, các phương pháp thủ công này suy giảm mạnh trước bóng cây, mặt đường ướt phản chiếu, thay đổi góc ngẩng xe và giao thông đô thị phức tạp.

Giai đoạn 2016–2021, mạng nơ-ron tích chập sâu đã thay đổi từng trụ cột nhận thức: bộ phát hiện một tầng (`YOLOv3–v5`) tăng tốc phát hiện 2D; các mạng làn không gian/neo (`SCNN` [4], `UFLD` [5], `LaneATT` [6]) thay thế đường thẳng Hough; và mạng độ sâu tự giám sát (`Monodepth2`) mở đường cho ước lượng độ sâu tương đối. Song song đó, các mạng đa nhiệm toàn cảnh (`YOLOP` [7], `HybridNets` [8], `YOLOPv2` [9]) chứng minh một khung xương CNN dùng chung có thể xuất đồng thời hộp vật thể 2D, mặt nạ vùng đi được và mặt nạ làn.

Từ 2022 đến 2025, ba đột phá lớn đã định hình lại thiết kế ADAS đơn mục thời gian thực:
- **Phát hiện vật thể đầu-cuối không NMS (`YOLOv10` [10])**: Triệt tiêu dao động độ trễ hậu xử lý NMS nhờ cơ chế gán nhãn kép nhất quán.
- **Phát hiện làn theo neo lai hàng/cột (`UFLDv2` [11])**: Đạt $> 200\text{ FPS}$ trên GPU bằng cách quy bài toán định vị làn về phân loại thứ tự trên lưới neo lai thưa.
- **Mô hình nền tảng độ sâu mét đơn mục (`Depth Anything V2` [12], `UniDepth` [13], `Metric3D v2` [14])**: Ứng dụng Vision Transformer huấn luyện trên tập tổng hợp quy mô lớn để dự đoán bản đồ độ sâu mét dày đặc có khả năng tổng quát hóa zero-shot mạnh giữa các cấu hình camera.

## 3. Các nghiên cứu và lý thuyết nền tảng

### 3.1 Phát hiện vật thể và Bám vết đa đối tượng
- **YOLOv10 (Wang et al., NeurIPS 2024)** [10]: Giới thiệu cơ chế Gán nhãn Kép Nhất quán (nhánh huấn luyện một-nhiều cho tín hiệu giám sát giàu + nhánh suy luận một-một cho dự đoán không trùng lặp) cùng các cải tiến tối ưu hiệu năng (giảm mẫu tách rời không gian-kênh và khối dẫn hướng theo hạng). Loại bỏ NMS giúp độ trễ suy luận ổn định kể cả khi mật độ xe dày đặc.
- **ByteTrack (Zhang et al., ECCV 2022)** [15]: Đề xuất bám vết hai tầng (`BYTE`) dựa trên bộ lọc Kalman vận tốc không đổi và gán tuyến tính (`Hungarian` / Jonker–Volgenant). Tầng 1 khớp các phát hiện độ tin cậy cao với track đang hoạt động; tầng 2 tận dụng các phát hiện độ tin cậy thấp (`track_low_thresh`) để cứu các phương tiện bị che khuất một phần mà không cần mạng ReID ngoại hình nặng nề (`BoT-SORT` [16]).

### 3.2 Phát hiện làn đường và Cảnh báo chệch làn
- **SCNN (Pan et al., AAAI 2018)** [4] và **RESA (Zheng et al., AAAI 2021)** [17]: Mô hình hóa tính liên tục không gian tầm xa bằng truyền thông điệp theo lát cắt, đạt độ chính xác cao trên CULane nhưng bộ giải mã phân đoạn từng pixel khá nặng (`< 40 FPS`).
- **LaneATT (Tabelini et al., CVPR 2021)** [6] và **CLRNet (Zheng et al., CVPR 2022)** [18]: Dùng cơ chế chú ý theo neo và tinh chỉnh xuyên tầng (`79.7%` F1 trên CULane với CLRNet-DLA34), đánh đổi độ trễ khung xương lớn hơn để lấy độ chính xác.
- **UFLDv2 (Qin et al., IEEE TPAMI 2022)** [11]: Đưa ra biểu diễn neo lai giữa neo hàng (làn xe chạy) và neo cột (làn ngoài) trên khung xương ResNet-18 nhẹ, đạt `76.2%` F1 CULane ở tốc độ `> 200 FPS` trên Tesla T4—chừa dư ngân sách GPU cho độ sâu và phát hiện vật thể chạy đồng thời.

### 3.3 Độ sâu mét đơn mục và Cảnh báo va chạm
- **Dist-YOLO (Vajgl et al., MDPI Applied Sciences 2022)** [19] và **DECADE (Shahzad et al., IEEE/RSJ IROS 2024)** [20]: Gắn đầu hồi quy khoảng cách trực tiếp vào bộ phát hiện (`11.0%` Car MRE cho Dist-YOLO; `1.38 m` Car MAE cho DECADE). Tuy nhanh, nhóm này chỉ ước lượng khoảng cách cho các lớp có nhãn và không tạo ra hình học mặt đường dày đặc.
- **UniDepth (Piccinelli et al., CVPR 2024)** [13] và **Metric3D v2 (Hu, Yin et al., IEEE TPAMI 2024)** [14]: Cho độ chính xác độ sâu mét zero-shot rất cao (`AbsRel ~0.039–0.065` trên KITTI) nhờ `ViT-Base` (`110M` tham số) và `ViT-Large` (`300M+` tham số), nhưng tiêu tốn `2.8–3.5+ GB` VRAM và `45–55 ms`/khung—tự thân đã vượt quá toàn bộ ngân sách `35.0 ms` của hệ ADAS đa tác vụ.
- **Depth Anything V2 Metric Small (Yang et al., NeurIPS 2024)** [12]: Chưng cất tri thức từ mô hình thầy `ViT-Giant` huấn luyện trên nhãn tổng hợp sang mô hình `ViT-Small` nhỏ gọn (`24.8M` tham số) tinh chỉnh trên Virtual KITTI (`vkitti_vits`), vận hành ở mức `86.9 MB` VRAM tensor mô hình và chỉ mất `6.90 ms` trên ONNX-CUDA (`154 x 518` thời gian thực).

### 3.4 Các hệ thống ADAS đa nhiệm tích hợp
- **YOLOP (Wu et al., MIR 2022)** [7], **HybridNets (Vu et al., 2022)** [8], và **YOLOPv2 (Han et al., 2022)** [9]: Đại diện cho trường phái **All-in-One Panoptic Driving**. Bằng cách dùng chung một khung xương cho phát hiện, phân đoạn vùng đi được và phân đoạn làn, YOLOPv2 đạt `~91 FPS` và `76.5%` BDD100K `mAP50`. Tuy nhiên, không có kiến trúc nào trong nhóm này xuất ra độ sâu mét, khiến việc tính FCW định lượng theo TTC là bất khả thi nếu không bổ sung nhánh độ sâu ngoài.

## 4. Các tiến bộ công nghệ

Bốn tiến bộ kỹ thuật thực tiễn trực tiếp giúp hệ thống của nhóm đạt thời gian thực:
1. **Biên dịch suy luận đa nền tảng (`ONNX Opset 17` + `NVIDIA TensorRT` + `DirectML`)**: Tách biệt pha huấn luyện (PyTorch) và pha triển khai (đồ thị `.onnx` Mixed-FP16 khả chuyển biên dịch sang `.engine` đặc thù từng GPU) giúp giảm độ trễ suy luận `1.84x–3.23x` trên các mô hình được kích hoạt mà vẫn giữ nguyên tương đương số học.
2. **Đo hành trình thị giác đơn mục gắn vật lý & Động học Clothoid**: Kết hợp luồng quang học thưa KLT với bản đồ độ sâu mét khôi phục vận tốc xe ($v_{\text{ego}}$) và tốc độ xoay góc ($\omega$) không cần cảm biến CAN-bus, cho phép chiếu quỹ đạo Clothoid mượt $x(s) = \frac{1}{2}k_0 s^2 + \frac{1}{6}\gamma s^3$.
3. **Cắt dải vùng lái chủ động (Active Driving ROI Band)**: Cắt bỏ vùng bầu trời và nắp capo tĩnh trên camera hành trình `16:9` giúp bảo toàn tỷ lệ khung hình gốc của bộ suy luận độ sâu `154 x 518` mà không cần huấn luyện lại hay làm méo hình học phối cảnh.
4. **Đa luồng không khóa triệt tiêu trễ hàng đợi**: Bộ đệm khung hình đơn nguyên tử (`LatestFrameSlot`, `maxsize = 1`, ghi đè khung cũ nhất) loại bỏ hoàn toàn hiện tượng tích tụ trễ từ luồng USB/CSI trực tiếp.

## 5. So sánh các hệ thống hiện có

**Bảng 3.1**: So sánh SOTA cấp hệ thống giữa các kiến trúc ADAS thị giác tích hợp (*số liệu công bố trong bài báo gốc so với số liệu tự đo thực nghiệm trên Tesla T4*).

| Hệ thống / Nghiên cứu | Năm | Kiến trúc | Tác vụ hỗ trợ | Độ sâu mét dày đặc | Tính tất định độ trễ | Hiệu năng công bố / thực đo | Hạn chế chính đối với ADAS an toàn |
| :--- | :---: | :--- | :--- | :---: | :---: | :--- | :--- |
| **YOLOP** [7] | 2021 | All-in-One (CSPDarknet + 3 Heads) | Det + Drivable + Lane | Không | Phụ thuộc NMS | *Công bố*: BDD100K `mAP50 = 76.5%`, `~41 FPS` | Thiếu độ sâu mét; không tính được TTC / FCW chuẩn ISO 15623; xung đột gradient. |
| **HybridNets** [8] | 2022 | All-in-One (EfficientNet + BiFPN) | Det + Drivable + Lane | Không | Phụ thuộc NMS | *Công bố*: BDD100K `mAP50 = 77.3%`, `~30 FPS` | Thiếu độ sâu mét; băng thông bộ nhớ BiFPN cao trên GPU biên. |
| **YOLOPv2** [9] | 2022 | All-in-One (E-ELAN + 3 Decoders) | Det + Drivable + Lane | Không | Phụ thuộc NMS | *Công bố*: BDD100K `mAP50 = 76.5%`, `~91 FPS` | Thiếu độ sâu mét; mặt nạ vùng đi được 2D không có khoảng cách mét vật lý. |
| **Dist-YOLO** [19] | 2022 | Mô-đun (YOLO + Khoảng cách BBox) | Det + Khoảng cách vô hướng | Không (chỉ BBox) | Phụ thuộc NMS | *Công bố*: KITTI Car `MRE = 11.0%`, `>50 FPS` | Không có hình học mặt đường dày đặc; thiếu phát hiện làn để lọc trong làn. |
| **DECADE** [20] | 2024 | Gắn Detector (Pose + Dist DNN) | Det + Khoảng cách ô tô | Không (chỉ BBox) | Phụ thuộc NMS | *Công bố*: KITTI Car `MAE = 1.38 m` | Thiếu phát hiện làn; rủi ro báo động giả FCW cao trên đường cong và làn bên. |
| **FA26AI50 Master `v6.0` (Đề xuất)** | **2026** | **Cộng hưởng Tách rời (`YOLOv10s + ByteTrack + DA-V2 + UFLDv2 + Clothoid v5.1`)** | **Lane + Det + MOT + Độ sâu mét dày đặc + Clothoid + FCW/LDW** | **Có (`0.5–80 m`)** | **Không NMS (`Det P95 = 3.75 ms`)** | ***Thực đo (T4, 21 chuỗi / 8,008f)*: `25.98 ms` (`38.50 FPS`), `P95 = 29.52 ms`, `1.70 GB VRAM`** | Cần biên dịch `.engine` một lần cho từng GPU & hiệu chuẩn ngoại camera (giảm nhẹ nhờ Auto-FOE). |

![So sánh SOTA cấp hệ thống giữa các kiến trúc ADAS](./media/fig_sota_01_system_comparison.png)

*Hình 3.1: So sánh SOTA cấp hệ thống giữa các kiến trúc ADAS thị giác tích hợp.*

**Bảng 3.2**: Tóm tắt đối sánh và lựa chọn mô hình lõi theo từng phân hệ.

| Phân hệ | Các ứng viên đã đánh giá | Mô hình lõi được chọn | Luận chứng định lượng chính |
| :--- | :--- | :--- | :--- |
| **1. Phát hiện & MOT** | YOLOv10n, YOLOv8s, YOLO11s, YOLOv10s; ByteTrack vs. BoT-SORT | **YOLOv10s + StandaloneByteTracker (`low_thresh=0.30`)** | Ngang bằng YOLO11s (`mAP50-95 = 30.22%`) với ít hơn `35.7%` tham số so với YOLOv8s (`7.2M` vs `11.2M`), không NMS (`8.82 ms` PyTorch / `3.46 ms` TRT), dẫn đầu MOTA 3 hạt giống (`55.09 ± 0.87%`) & đạt `58.57%` Car MOTA trên 21 chuỗi KITTI. |
| **2. Làn đường & LDW** | Canny+Hough, SCNN, RESA, LaneATT, CLRNet, UFLDv2 | **UFLDv2 ResNet-18** | `76.2%` F1 CULane (`[Ref]` full-test) / `71.5%` kiểm chứng tương đương FP16 315 mẫu trên T4 ở độ trễ GPU thuần `4.70 ms` (`212.8 FPS`; `8.86 ms` tích hợp). |
| **3. Độ sâu & TTC** | StereoSGBM, Dist-YOLO, UniDepth, Metric3D v2, DA-V2 ViT-S | **Depth Anything V2 Metric ViT-S + 1D Adaptive Kalman** | `86.9 MB` VRAM tensor mô hình (nhẹ hơn `32x` so với UniDepth), `6.90 ms` trên ONNX-CUDA, `MAE_Z = 0.671 m` (`518 px`) & `1.44 m` vùng gần OOD không rò rỉ (`154 x 518`). |

## 6. Khoảng trống nghiên cứu và công nghệ

Tổng hợp Bảng 3.1 và Bảng 3.2 chỉ ra bốn khoảng trống cụ thể trong các hệ thống ADAS mã nguồn mở hiện hành:
1. **Chưa có pipeline mã nguồn mở thời gian thực kết hợp đồng thời Làn đường + Phát hiện vật thể + Độ sâu mét dày đặc**: Các mô hình đa nhiệm thiếu độ sâu mét; các mô hình khoảng cách đơn mục thiếu hình học làn/hành lang.
2. **Bỏ qua tính ổn định động học liên khung**: Các bộ chuẩn thường chỉ báo cáo chỉ số tĩnh từng khung (`mAP`, `F1`, `AbsRel`), bỏ sót hiện tượng vẫy đuôi hành lang, trôi khi dừng xe, vẽ đè lên VRU và trễ trả lái khi thoát cua — những lỗi ảnh hưởng trực tiếp đến an toàn lái xe.
3. **Thiếu kiểm chứng tương đương số học lúc biên dịch suy luận**: Chuyển đổi mô hình PyTorch sang FP16 TensorRT/ONNX mà không có Cổng Parity và Cổng Tốc độ dễ dẫn đến suy giảm độ chính xác âm thầm (ví dụ `NaN` ở `RefineNet` của `UFLDv2` hoặc trượt tỷ lệ độ sâu).
4. **Khoảng cách từ nghiên cứu đến triển khai thực tế**: Phần lớn kho mã học thuật dừng lại ở notebook chưa tối ưu, thiếu luồng camera không trễ, hiệu chuẩn YAML trực tiếp, kỷ luật cooldown âm thanh ISO hay đóng gói đa nền tảng tái lập cho Windows và NVIDIA Jetson.

## 7. Lý do lựa chọn và tính cấp thiết của đề tài

**Kiến trúc Mô-đun Cộng hưởng Tách rời (`1 -> 3 -> 2 -> 4`)** của nhóm giải quyết trực diện cả bốn khoảng trống trên:
- **Triệt tiêu xung đột gradient**: Mỗi mạng nhận thức tối ưu hàm mất mát chuyên biệt trên bộ dữ liệu chuẩn tối ưu nhất của mình (`BDD100K`, `CULane`, `VKITTI/KITTI`).
- **Cộng hưởng liên phân hệ**: Mặt nạ phát hiện vật thể ngăn phương tiện chuyển động làm nhiễu đo hành trình thị giác KLT và khớp mặt phẳng đường 3D; độ sâu dày đặc đã hiệu chuẩn vừa cấp TTC chính xác cho vật cản, vừa tổng hợp ranh giới lề phải 3D (`VL2`) khi vạch kẻ phải biến mất; động học Clothoid ổn định hành lang xe qua các đoạn chuyển tiếp cua phục vụ lọc FCW trong làn chính xác.
- **Khả năng triển khai thời gian thực đã xác thực**: Kết hợp tăng tốc TensorRT/ONNX-CUDA, luồng không trễ hàng đợi và kiểm toán tĩnh tự động đưa kết quả nghiên cứu thành ứng dụng thực tế `adas_app v1.0.0`.

<!-- pagebreak -->

# IV. Phương pháp luận

## 1. Câu hỏi nghiên cứu và mục tiêu

Nghiên cứu được định hướng xoay quanh bốn câu hỏi nghiên cứu trọng tâm (RQ) chi phối trực tiếp thiết kế thực nghiệm và kiến trúc hệ thống:

- **RQ1 (Cộng hưởng tách rời vs. Ngân sách thời gian thực)**: Ba mô hình nhận thức chuyên biệt (`YOLOv10s`, `UFLDv2-R18`, `Depth Anything V2 Metric ViT-S`) cùng lõi hợp nhất Clothoid 3D có thể chạy đồng thời trong ngân sách thời gian thực ô tô ($\le 35.0\text{ ms}$, $\ge 30\text{ FPS}$) và dưới `2.0 GB` VRAM trên một GPU duy nhất hay không?
- **RQ2 (Hiệu chuẩn tỷ lệ đơn mục & Độ chính xác TTC)**: Mô hình nền tảng độ sâu đơn mục (`DA-V2 ViT-S`) khôi phục khoảng cách mét tới phương tiện và Thời gian tới va chạm chính xác đến mức nào khi được hiệu chuẩn theo LiDAR 64 tia bằng Bình phương tối thiểu thường (OLS) và lọc qua bộ ước lượng `1D Adaptive Kalman` + `Optical Looming`?
- **RQ3 (Tính ổn định động học liên khung)**: Đo hành trình thị giác đơn mục, tham số hóa đường cong Clothoid và bộ làm mượt nhận thức pha lái giải quyết ra sao các hiện tượng trôi tĩnh, vẫy đuôi khi vào cua, trễ trả lái khi thoát cua và báo động giả FCW ngoài làn mà không cần cảm biến CAN-bus?
- **RQ4 (Tương đương triển khai đa nền tảng)**: Các mô hình ONNX Mixed-FP16 khả chuyển có thể biên dịch và định tuyến trên `TensorRT`, `ONNX-CUDA`, `DirectML` và `Jetson Orin Nano` mà không gây trượt sai số (`Depth MAE <= 0.04 m`, `0 NaN`) hay phá vỡ tính tương đương toán học trên 834 khung hình hay không?

## 2. Thu thập và tiền xử lý dữ liệu

Để tránh quá khớp vào một bộ dữ liệu duy nhất và bảo đảm kiểm định độc lập từng phân hệ trước khi hợp nhất toàn tuyến, nhóm sử dụng bốn bộ dữ liệu ô tô công khai chuẩn mực mà không cắt xén heuristic trong pha đánh giá.

**Bảng 4.1**: Các bộ dữ liệu chuẩn sử dụng cho huấn luyện, hiệu chuẩn và đánh giá toàn tuyến.

| Bộ dữ liệu | Vai trò trong Pipeline | Độ phân giải / Phương thức | Phạm vi & Tập sử dụng |
| :--- | :--- | :--- | :--- |
| **BDD100K** [21] | Phân hệ 1 (huấn luyện `YOLOv10s` & so sánh đa thế hệ) | `1280 x 720` RGB (`-> 640 x 640` letterbox) | 10 lớp giao thông (`pedestrian`, `rider`, `car`, `truck`, `bus`, `train`, `motorcycle`, `bicycle`, `traffic light`, `traffic sign`); huấn luyện `100` epochs & toàn bộ tập kiểm định. |
| **CULane** [4] | Phân hệ 2 (đánh giá làn đường `UFLDv2-R18`) | `1640 x 590` RGB (`-> 320 x 1600` cắt/đổi cỡ) | 9 kịch bản lái xe (`Normal`, `Crowded`, `Dazzle`, `Shadow`, `No line`, `Arrow`, `Curve`, `Cross`, `Night`). |
| **KITTI Depth / Velodyne 64 tia** [22] | Phân hệ 3 (hiệu chuẩn & kiểm định độ sâu `DA-V2 ViT-S`) | `1242 x 375` RGB + nhãn chuẩn LiDAR 64 tia | Tập kiểm định độc lập `1,000` ảnh độ sâu + nhãn LiDAR đa chuỗi để khớp tuyến tính OLS ($\alpha, \beta$). |
| **KITTI Tracking + OXTS** [22] | Tích hợp Master toàn tuyến, VO, 3D FCW & Replay đối chứng vi sai | `1242 x 375` RGB + 3D GT + GPS/IMU @ `10.0 Hz` (`dt = 0.10 s`) | **100% toàn bộ 21 chuỗi (`8,008` khung hình liên tiếp: 5 VKITTI-Overlap + 16 Strict-OOD)** cho độ trễ E2E, OXTS VO, MOT, độ sâu & 3D FCW; kèm 3 chuỗi kinh điển `0000`, `0001`, `0002` (`834` khung) cho ablation 9 biến thể & 11 cổng vi sai. |

### Quy trình tiền xử lý
1. **Phát hiện vật cản (`YOLOv10s`)**: Đổi kích thước letterbox giữ nguyên tỷ lệ về `640 x 640` với viền xám `(114, 114, 114)`, chuẩn hóa RGB về `[0, 1]`, và khôi phục tọa độ ngược letterbox chính xác kèm loại bỏ dải đệm.
2. **Độ sâu (`Depth Anything V2 ViT-S`) & Dải vùng lái chủ động (Active Driving ROI Band)**: Trên KITTI (`1242 x 375`, tỷ lệ `3.31:1`), ảnh đổi cỡ tự nhiên về `[1, 3, 154, 518]` (`max_edge = 518`, chia hết cho kích thước patch ViT `14`). Trên camera hành trình `16:9` (`1920 x 1080`), **Dải vùng lái chủ động** `[depth_top_crop_y_px : hood_cutoff_y_px]` (ví dụ `[260:880]` cho cấu hình `usb_dashcam_1080p_sedan.yaml`) loại bỏ vùng bầu trời và nắp capo tĩnh trước khi suy luận `154 x 518`, rồi ánh xạ ngược độ sâu về hình học khung hình gốc mà không cần xuất lại trọng số ONNX.
3. **Làn đường (`UFLDv2-R18`)**: Cắt phần mặt đường phía dưới (`crop_ratio = 0.6`), đổi cỡ về `320 x 1600`, chuẩn hóa theo trung bình/độ lệch chuẩn ImageNet và giải mã neo từ chân trời xuống capo trả về từ điển thống nhất `{0, 1, 2, 3}` (làn ngoài trái, làn trái xe `Lane 1`, làn phải xe `Lane 2`, làn ngoài phải).

## 3. Lựa chọn và kỹ thuật đặc trưng

Thay vì ghép nối thụ động đầu ra thô của các mạng nơ-ron, Master Pipeline áp dụng kỹ thuật đặc trưng 3D gắn vật lý theo **Luồng Cộng hưởng 4 công đoạn nghiêm ngặt (`1 -> 3 -> 2 -> 4`, `synergistic_v3`)**, minh họa tại Hình 4.1:

![Kiến trúc Master Pipeline Cộng hưởng Tách rời](./media/fig_arch_01_master_pipeline.png)

*Hình 4.1: Kiến trúc Master Pipeline Cộng hưởng Tách rời (`1 -> 3 -> 2 -> 4`, `v6.0`).*

### 3.1 Các công thức toán học cốt lõi

1. **Trích xuất độ sâu ROI 20% & Hiệu chuẩn Tuyến tính theo Độ phân giải**:
   Với mỗi hộp giới hạn đối tượng $[x_1, y_1, x_2, y_2]$, các pixel viền ngoài (nền trời/mặt đường) được cắt gọt theo `inset_x = 0.20`, `inset_top = 0.10` và `inset_bottom = 0.25`. Khoảng cách vật lý đã hiệu chuẩn được tính từ trung vị độ sâu kết hợp hệ số tuyến tính LiDAR và tỷ lệ tiêu cự $s_f = f_u / f_{\text{ref}}$:
   $$Z_{\text{calib}} = s_f \cdot \left(\alpha \cdot \operatorname{median}\!\left(Z_{\text{pred}}(\mathcal{R}_{\text{ROI}})\right) + \beta\right)$$
   trong đó $(\alpha, \beta)$ được khớp theo nhãn chuẩn LiDAR Velodyne 64 tia tương ứng hai chế độ độ phân giải: $\alpha = 0.997823, \beta = 0.059170$ cho chế độ độc lập độ phân giải đầy đủ `518 px` cạnh ngắn (`4,294` cặp OLS), và $\alpha = 0.6434, \beta = -0.0897$ cho chế độ nén thời gian thực `154 x 518` khớp nghiêm ngặt trên 5 chuỗi trùng VKITTI không rò rỉ dữ liệu kiểm thử (kiểm chứng chéo 5-fold tách chuỗi cho $\alpha \in [0.648, 0.665]$).

2. **Bộ lọc 1D Adaptive Kalman & Dự phòng Optical Looming cho TTC**:
   Mỗi `track_id` duy trì vector trạng thái vận tốc không đổi $\mathbf{x}_k = [Z_k,\; v_{z,k}]^T$ cập nhật theo $\Delta t$ với giới hạn gia tốc vật lý ($|v_{z,k} - v_{z,k-1}| \le a_{\max}\Delta t$, $a_{\max} = 6.0\text{ m/s}^2$). Khi đối tượng tiến lại gần ($v_{\text{closing}} = -v_z > 0.30\text{ m/s}$):
   $$\text{TTC}_{\text{kalman}} = \max\!\left(0.1,\; \frac{Z_k}{v_{\text{closing}}}\right)$$
   Nếu độ sâu dao động thoáng qua, bộ ước lượng phụ trợ **Optical Looming** tính $\text{TTC}_{\text{loom}} = 2 A_k / (\Delta A / \Delta t)$ (do diện tích tỷ lệ nghịch bình phương khoảng cách $A \propto 1/Z^2 \Rightarrow dA/dt = -(2A/Z)(dZ/dt)$) từ trung bình trượt hàm mũ của diện tích hộp giới hạn $A_k$. Các trạng thái track cũ quá `TTL = 3.0 s` được giải phóng tự động nhằm đảm bảo bộ nhớ phẳng trong các hành trình dài.

3. **Đo hành trình thị giác KLT có mặt nạ vật thể & Quỹ đạo Clothoid (`ClothoidDepthVOEngine v5.1`)**:
   Các điểm đặc trưng nền KLT chỉ được bám vết nghiêm ngặt bên ngoài toàn bộ hộp phương tiện/VRU động và phía trên `hood_cutoff_y_px`. Kết hợp luồng quang học 2D với độ sâu đã hiệu chuẩn cho phép khôi phục vận tốc tiến $v_{\text{ego}}$ và tốc độ xoay góc $\omega$. Tâm hành lang xe trên mặt phẳng BEV được tham số hóa theo đường cong Clothoid bậc ba dọc theo chiều dài cung $s$:
   $$x(s) = \frac{1}{2} k_0 s^2 + \frac{1}{6} \gamma s^3, \qquad k_0 = \frac{\omega}{\max(v_{\text{ego}}, v_{\min})}$$
   Máy trạng thái 4 pha lái (`STRAIGHT -> ENTERING -> APEX -> EXITING`) kết hợp bộ làm mượt theo pha giúp triệt tiêu hiện tượng uốn cong giả trên đường thẳng (`G3`), loại bỏ độ trễ trả lái khi thoát cua (`G4 = 0`) và khóa chặt độ trôi hành lang ở mức `0.000 px` khi `is_ego_stationary == True`.

4. **Hình học mặt đường 3D có mặt nạ vật thể & Làn ảo lề phải (`VL2`)**:
   Chiếu ngược các pixel mặt đường không thuộc vật thể qua tham số nội $(f_u, f_v, c_u, c_v)$ và chiều cao gắn camera $h_{\text{cam}}$ giúp nhận diện gờ vỉa hè (`curb_elevation_thresh_m = 0.14 m`) và giao lộ mở rộng (`free_space_width >= 12.0 m`). Khi vạch kẻ làn phải vật lý (`Lane 2`) biến mất, ranh giới lề phải ảo (`VL2`) suy diễn từ độ sâu 3D sẽ giữ vững hành lang xe.

5. **Tự động hiệu chuẩn đường chân trời trực tuyến (`Auto-FOE`)**:
   Khi xe chạy thẳng ổn định ($v_{\text{ego}} \ge 3.5\text{ m/s}$, $|\omega| \le 0.025\text{ rad/s}$), các tia luồng quang học tĩnh $(u_m, v_m, \Delta u, \Delta v)$ giải hệ phương trình giãn nở xuyên tâm có trọng số Huber $\Delta v_i u_0 - \Delta u_i v_0 = \Delta v_i u_{m,i} - \Delta u_i v_{m,i}$ trong $< 0.02\text{ ms/khung}$, hội tụ tới độ tin cậy `100%` và lưu `(calibrated_foe_x_px, horizon_y_px)` vào YAML.

## 4. Huấn luyện và kiểm định mô hình

- **Phân hệ 1 (Huấn luyện đa thế hệ & đa hạt giống `YOLOv10s`)**: Huấn luyện `YOLOv10n`, `YOLOv8s`, `YOLO11s` và `YOLOv10s` với cùng bộ siêu tham số trên BDD100K 10 lớp (`100` epochs, `imgsz = 640`, `seed = 17`), xác thực đối chứng `YOLOv8s` vs. `YOLOv10s` qua 3 hạt giống độc lập (`17, 29, 43`), và đánh giá bám vết lọc 2 lớp chuẩn KITTI TrackEval (`Car+Van -> Car`, `Pedestrian`, bỏ qua `DontCare`) trên cả ablation `track_low_thresh` (`834f`) lẫn toàn bộ 21 chuỗi KITTI (`8,008f`).
- **Phân hệ 2 (`UFLDv2-R18`)**: Kiểm chứng tương đương số học FP16 và tốc độ cùng phần cứng của trọng số chuẩn CULane ResNet-18 (`culane_res18.pth`) trên tập con phân tầng 315 mẫu phủ 9 kịch bản CULane và 834 khung hình KITTI kèm làm mượt thời gian B-Spline + EMA.
- **Phân hệ 3 (`Depth Anything V2 Metric ViT-S`)**: Đánh giá `depth_anything_v2_metric_vkitti_vits.pth` trên 1,000 ảnh KITTI Depth (`518 px` cạnh ngắn), 4,294 cặp LiDAR độ phân giải đầy đủ, kiểm chứng chéo 5-fold tách chuỗi Huber CV + kiểm thử không rò rỉ `5 VKITTI -> 16 Strict-OOD` trên ảnh nén `154 x 518` toàn bộ 21 chuỗi, cùng ma trận 12 tổ hợp Độ sâu × TTC (`3` cấu hình độ sâu × `4` bộ ước lượng TTC).
- **Kiểm định tối ưu & toàn tập Master Pipeline `v6.0`**: Xuất cả ba mô hình sang ONNX Mixed-FP16 khả chuyển (`Opset 17`), kiểm chứng từng backend tăng tốc qua **Cổng Tương đương Số học** (`Det Recall@IoU50 >= 90%`, `Depth MAE <= 0.04 m`, `P99 <= 0.15 m`, `0 NaN`) và **Cổng Tốc độ**, sau đó thực thi đồng thời bộ kiểm định 21 chuỗi (`8,008` khung: OXTS VO + 3D GT FCW) và bộ ablation 9 biến thể cùng phiên GPU + kiểm chuẩn 11 cổng vi sai (`834` khung).

## 5. Chỉ số đánh giá

- **Phát hiện & Bám vết**: $mAP_{50}$, $mAP_{50-95}$, Precision, Recall, `MOTA`, `IDF1`, `HOTA` và `ID Switches`.
- **Phát hiện làn đường**: `F1-measure` trên từng kịch bản và tổng thể CULane, độ lệch ngang tuyệt đối trung bình $\overline{|d_{\text{offset}}|}$, và tỷ lệ giảm độ giật liên khung (`%`).
- **Độ sâu mét & TTC**: $AbsRel$, $RMSE_Z$, $MAE_Z$, độ chính xác theo ngưỡng ($\delta_1 < 1.25$, $\delta_2 < 1.25^2$, $\delta_3 < 1.25^3$), sai số vận tốc tiếp cận $MAE_{v_z}$ và $MAE_{TTC}$.
- **Các cổng kiểm chứng động học & an toàn liên khung (`offline_replay_benchmark.py`)**: 11 cổng định lượng (`H1–H5`, `G1–G6`, `SAFETY`) đo độ trôi mũi xe (`px`), bước nhảy liên khung (`|ΔX|`), xuyên thấu hộp/vạch làn, vẽ đè VRU, trôi khi dừng xe (`px`), BEV ADE (`m`), số lần đảo dấu (`G1`), uốn cong giả đường thẳng (`G3`), trễ thoát cua (`G4`) và độ phủ không gian trống (`G5`).
- **Hiệu năng thời gian thực & tài nguyên**: Độ trễ trung bình và `P95` từng công đoạn (`ms`), `FPS` toàn tuyến và `Peak VRAM (MB)`.

## 6. Kế hoạch triển khai kỹ thuật

Quá trình hiện thực hóa phần mềm diễn ra tuần tự qua 6 cột mốc đã được nghiệm thu (`M1` đến `M6`) trong gói độc lập `/KLTN-ADAS/adas_app/`:
1. **M1 (`adas_app/core/`)**: Hợp đồng dữ liệu bất biến (`FrameRecord v1.0.0`), khe khung hình không khóa `LatestFrameSlot` và trình quản lý cấu hình YAML 6 khối `ADASConfigManager` với cơ chế lưu nguyên tử trễ `300 ms`.
2. **M2 (`adas_app/inference/`)**: Bộ bám vết thuần NumPy `StandaloneByteTracker` (giải thuật Kuhn–Munkres $O(N^2 M)$ chính xác, loại bỏ hoàn toàn `scipy`), bộ kiểm tra ONNX `mmap` zero-copy, `TensorRTNativeRunner` và `UnifiedInferenceBackend`.
3. **M3 (`adas_app/core/perception_pipeline.py`)**: Tích hợp toàn tuyến suy luận AI với `ClothoidDepthVOEngine v5.1`, `Active Driving ROI Band` và kiểm chứng khớp bit-exact trên 834 khung hình KITTI.
4. **M4 (`adas_app/io/`)**: Luồng thu nhận đa nguồn `CameraGrabberThread` (USB/CSI/Video/Thư mục + tự kết nối lại), `AudioAlertWorker` (âm thanh WAV ISO tổng hợp + cooldown + khóa im lặng khi dừng xe), `SessionRecorderWorker` (hộp đen 5 tệp + `SHA256SUMS.txt`) và `HardwareMonitor` (NVML + sysfs nhiệt độ Jetson).
5. **M5 (`adas_app/ui/` & `web_headless/`)**: Giao diện PySide6 Dark Automotive (Desktop Split-View, Buồng lái toàn màn hình, kéo đường chân trời/capo trực tiếp, bảng xếp hàng ISO 8 dòng, song ngữ EN/VI) và máy chủ không màn hình `MJPEGStreamServer`.
6. **M6 (`adas_app/deploy/` & Nghiệm thu)**: Bộ cài thông minh Windows/Jetson, trình đóng gói 3 mục tiêu `package_release.py`, Hướng dẫn sử dụng song ngữ, quy trình CI (`.github/workflows/ci.yml`) và bộ kiểm thử `pytest`.

## 7. Các khía cạnh đạo đức và an toàn

**Bảng 4.2**: Tham số quyết định an toàn theo chuẩn ISO 15623 (FCW) và ISO 17361 (LDW).

| Tiêu chuẩn | Tham số | Giá trị mặc định | Dải khóa biên an toàn | Mục đích |
| :--- | :--- | :---: | :---: | :--- |
| **ISO 15623 (FCW)** | `fcw_ttc_critical_s` | `1.60 s` | `[0.80, 2.20] s` | Cảnh báo Khẩn cấp Mức 2 (hình ảnh đỏ & 3 tiếng bíp liên hồi) |
| **ISO 15623 (FCW)** | `fcw_ttc_caution_s` | `2.70 s` | `[1.80, 4.00] s` | Cảnh báo Sớm Mức 1 (ép ràng buộc `critical <= caution - 0.20 s`) |
| **ISO 17361 (LDW)** | `ldw_offset_thresh_m` | `0.70 m` | `[0.35, 1.20] m` | Ngưỡng lệch ngang kích hoạt cảnh báo chệch làn |
| **ISO 17361 (LDW)** | `ldw_persist_time_s` | `0.40 s` | `[0.10, 1.50] s` | Thời gian duy trì tối thiểu nhằm lọc nhiễu thoáng qua |

- **Tuyên bố trách nhiệm con người trong vòng điều khiển (Human-in-the-Loop)**: Hệ thống chỉ đóng vai trò trợ lý cảnh báo Cấp độ 0; người lái giữ toàn bộ trách nhiệm pháp lý và vận hành phương tiện. Dải khóa biên cấu hình ngăn người dùng vô tình đặt ngưỡng mất an toàn (ví dụ `critical_ttc > caution_ttc`).
- **Ưu tiên bảo vệ Người tham gia giao thông dễ tổn thương (VRU)**: Người đi bộ và người đi xe đạp được bảo vệ tường minh bởi bất biến `vru_draw_over == 0` và luôn nằm trong tập mục tiêu đánh giá FCW (`is_collision_target`).
- **Quyền riêng tư & Quản trị dữ liệu**: Toàn bộ quá trình huấn luyện và đánh giá chỉ sử dụng bộ dữ liệu nghiên cứu công khai đã ẩn danh (`BDD100K`, `CULane`, `KITTI`); dữ liệu hộp đen (`REC`) lưu hoàn toàn cục bộ trên máy người dùng và không tải bất kỳ dữ liệu nào lên đám mây.

<!-- pagebreak -->

# V. Thiết kế và Triển khai Hệ thống

Chương này trình bày chi tiết kiến trúc phần mềm hoàn chỉnh của ứng dụng **Only-Vision Real-Time ADAS** (`adas_app v1.0.0`), cầu nối đưa các mô hình nghiên cứu ở Chương IV thành hệ thống desktop và thiết bị biên tất định, đa nền tảng.

## 1. Tích hợp mô hình AI

Việc tích hợp ba mạng nơ-ron độc lập (`YOLOv10s`, `UFLDv2-R18` và `Depth Anything V2 Metric ViT-S`) vào một ứng dụng thời gian thực đòi hỏi loại bỏ các thư viện nặng nề (`PyTorch` trên máy Windows người dùng cuối, phụ thuộc `scipy`) trong khi bảo đảm tương đương số học chặt chẽ trên nhiều dòng GPU khác nhau.

### 1.1 Xuất ONNX Mixed-FP16 và Kiểm tra `mmap` Zero-Copy

Cả ba khung xương nhận thức đều được xuất sang đồ thị **ONNX Opset 17** khả chuyển. Do việc ép kiểu FP16 thuần túy dễ gây tràn số (`NaN` / `Inf`) tại các lớp `LayerNorm` và phép rút gọn trong Vision Transformer của `Depth Anything V2`, quy trình xuất áp dụng **Độ chính xác hỗn hợp (Mixed-FP16)**: các nhân tích chập và nhân ma trận chạy ở `FP16`, trong khi chuẩn hóa, softmax và lớp xuất độ sâu mét giữ ở `FP32`.

Trước khi nạp bất kỳ tệp `.onnx` nào, `adas_app/inference/onnx_inspector.py` kiểm tra tệp nhị phân bằng kỹ thuật ánh xạ bộ nhớ zero-copy `mmap` để xác thực tính toàn vẹn, chữ ký tensor vào/ra và kích thước mà không cấp phát vùng đệm RAM dư thừa—yếu tố sống còn trên bo mạch nhúng bộ nhớ dùng chung 8 GB.

### 1.2 `UnifiedInferenceBackend` và Cổng Parity / Speed Tự động

Lớp trừu tượng hóa phần cứng tập trung tại `adas_app/inference/unified_backend.py`, tự động dò tìm và gắn bộ thực thi nhanh nhất khi khởi động theo thứ tự ưu tiên nghiêm ngặt:

1. **`TensorRTNativeRunner` (`tensorrt_fp16_mixed`)**: Biên dịch và lưu đệm kế hoạch `.engine` tối ưu theo kiến trúc GPU (`CUDA` + `TensorRT FP16`) trên NVIDIA RTX và Jetson Orin, triệt tiêu thời gian biên dịch lại ở các lần khởi chạy sau.
2. **`ORT-CUDA` (`CUDAExecutionProvider`)**: Phương án dự phòng thông lượng cao cho GPU NVIDIA khi TensorRT không khả dụng hoặc khi một cấu trúc mạng (như khối chú ý ViT của `Depth Anything V2`) có lịch trình toán tử tốt hơn trên ONNX Runtime.
3. **`ORT-DirectML` (`DmlExecutionProvider`)**: Kích hoạt tăng tốc GPU không cần CUDA trên laptop Windows phổ thông dùng đồ họa tích hợp Intel Iris Xe / Arc hoặc AMD Radeon.
4. **`ORT-CPU` (`CPUExecutionProvider`)**: Phương án chẩn đoán tất định cho môi trường CI và kiểm thử không GPU.

Trong pha thẩm định triển khai, mỗi backend tăng tốc bắt buộc vượt qua hai cổng tự động trước khi được kích hoạt:
- **Cổng Tương đương Số học (Numerical Parity Gate)**: `Det Recall@IoU50 >= 90%`, `Depth MAE <= 0.04 m`, `Depth P99 <= 0.15 m`, `0 NaN`, và `Lane mean_dx <= 1.5 px` so với chuẩn tham chiếu PyTorch FP32/FP16.
- **Cổng Tốc độ (Speed Gate)**: Backend tăng tốc chỉ được chọn nếu trung vị độ trễ thực đo nhanh hơn rõ rệt bản gốc. Đáng chú ý, trên NVIDIA Tesla T4 (`Master Pipeline v6.0`), Cổng Tốc độ đã tự động giữ lại `pytorch_fp16` (`7.257 ms`) cho `UFLDv2-R18` thay vì `onnx_cuda` (`10.377 ms`, tiết kiệm `3.12 ms/khung`), đồng thời kích hoạt `tensorrt_fp16_mixed` cho `YOLOv10s` (`8.842 -> 4.805 ms`, nhanh hơn `1.84x`) và `onnx_cuda` cho `Depth Anything V2` (`23.609 -> 7.310 ms`, nhanh hơn `3.23x`).

### 1.3 Bộ bám vết thuần NumPy `StandaloneByteTracker`

Nhằm giảm kích thước gói đóng gói và tránh xung đột phần mở rộng C của `scipy`/`lap` giữa Windows và Linux `aarch64`, ByteTrack được hiện thực lại tại `adas_app/inference/standalone_bytetrack.py` bằng giải thuật gán tuyến tính **Kuhn–Munkres (Hungarian)** chính xác $O(N^2 M)$ thuần NumPy. Mô-đun bảo toàn nguyên vẹn ngữ nghĩa khớp hai tầng (`track_high_thresh = 0.50`, `track_low_thresh = 0.30`, `track_buffer = 30`) và vượt qua các bài kiểm thử liên tục track chính xác tuyệt đối.

## 2. Luồng dữ liệu và xử lý

### 2.1 Kiến trúc 5 luồng Không trễ hàng đợi (Zero-Queue-Lag)

Một lỗi phổ biến ở các nguyên mẫu ADAS đơn giản là hàng đợi FIFO: khi tốc độ thu camera nhỉnh hơn tốc độ suy luận, các khung hình cũ tích tụ trong hàng đợi khiến cảnh báo va chạm phát chậm vài giây. `adas_app v1.0.0` triệt tiêu hoàn toàn độ trễ hàng đợi bằng **kiến trúc tách rời 5 luồng** xoay quanh khe khung hình không khóa `LatestFrameSlot` (`maxsize = 1`, chính sách khung mới nhất ghi đè khung cũ).

**Bảng 5.1**: Kiến trúc đa luồng 5-Thread Không trễ hàng đợi của `adas_app v1.0.0`.

| Luồng / Worker | Đường dẫn Mô-đun | Tần số thực thi | Trách nhiệm chính & Hợp đồng cô lập |
| :--- | :--- | :---: | :--- |
| **1. `CameraGrabberThread`** | `adas_app/io/camera_grabber.py` | Theo nguồn (`30–60 Hz`) | Thu khung hình từ USB UVC (`DirectShow`/`V4L2`), Jetson MIPI CSI-2 (`nvarguscamerasrc` GStreamer), video MP4/AVI hoặc thư mục ảnh KITTI; ghi trực tiếp vào `LatestFrameSlot` có tự kết nối lại và xử lý kết thúc tệp an toàn. |
| **2. `PerceptionWorkerThread`** | `adas_app/core/perception_pipeline.py` | Thời gian thực (`~38.5 Hz` trên T4) | Lấy khung hình mới nhất, chạy nhận thức `1 -> 3 -> 2 -> 4` + `ClothoidDepthVOEngine v5.1`, và phát bản ghi bất biến `FrameRecord v1.0.0` cho UI và bộ ghi. |
| **3. `MainWindow` (Qt GUI)** | `adas_app/ui/main_window.py` | Vòng sự kiện `60 Hz` | Kết xuất lớp HUD (`OpenCV` + `Qt QPainter`), cập nhật đồng hồ đo và bảng xếp hàng mục tiêu ISO 8 dòng, xử lý tương tác người dùng mà không bao giờ bị chặn bởi suy luận AI. |
| **4. `AudioAlertWorker`** | `adas_app/io/audio_worker.py` | Theo sự kiện | Phát âm thanh WAV chuẩn ISO 15623 / 17361 tổng hợp (3 tiếng bíp Khẩn cấp, 2 tiếng bíp Cảnh báo sớm, âm rung LDW) có bộ đếm cooldown từng mức và khóa tắt tiếng khi xe dừng. |
| **5. `SessionRecorderWorker`** | `adas_app/io/session_recorder.py` | I/O bất đồng bộ | Ghi bộ hộp đen 5 tệp (`video.mp4`, `frames.jsonl`, `events.jsonl`, `session_meta.json`, `SHA256SUMS.txt`) trên luồng đĩa nền. |

### 2.2 Cấu hình không khóa, Vùng lái chủ động và Truyền phát MJPEG không màn hình

- **Cấu hình nguyên tử (`ADASConfigManager`)**: Toàn bộ tham số vận hành (ngoại camera, công tắc HUD, ngưỡng ISO) được tổ chức trong lược đồ YAML 6 khối (`adas_config.yaml`). Thao tác chỉnh trên UI hoán đổi nguyên tử con trỏ `ConfigSnapshot` bất biến cho `PerceptionWorkerThread` đọc không khóa, trong khi thao tác ghi đĩa được trì hoãn gom nhóm (`300 ms`) theo cơ chế ghi-tạm-rồi-đổi-tên nhằm chống hỏng tệp khi mất điện đột ngột.
- **Dải vùng lái chủ động (Active Driving ROI Band)**: Người dùng có thể kéo trực tiếp đường Chân trời (`horizon_y`) và Nắp capo (`hood_y`) ngay trên khung hình video để loại bỏ nền trời tĩnh và phản chiếu táp-lô trước khi nhận thức, giúp ổn định cả neo `UFLDv2` lẫn khớp mặt đường của `ClothoidDepthVOEngine`.
- **Truyền phát MJPEG không màn hình (`MJPEGStreamServer`)**: Khi triển khai trên NVIDIA Jetson Orin Nano không gắn màn hình HDMI, `adas_app/web_headless/mjpeg_server.py` truyền phát trực tiếp luồng HUD tại `http://0.0.0.0:8080` qua mạng Wi-Fi/Ethernet nội bộ để giám sát từ bất kỳ trình duyệt hay điện thoại nào.

## 3. Chiến lược triển khai

### 3.1 Đóng gói Edge Native đa nền tảng (Luận giải so với Đám mây Container)

Khác với các ứng dụng AI web/SaaS mở rộng ngang sau bộ cân bằng tải Docker/Kubernetes và đo bằng lượng truy vấn HTTP mỗi giây (Locust RPS), một hệ thống ADAS trên xe là **hệ thống an toàn biên thời gian thực cứng** chịu ràng buộc vật lý nghiêm ngặt:
1. **Truy cập phần cứng Zero-Copy**: Trên NVIDIA Jetson Orin Nano (`8 GB` LPDDR5 dùng chung), truy cập trực tiếp camera MIPI CSI-2 (`nvarguscamerasrc` -> bộ đệm DMA `NVMM`) và thư viện TensorRT gốc tránh hoàn toàn chi phí lớp container và sao chép bộ nhớ lặp lại.
2. **Khởi động nguội tất định & Phục hồi nguồn**: Dịch vụ `systemd` gốc (`kltn-adas.service`) kết hợp `jetson_max_perf.sh` (`nvpmodel -m 0` + `jetson_clocks`) khởi chạy thẳng vào nhận thức ngay khi bật khóa điện xe mà không chịu độ trễ khởi động Docker daemon.
3. **Tính khả chuyển trên Windows phổ thông**: Trên laptop Windows 10/11, `PyInstaller --onedir` đóng gói trọn bộ Python, PySide6 và ONNX Runtime thành thư mục tự chứa kèm lối tắt màn hình (`.lnk`), không yêu cầu người dùng cuối cài đặt môi trường lập trình.

**Bảng 5.2**: Ma trận định tuyến phần cứng và đóng gói phát hành đa nền tảng (`adas_app/deploy/`).

| Cấu hình mục tiêu | Nền tảng & Kiến trúc | Backend tăng tốc | Kịch bản cài đặt & Đóng gói | Tích hợp phần cứng |
| :--- | :--- | :--- | :--- | :--- |
| **`win-dml`** | Windows 10/11 `x64` (Intel/AMD iGPU) | `ORT-DirectML` (`FP16/FP32`) | `setup_windows.ps1` + `build_windows_exe.ps1` + `package_release.py --target win-dml` | Webcam USB DirectShow, tự tạo lối tắt `.lnk` trên Desktop |
| **`win-rtx`** | Windows 10/11 `x64` (NVIDIA RTX) | `TensorRT FP16` + `ORT-CUDA` | `requirements_win_nvidia.txt` + `package_release.py --target win-rtx` | Giám sát GPU NVML, bộ đệm `.engine`, lối tắt `.lnk` |
| **`jetson-bundle`** | Jetson Orin Nano (`JetPack 6 aarch64`) | `TensorRT FP16` + `ORT-CUDA` | `setup_jetson.sh` (`venv --system-site-packages`) + `jetson_max_perf.sh` + `kltn-adas.service` | MIPI CSI-2 GStreamer NVMM, sysfs nhiệt độ, lối tắt `.desktop` + `systemd` |

### 3.2 Giao diện người dùng và Trình tự vận hành

Giao diện `adas_app v1.0.0` thiết kế theo bảng màu **Dark Automotive** (nền `#0B0F19`, bảng `#151B2B`, cảnh báo ngữ nghĩa độ tương phản cao) nhằm giảm chói cabin ban đêm, hỗ trợ chuyển đổi song ngữ trực tiếp (`Tiếng Anh` mặc định / `Tiếng Việt`, `adas_app/ui/locales/{en,vi}.json`).

Khi khởi chạy, ứng dụng hiển thị **Hộp thoại khởi tạo động cơ khởi động nguội** không treo giao diện (Hình 5.1) trong lúc nạp/biên dịch ba mô hình AI và chạy `Warmup x10` nhằm loại bỏ độ trễ biên dịch JIT CUDA ở các khung hình đầu tiên.

![Hộp thoại khởi tạo động cơ khởi động nguội](./media/fig_ui_01_engine_init.jpg)

*Hình 5.1: Hộp thoại khởi tạo động cơ khởi động nguội & làm nóng Warmup x10 (`adas_app v1.0.0`).*

Ở chế độ Desktop Split-View tiêu chuẩn, khung nhìn 72% bên trái hiển thị HUD ADAS trực tiếp trong khi bảng điều khiển 28% bên phải chia cấu hình thành 4 thẻ chức năng. Thẻ **`Source`** (Hình 5.2) chọn nguồn camera/video, hiển thị bộ định tuyến GPU đang hoạt động và thanh ngân sách độ trễ 6 công đoạn (`Det`, `ByT`, `Dep`, `TTC`, `Lan`, `Fus`).

![Chế độ Desktop Split-View Thẻ Source](./media/fig_ui_03_source_tab.jpg)

*Hình 5.2: Chế độ Desktop Split-View — Nguồn đầu vào, GPU Backend & Ngân sách độ trễ 6 công đoạn (Tab `Source`).*

Trong quá trình nhận thức trực tiếp (Hình 5.3), HUD hiển thị thảm hành lang xe ngữ nghĩa (`Xanh lá` an toàn, `Vàng hổ phách` cảnh báo sớm, `Đỏ` nguy hiểm), vạch làn (`L1/L2` và `VL2`), huy hiệu trạng thái `FCW | LDW` góc trên trái và **Bảng xếp hàng mục tiêu ISO 8 dòng thống nhất** căn sát lề phải (chiều cao dòng `28 px`, cỡ chữ `0.45`) sắp theo mức độ khẩn cấp, phân tách rõ mục tiêu trong làn `[EGO]` với xe làn bên `[OUT]` (chữ xanh lá sáng `#4ADE80` nổi bật trên thẻ tối mờ không viền).

![HUD nhận thức trực tiếp và bảng mục tiêu 8 dòng](./media/fig_ui_02_running_hud.jpg)

*Hình 5.3: Điều khiển nhận thức trực tiếp & Bảng xếp hàng mục tiêu ISO 8 dòng thống nhất trên HUD.*

Thẻ **`Calib`** (Hình 5.4) cho phép tinh chỉnh tương tác chiều cao camera, góc ngẩng, tiêu cự và ước lượng đường chân trời trực tuyến **Auto-FOE**, giúp thích nghi nhanh với mọi vị trí gắn kính lái mà không cần hiệu chuẩn bàn cờ ngoại tuyến.

![Thẻ hiệu chuẩn ngoại camera và Auto-FOE](./media/fig_ui_04_calib_tab.jpg)

*Hình 5.4: Hiệu chuẩn tham số ngoại camera tương tác & Tự động hiệu chuẩn chân trời Auto-FOE (Tab `Calib`).*

Thẻ **`HUD`** (Hình 5.5) cung cấp các bộ cấu hình hiển thị một chạm (`Minimal`, `Standard`, `Debug`) cùng các công tắc bật/tắt độc lập cho vạch làn, làn ảo phải (`VL2`), nhãn mục tiêu, hộp `[EGO]` và xe làn bên `[OUT]`.

![Thẻ điều khiển HUD và công tắc EGO/OUT](./media/fig_ui_05_hud_tab.jpg)

*Hình 5.5: Điều khiển các chế độ HUD & Công tắc bật/tắt độc lập `[EGO]` / `[OUT]` (Tab `HUD`).*

Thẻ **`Safety`** (Hình 5.6) cho phép tinh chỉnh các ngưỡng FCW (ISO 15623) và LDW (ISO 17361) trong dải khóa biên cứng kèm điều khiển âm lượng cảnh báo, bảo đảm người dùng không thể vô tình vô hiệu hóa biên an toàn cốt lõi.

![Thẻ cấu hình ngưỡng an toàn ISO](./media/fig_ui_06_safety_tab.jpg)

*Hình 5.6: Cấu hình ngưỡng an toàn ISO 15623 / ISO 17361 có khóa biên an toàn (Tab `Safety`).*

Nhấn phím `F11` chuyển mượt sang **Chế độ Buồng lái Toàn màn hình** (Hình 5.7), ẩn các thẻ kỹ thuật để tối đa hóa tầm nhìn mặt đường đồng thời hiển thị thanh điều khiển cảm ứng phía dưới (`REC`, `HUD Preset`, `Mute`, `Exit`).

![Chế độ Buồng lái Toàn màn hình](./media/fig_ui_07_cockpit_mode.jpg)

*Hình 5.7: Chế độ Buồng lái Toàn màn hình (`F11`) kèm thanh điều khiển cảm ứng phía dưới.*

### 3.3 Tích hợp liên tục (CI) và Kiểm toán Liêm chính Khoa học

Để bảo vệ chất lượng mã nguồn và chống hồi quy âm thầm, kho dự án tích hợp quy trình GitHub Actions CI tự động (`.github/workflows/ci.yml`) kích hoạt trên mọi lần đẩy mã và pull request với hai tác vụ bắt buộc:
1. **Kiểm toán Liêm chính Khoa học tĩnh (`python scripts/audit_adas_rules.py`)**: Quét toàn bộ mã nguồn để đảm bảo không có số liệu gán cứng/giả lập, không cắt xén khung hình heuristic (`[:100]`), không gắn cứng đường dẫn ổ đĩa cá nhân và tuân thủ đầy đủ hợp đồng (bắt buộc mã thoát `0` — `PASS`).
2. **Bộ kiểm thử đơn vị & tích hợp tự động (`python -m pytest adas_app/tests/ -v`)**: Thực thi bộ kiểm thử tất định phủ kín hợp đồng dữ liệu, bộ đệm không khóa, lưu YAML chống dội, ByteTrack thuần NumPy, `ClothoidDepthVOEngine`, khóa biên an toàn, cooldown âm thanh, hộp đen `SHA-256` và kết xuất UI/i18n.

## 4. Khả năng mở rộng và bảo trì

- **Nâng cấp mô hình dạng cắm-và-chạy (Plug-and-Play)**: Do `PerceptionWorkerThread` giao tiếp hoàn toàn thông qua hợp đồng `FrameRecord v1.0.0`, việc nâng cấp `YOLOv10s` lên bộ phát hiện thế hệ mới hoặc thay `UFLDv2-R18` chỉ cần thay tệp `.onnx` và lớp bọc thích ứng mà không đụng tới `ClothoidDepthVOEngine v5.1`, máy trạng thái ISO hay giao diện.
- **Mở rộng đa ngôn ngữ (`i18n`)**: Thêm ngôn ngữ mới chỉ cần bổ sung một tệp từ điển JSON vào `adas_app/ui/locales/` mà không cần sửa mã Python giao diện.
- **Bộ nhớ giới hạn bền vững theo thời gian**: Lịch sử track trong `StandaloneByteTracker` và bộ lọc `1D Adaptive Kalman` áp dụng chính sách đào thải `TTL = 3.0 s`, trong khi `LatestFrameSlot` chỉ giữ tối đa một khung hình trong RAM, ngăn chặn rò rỉ RAM/VRAM khi vận hành liên tục nhiều giờ.

**Bảng 5.3**: Kết quả xác thực 12 Cổng nghiệm thu ứng dụng (`adas_app v1.0.0`).

| Mã cổng | Tiêu chí nghiệm thu | Phương thức kiểm chứng | Trạng thái |
| :---: | :--- | :--- | :---: |
| **AG-01** | Làm nóng khởi động nguội (`Warmup x10`) triệt tiêu giật khung đầu | `WarmupDialog` & bộ đo thời gian thực | **PASS** |
| **AG-02** | Không trễ hàng đợi `LatestFrameSlot` (`maxsize = 1`) | `tests/test_core_contracts.py` | **PASS** |
| **AG-03** | `ConfigSnapshot` không khóa + lưu YAML nguyên tử `300 ms` | `tests/test_config_manager.py` | **PASS** |
| **AG-04** | Khóa biên an toàn ISO 15623 / 17361 (`crit <= caut - 0.2 s`) | `tests/test_config_manager.py` | **PASS** |
| **AG-05** | `StandaloneByteTracker` thuần NumPy (không phụ thuộc `scipy`) | `tests/test_bytetrack.py` | **PASS** |
| **AG-06** | Bộ kiểm tra ONNX `mmap` zero-copy & định tuyến đa backend | `tests/test_inference_backend.py` | **PASS** |
| **AG-07** | Cooldown âm thanh cảnh báo + khóa tắt tiếng khi xe dừng | `tests/test_io_workers.py` | **PASS** |
| **AG-08** | Hộp đen 5 tệp có xác thực toàn vẹn `SHA256SUMS.txt` | `tests/test_io_workers.py` | **PASS** |
| **AG-09** | Truyền phát HTTP không màn hình `MJPEGStreamServer` | `tests/test_web_headless.py` | **PASS** |
| **AG-10** | Chuyển đổi song ngữ trực tiếp EN/VI (`en.json`, `vi.json`) | `tests/test_ui_i18n.py` | **PASS** |
| **AG-11** | Kết xuất video 834 khung hình chế độ Desktop & Cockpit không màn hình | `scripts/render_ui_replay_video.py` | **PASS** |
| **AG-12** | Bộ `pytest` + `audit_adas_rules.py` mã thoát `0` trên CI | `.github/workflows/ci.yml` | **PASS** |

<!-- pagebreak -->

# VI. Kết quả Thực nghiệm và Thảo luận

Toàn bộ số liệu định lượng trình bày trong chương này được trích xuất trực tiếp từ các lần chạy thực nghiệm thật không cắt xén heuristic (**`100%` toàn bộ 21 chuỗi KITTI Tracking — `8,008` khung hình liên tiếp**, bộ ablation và kiểm chuẩn vi sai `834` khung hình kinh điển, `1,000` ảnh KITTI Depth và các lần huấn luyện `100` epochs trên BDD100K qua 3 hạt giống độc lập). Các số liệu tham chiếu từ bài báo gốc đều được gắn nhãn tường minh `[Ref]` nhằm bảo đảm liêm chính khoa học tuyệt đối.

## 1. Kết quả và phân tích

### 1.1 Phân hệ 1: Phát hiện vật thể đa thế hệ và Bám vết đa đối tượng

Bốn kiến trúc YOLO hiện đại được huấn luyện trong cùng điều kiện siêu tham số (`100` epochs, `imgsz = 640`, `seed = 17`) trên tập giao thông đô thị 10 lớp BDD100K nhằm xác định đường biên Pareto tối ưu giữa khả năng phát hiện vật nhỏ và độ trễ không NMS.

**Bảng 6.1**: So sánh đa thế hệ mô hình phát hiện vật cản (Phân hệ 1) trên BDD100K (100 Epochs, 10 lớp, NVIDIA Tesla T4).

| Mô hình | Tham số (M) | GFLOPs | Trọng số (MB) | `mAP50` (%) | `mAP50-95` (%) | Precision (%) | Recall (%) | Net + NMS = Det (ms) | Track E2E (ms / FPS) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `YOLOv10n` | `2.3` | `6.7` | `5.48` | `46.53` | `25.72` | `68.07` | `42.81` | `8.71 + 0.00 = 8.71` | `12.00` (`83.3 FPS`) |
| `YOLOv8s` | `11.2` | `28.6` | `21.47` | `53.99` | `30.40` | `74.15` | `48.67` | `8.74 + 0.91 = 9.65` | `13.83` (`72.3 FPS`) |
| `YOLO11s` | `9.4` | `21.5` | `18.28` | `53.57` | `30.22` | `74.02` | `48.36` | `9.49 + 0.93 = 10.42` | `14.08` (`71.0 FPS`) |
| **`YOLOv10s` (Được chọn)** | **`7.2`** | **`21.6`** | **`15.76`** | **`53.52`** | **`30.22`** | **`74.02`** | **`48.38`** | **`8.82 + 0.00 = 8.82`** | **`12.38` (`80.8 FPS`)** |

**Phân tích**: `YOLOv10s` đạt độ chính xác gần như tương đương `YOLOv8s` (`53.52%` so với `53.99%` `mAP50`, `30.22%` so với `30.40%` `mAP50-95`) và ngang bằng `YOLO11s` (`30.22%` `mAP50-95`) trong khi giảm **`35.7%`** số tham số (`7.2M` so với `11.2M`), giảm **`24.5%`** chi phí tính toán (`21.6` so với `28.6` GFLOPs) và giảm tổng độ trễ phát hiện PyTorch **`8.6%` so với `YOLOv8s`** (`8.82 ms` vs. `9.65 ms`) cùng **`15.4%` so với `YOLO11s`** (`8.82 ms` vs. `10.42 ms`) nhờ triệt tiêu hoàn toàn chi phí hậu xử lý NMS (`0.00 ms`). Các Hình 6.1–6.4 trực quan hóa quá trình hội tụ 100 epochs, đường cong Precision-Recall, ma trận nhầm lẫn chuẩn hóa và đường biên Pareto đa thế hệ.

![Đường cong hội tụ huấn luyện YOLOv10s 100 Epochs](./media/fig_sub1_01_yolov10s_training.png)

*Hình 6.1: Đường cong hội tụ huấn luyện `YOLOv10s` 100 Epochs trên BDD100K (10 lớp).*

![Đường cong Precision-Recall 10 lớp YOLOv10s](./media/fig_sub1_02_yolov10s_pr_curve.png)

*Hình 6.2: Đường cong Precision-Recall (`BoxPR`) 10 lớp của `YOLOv10s` trên tập kiểm định BDD100K.*

![Ma trận nhầm lẫn chuẩn hóa 10 lớp YOLOv10s](./media/fig_sub1_03_confusion_matrix.png)

*Hình 6.3: Ma trận nhầm lẫn chuẩn hóa 10 lớp của `YOLOv10s` trên BDD100K.*

![Đường biên Pareto phát hiện vật thể đa thế hệ YOLO](./media/fig_sub1_04_detection_pareto.png)

*Hình 6.4: Đường biên Pareto phát hiện vật thể đa thế hệ YOLO (`mAP` vs. Độ trễ suy luận).*

Tiếp theo, hiệu năng bám vết đa đối tượng được đánh giá theo **giao thức chuẩn KITTI TrackEval lọc 2 lớp** (`Car + Van -> Car`, `Pedestrian`, loại trừ vùng `DontCare`, ngưỡng khớp `IoU >= 0.50`) trên sàng lọc đa kiến trúc (`834f`), xác thực 3 hạt giống (`seeds 17, 29, 43`), quét tham số ByteTrack `track_low_thresh` (`834f` TensorRT), và toàn bộ **21 chuỗi KITTI (`8,008` khung hình)**.

**Bảng 6.2**: Đánh giá bám vết lọc lớp, Xác thực 3 hạt giống & Ablation `track_low_thresh` của ByteTrack (KITTI 21 chuỗi / 8,008f & 834f, NVIDIA Tesla T4).

| Phạm vi đánh giá | Cấu hình / Phân tập | `MOTA` (%) | `IDF1` (%) | `HOTA` (%) | `ID_Sw` (↓) | Độ trễ Det (ms) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Đa kiến trúc (`834f`, PyTorch)** | `YOLOv10s` (Pre-trained COCO zero-shot) | `43.97` | `62.42` | `47.67` | `31` | `8.82` |
| **Đa kiến trúc (`834f`, PyTorch)** | `YOLOv10n` (BDD100K, `seed 17`) | `51.72` | `67.03` | `54.52` | `42` | `8.71` |
| **Đa kiến trúc (`834f`, PyTorch)** | `YOLO11s` (BDD100K, `seed 17`) | `54.53` | `71.82` | `59.77` | `41` | `10.42` |
| **Xác thực 3 hạt giống (`834f`, $N=3$)** | `YOLOv8s` (`seeds 17, 29, 43`) | `53.02 ± 1.07` | `71.46 ± 0.81` | `59.43 ± 0.77` | `53.7 ± 2.5` | `8.76 ± 0.05`* |
| **Xác thực 3 hạt giống (`834f`, $N=3$)** | **`YOLOv10s` (`seeds 17, 29, 43`, Chọn)** | **`55.09 ± 0.87`** | **`71.63 ± 0.75`** | **`59.55 ± 0.82`** | **`46.0 ± 9.9`** | **`8.86 ± 0.03`** |
| **Quét ByteTrack (`834f`, TRT)** | `track_low_thresh = 0.10` | `49.63` | `70.29` | `57.83` | `58` | `3.46` |
| **Quét ByteTrack (`834f`, TRT)** | `track_low_thresh = 0.20` | `49.73` | `70.22` | `57.77` | `59` | `3.46` |
| **Quét ByteTrack (`834f`, TRT)** | **`track_low_thresh = 0.30` (Tối ưu)** | **`50.77`** | **`71.23`** | **`58.47`** | **`56`** | **`3.46`** |
| **Toàn tập 21 chuỗi (`8,008f`, TRT)** | **`Car Only` (`30,601` GT)** | **`58.57`** | **`74.41`** | **`62.95`** | **`285`** | **`3.46`** |
| **Toàn tập 21 chuỗi (`8,008f`, TRT)** | **`Official 2-Class (Car + Ped)` (`42,071` GT)** | **`53.75`** | **`70.10`** | **`58.32`** | **`493`** | **`3.46`** |

*\*Ghi chú: Giá trị `8.76 ± 0.05 ms` của `YOLOv8s` là thời gian forward mạng thuần chưa cộng `+0.91 ms` chi phí NMS (`9.65 ms` tổng). Trên toàn tập 21 chuỗi 2 lớp, 5 chuỗi trùng VKITTI đạt `58.64%` MOTA so với `51.66%` trên 16 chuỗi hoàn toàn ngoại lai (`Strict-OOD`).*

*Phân tích*: Tinh chỉnh trên BDD100K 10 lớp nâng MOTA của `YOLOv10s` thêm **`+11.12` điểm phần trăm** so với COCO zero-shot (`55.09%` vs. `43.97%`), và `YOLOv10s` vượt `YOLOv8s` ổn định qua 3 hạt giống (`+2.07%` MOTA, ít đổi ID hơn) mà không có dao động trễ NMS. Trong quét ngưỡng ByteTrack trên TensorRT (Hình 6.5), `track_low_thresh = 0.30` đạt đỉnh đồng thời ở cả `MOTA` (`50.77%`), `IDF1` (`71.23%`), `HOTA` (`58.47%`) và `ID Switches` thấp nhất (`56`), đạt **`58.57%` Car MOTA (`62.95%` HOTA)** trên toàn bộ 8,008 khung hình KITTI.

![Thí nghiệm Ablation track_low_thresh của ByteTrack](./media/fig_sub1_05_bytetrack_ablation.png)

*Hình 6.5: Thí nghiệm Ablation `track_low_thresh` của ByteTrack trên 834 khung hình KITTI.*

### 1.2 Phân hệ 2: Phát hiện làn đường neo lai và LDW

**Bảng 6.3**: Kết quả thực nghiệm phát hiện làn đường (Phân hệ 2 — `UFLDv2 ResNet-18` FP16 trên CULane & KITTI 834 Frames).

| Tiêu chí / Chỉ số | Kết quả thực đo | Tham chiếu / Mục tiêu | Ghi chú |
| :--- | :---: | :---: | :--- |
| **Độ trễ suy luận GPU thuần** | `4.70 ± 0.12 ms` (`~212.8 FPS`) | `<= 10.0 ms` | Tesla T4 FP16 chạy độc lập |
| **Dung lượng VRAM đỉnh** | `830 – 1,150 MB` | `<= 1,500 MB` | Bao gồm đầu neo ResNet-18 |
| **`F1-measure` tổng thể CULane** | `71.50%` (kiểm chứng FP16 315 mẫu phân tầng) | `76.20%` `[Ref]` full-test (`34,680f`) [11] | `Normal: 90.14%`, `Crowded: 76.47%`; không so chéo số đếm FP `Crossroad` của tập con 35 mẫu |
| **Độ trễ khâu tích hợp (`v6.0`)** | `8.856 ms` (`P95 = 10.283 ms`) | `<= 10.5 ms` | Speed Gate giữ `pytorch_fp16` (`7.26 ms` vs `10.38 ms` ORT-CUDA) |
| **Độ lệch ngang TB đoạn thẳng KITTI** | `0.12 m` | `<= 0.35 m` | Đánh giá độc lập 834f đoạn thẳng |
| **Giảm độ giật B-Spline + EMA** | Giảm **`71.4%`** | `>= 50%` | Chi phí CPU tăng thêm: `+0.08 ms` |

![Chỉ số F1 của UFLDv2-R18 trên 9 kịch bản CULane](./media/fig_sub2_01_culane_scenarios.png)

*Hình 6.6: Chỉ số F1 của `UFLDv2 ResNet-18` trên 9 kịch bản lái xe CULane.*

![Biểu đồ đánh đổi Pareto phát hiện làn đường](./media/fig_sub2_02_lane_pareto.png)

*Hình 6.7: Biểu đồ đánh đổi Pareto phát hiện làn đường (Độ chính xác `F1` vs. Tốc độ GPU).*

### 1.3 Phân hệ 3: Độ sâu mét đơn mục và TTC hiệu chuẩn theo LiDAR

**Bảng 6.4**: Kết quả độ sâu đơn mục & TTC hiệu chuẩn theo LiDAR (Phân hệ 3 — `Depth Anything V2 Metric ViT-S`, `24.8M`, Chế độ chuẩn 518 px & Chế độ nén 21 chuỗi không rò rỉ).

| Phạm vi đánh giá & Độ phân giải | Chỉ số | Kết quả thực đo | So sánh / Ý nghĩa |
| :--- | :--- | :---: | :--- |
| **KITTI Depth 1,000 ảnh (`518 px` cạnh ngắn)** | GPU Forward / VRAM tensor mô hình | `15.04 ms` (`P95 = 15.19 ms`) / `86.90 MB` | Chưa gồm ngữ cảnh CUDA (nhẹ hơn `~32x` so với UniDepth `2.8 GB`) |
| **KITTI Depth 1,000 ảnh (`518 px` cạnh ngắn)** | Chưa hiệu chuẩn `AbsRel` / `RMSE` / $\delta_1$ | `0.1818` / `6.98 m` / `71.21%` | $\delta_2 = 90.04\%$, $\delta_3 = 95.23\%$ |
| **Cặp vật thể độ phân giải đầy đủ (`4,294` cặp, `518 px`)** | `MAE_Z` / `RMSE_Z` / `AbsRel` | **`0.671 m`** / **`1.229 m`** / **`2.35%`** | OLS $\alpha = 0.997823$, $\beta = 0.059170$ |
| **5-Fold Seq-Disjoint Huber CV (`154 x 518`, 21 chuỗi)** | Vùng gần `1.5–15 m` / FCW `1.5–25 m` / `1.5–40 m` `MAE_Z` | **`1.210 m`** (`11.69%`) / **`2.097 m`** / `4.177 m` | `8,721` xe không che khuất (`364` tracks), $\alpha \in [0.648, 0.665]$ |
| **Không rò rỉ `5 VKITTI -> 16 Strict-OOD` (`154 x 518`)** | Vùng gần `1.5–15 m` (`1,506` cặp) / FCW `1.5–25 m` (`3,206` cặp) | **`1.439 m`** ($\delta_1 = 80.21\%$) / **`2.417 m`** ($\delta_1 = 77.35\%$) | $\alpha = 0.6434$, $\beta = -0.0897$; `1.5–40 m`: `5.136 m`; không lọc `1–80 m` (`29,236` cặp): `7.249 m` |
| **Cận cảnh (`518 px`, `10.22 m`) vs. Không lọc 21 chuỗi (`154 x 518`, `7,266` bước)** | `MAE_vz` (Theil-Sen vs. 1D Kalman) | **`0.21` vs. `0.33 m/s`** (cận cảnh) / **`3.66` vs. `3.71 m/s`** (không lọc `1–80 m`) | Đường ống trực tuyến chọn `1D Adaptive Kalman` (`46.4 us/bước`, không trễ cửa sổ 7 khung + quán tính) + `TTC = 2A/(dA/dt)` |

![Kiểm chứng chéo độ sâu DA-V2 với LiDAR 64 tia](./media/fig_sub3_01_lidar_crossval.png)

*Hình 6.8: Kiểm chứng chéo độ sâu `Depth Anything V2 Metric ViT-S` với LiDAR Velodyne 64 tia.*

![Phân tích độ chính xác vận tốc tiếp cận và TTC](./media/fig_sub3_02_ttc_velocity.png)

*Hình 6.9: Phân tích độ chính xác vận tốc tiếp cận và TTC của bộ lọc `1D Adaptive Kalman`.*

![Ma trận đánh đổi 12 tổ hợp Độ sâu x TTC](./media/fig_sub3_03_ttc_matrix.png)

*Hình 6.10: Ma trận đánh đổi 12 tổ hợp Bộ ước lượng Độ sâu × TTC.*

![Dòng thời gian rủi ro va chạm chuẩn ISO 15623](./media/fig_sub3_04_risk_timeline.png)

*Hình 6.11: Dòng thời gian rủi ro va chạm & TTC chuẩn ISO 15623 liên tục trên KITTI Tracking.*

### 1.4 Master Integrated Pipeline `v6.0`: Cổng Tối ưu hóa, Hiệu năng Toàn tuyến 21 Chuỗi, VO và 3D FCW

Trước khi chạy kiểm định toàn tuyến trên 21 chuỗi (`8,008` khung hình) trên NVIDIA Tesla T4, từng mô hình nhận thức được kiểm định qua **Cổng Tương đương Số học & Cổng Tốc độ** tự động.

**Bảng 6.5**: So sánh Trước vs. Sau tối ưu ONNX/TensorRT của Master Pipeline `v6.0` (Parity & Speed Gates trên Tesla T4).

| Mô hình phân hệ | Nền gốc (`PyTorch FP16`) | Ứng viên tăng tốc | Hệ số tăng tốc | Xác thực tương đương số học | Quyết định Cổng (`active_backends`) |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **`YOLOv10s`** | `8.842 ms` | `tensorrt_fp16_mixed`: **`4.805 ms`** | **`1.84x`** | `Recall@IoU50 = 94.64%` (`>= 90%`) | **CHỌN (`tensorrt_fp16_mixed`)** |
| **`Depth Anything V2 ViT-S`** | `23.609 ms` | `onnx_cuda`: **`7.310 ms`** | **`3.23x`** | `MAE = 0.0217 m`, `P99 = 0.1406 m`, `0 NaN` | **CHỌN (`onnx_cuda`)** |
| **`UFLDv2 ResNet-18`** | **`7.257 ms`** | `onnx_cuda`: `10.377 ms` | `0.70x` | `mean_dx = 0.5035 px` (`<= 1.5 px`) | **GIỮ `pytorch_fp16` (Speed Gate)** |

*Nhận định quan trọng*: Cổng Tốc độ tự động đã ngăn chặn bẫy hồi quy "ép tất cả sang ONNX một cách mù quáng"—do `UFLDv2-R18` dùng tích chập ResNet-18 rất nhẹ cùng đầu lưới neo đặc thù có chi phí điều phối ONNX Runtime lớn hơn PyTorch FP16 trên Tesla T4, việc giữ `pytorch_fp16` giúp tiết kiệm **`3.12 ms/khung hình`**.

Chạy cấu hình dị thể đã được tuyển chọn trên **100% toàn bộ 21 chuỗi KITTI Tracking (`8,008` khung hình liên tiếp)** thu được bảng phân rã độ trễ toàn tuyến tại Bảng 6.6 và Hình 6.12.

**Bảng 6.6**: Phân rã độ trễ thời gian thực theo từng công đoạn của Master Pipeline `v6.0` (21 chuỗi KITTI / 8,008 Frames, NVIDIA Tesla T4).

| Công đoạn Pipeline | Backend thực thi | Độ trễ TB (ms) | Độ trễ `P95` (ms) | Tỷ trọng Tổng cộng dồn (%) |
| :--- | :--- | :---: | :---: | :---: |
| **1. Phát hiện vật thể (`Det`)** | `tensorrt_fp16_mixed` | `3.459` | `3.748` | `13.2%` |
| **2. Bám vết đa đối tượng (`ByT`)** | Thuần NumPy CPU (chồng lấp) | `0.903` | `1.484` | `3.5%` |
| **3. Độ sâu mét đơn mục (`Dep`)** | `onnx_cuda` (`Mixed-FP16`, `154 x 518`) | `6.897` | `7.520` | `26.4%` |
| **4. 1D Kalman + Looming TTC (`TTC`)** | Thuần NumPy CPU | `0.764` | `1.561` | `2.9%` |
| **5. Phát hiện làn đường (`Lan`)** | `pytorch_fp16` | `8.856` | `10.283` | `33.9%` |
| **6. Hợp nhất Clothoid 3D & ISO (`Fus`)** | `ClothoidDepthVOEngine v5.1` | `5.270` | `7.691` | `20.2%` |
| **Tổng AI Toàn tuyến (`mean / P95`)** | **Cộng hưởng dị thể** | **`25.98 ms` (`38.50 FPS`)** | **`29.52 ms` (`<= 35.0 ms`)** | **Tổng tuần tự `26.15 ms` (PASS)** |
| **VRAM GPU đỉnh** | Ngữ cảnh thống nhất | **`1738.88 MB`** (`~1.70 GB`) | Mục tiêu `< 2,048 MB` | **PASS** |

![Biểu đồ phân rã độ trễ Pipeline v6.0](./media/fig_exp_01_latency_v54.png)

*Hình 6.12: Biểu đồ phân rã độ trễ thời gian thực & Cổng Tối ưu hóa trên 21 chuỗi KITTI (8,008 Khung, Tesla T4).*

**Kiểm định Đo hành trình Thị giác OXTS & 3D Ground-Truth FCW trên Toàn bộ 21 Chuỗi (`8,008` Khung)**:
- **Đo hành trình thị giác đối soát KITTI OXTS GPS/IMU**: Trên đủ `8,008` khung hình, KLT + độ sâu có mặt nạ vật thể đạt $MAE_v = \mathbf{1.650\text{ m/s}}$ (tương quan Pearson $r = 0.862$) và sai số tốc độ xoay góc $MAE_{\omega} = \mathbf{0.0186\text{ rad/s}}$ ($r = 0.960$), khóa xe đứng yên đạt **`97.41%`** trên `1,234` khung xe dừng ($MAE_v = 0.046\text{ m/s}$, $MAE_{\omega} = 0.0005\text{ rad/s}$), và độ bền dịch miền rất ổn định giữa 5 chuỗi trùng VKITTI (`1.628 m/s`) với 16 chuỗi `Strict-OOD` (`1.657 m/s`, chênh lệch chỉ `+0.029 m/s`).
- **Cảnh báo FCW đối soát 3D Ground Truth & Triệt tiêu Báo giả Làn kề**: Chế độ Cân bằng (Balanced — VKITTI-Cal) cho mức Caution đạt **`Precision = 76.27%`**, **`Recall = 58.15%`**, **`F1 = 65.99%`** và **`Specificity = 98.35%`** (chế độ Thực địa Chính xác cao: `Precision = 86.94%`, `Specificity = 99.52%`; mức Khẩn cấp Critical: `Specificity = 99.94%`, `5 / 7,989` dương tính giả). Đặc biệt, trên `7,590` mục tiêu ở làn kề ($|X| \in [1.4, 4.0]\text{ m}$, $Z \le 25\text{ m}$), `Strict Ego-Corridor Gating` **triệt tiêu `98.73%` cảnh báo giả FCW (`2,905 -> 37`)**.
- **Sự kiện trên 3 chuỗi kinh điển (`834` khung: `0000`, `0001`, `0002`)**: Ghi nhận **`0` cảnh báo FCW Critical**, **`24` khung hình FCW Caution**, **`22` khung hình LDW Warning**, **`441` khung hình LDW Standby**, **`353` khung hình Giao lộ mở**, và **`114` khung hình Hành lang hẹp**.

### 1.5 Xác thực 11 Cổng Vi sai Thời gian, Động học và An toàn Hợp nhất

Để chứng minh tốc độ khung hình cao không đánh đổi bằng bất ổn định liên khung, trễ thoát cua hay ảo giác hình học, toàn bộ đầu ra 834 khung hình được kiểm chứng qua bộ đối chứng vi sai 11 cổng (`offline_replay_benchmark.py`).

**Bảng 6.7**: Kết quả xác thực 11 Cổng vi sai & động học Clothoid hợp nhất (`offline_replay_benchmark.py`, 834 Frames).

| Nhóm cổng | Chỉ số kiểm chứng | Giá trị thực đo | Tiêu chuẩn đạt | Trạng thái |
| :--- | :--- | :---: | :---: | :---: |
| **SAFETY** | Độ trôi khi xe dừng (`Seq 0002`, `0002_stat_drift`) | **`0.000 px`** | `== 0.000 px` | **PASS** |
| **SAFETY** | Lệch đồng bộ HUD với trạng thái (`desync`) | **`0`** | `== 0` | **PASS** |
| **SAFETY** | Vẽ đè lên người đi bộ/xe đạp (`vru_draw_over`) | **`0`** | `== 0` | **PASS** |
| **H1** | Độ trôi neo capo tối đa (`H1_max_hood_drift_px`) | **`0.44 px`** | `<= 2.0 px` | **PASS** |
| **H3** | Xuyên thấu hộp xe / Cắt ngang vạch làn vật lý | **`0` / `0`** | `== 0 / == 0` | **PASS** |
| **H4** | Gán nhầm làn xe ở cự ly xa (`> 40 m`) | **`0`** | `== 0` | **PASS** |
| **H5** | Sai số điểm cuối khi trả lái (`Seq 0001 f242`) | **`4.4 px`** | `<= 15.0 px` | **PASS** |
| **G1** | Bước nhảy liên khung tối đa (`|ΔX|@18 m`) / Đảo dấu | **`1.179 m` / `0`** | `<= 1.5 m / == 0` | **PASS** |
| **G2** | Sai số quỹ đạo BEV ADE (`Seq 0001` cua / `Seq 0000`) | **`0.513 m` / `0.698 m`** | `<= 0.80 m` | **PASS** |
| **G3** | Uốn cong giả trên đường thẳng (`Seq 0000/0002`) | **`3.18%` (`16/503`)** | `<= 5.0%` | **PASS** |
| **G4** | Độ trễ trả lái thoát cua (`G4_c2_exit_lag_frames`) | **`0 frames`** | `== 0` | **PASS** |
| **G5 / G6** | Độ phủ không gian trống / Thời gian TB Clothoid VO | **`97.1%` / `5.571 ms`** | `>= 95% / <= 10 ms` | **PASS** |
| **MASTER** | **`UNIFIED MASTER ALL_PASS (H1–H5 + G1–G6 + SAFETY)`** | **`True`** | **`True`** | **ALL PASS** |

![Kiểm chứng trực quan thoát cua Clothoid v5.1](./media/fig_exp_02_clothoid_curve_exit.jpg)

*Hình 6.13: Kiểm chứng trực quan thoát cua của `ClothoidDepthVOEngine v5.1` (`Seq 0001`, Khung `0242`, `G4 = 0`, `H5 = 4.4 px`).*

Để định lượng đóng góp riêng của từng thành phần kiến trúc trên cùng phần cứng, **9 biến thể đường ống toàn tuyến** đã được thực thi nối tiếp trong cùng một phiên GPU NVIDIA Tesla T4 trên đủ 834 khung hình KITTI kinh điển (Bảng 6.8).

**Bảng 6.8**: Thực nghiệm Ablation Toàn tuyến 9 Biến thể Cùng Phiên GPU (834 Khung KITTI, NVIDIA Tesla T4).

| Biến thể cấu hình | Độ trễ AI TB (FPS) | Tầng `Fus` (ms) | `MOTA` (2-Class) | Adj. False FCW (↓) | Độ rung Hành lang (TB / `P95` px) | `VL2` / Standby (khung) | Sai số Chân trời (px) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Baseline-1` (`YOLOv10s` COCO + Lọc 2D) | `20.34 ms` (`49.2`) | `0.72` | `44.26%` | `14` | `16.55` (`83.7`) | — | — |
| `Baseline-2` (`YOLOv10s` BDD100K + Lọc 2D) | `20.10 ms` (`49.8`) | `0.73` | `50.77%` | `21` | `16.55` (`83.7`) | — | — |
| `Partial-3` (Hợp nhất 3D, Độ sâu thô chưa hiệu chuẩn) | `25.38 ms` (`39.4`) | `5.33` | `50.77%` | `0` | `1.02` | `145 / 470` | — |
| **`Proposed Full` (Đầy đủ, cùng phiên)*** | **`27.34 ms` (`36.6`)** | **`5.45`** | **`50.77%`** | **`0`** | **`1.03` (`4.0`, `-93.8%`)** | **`210 / 440`** | `0.00` |
| `w/o Clothoid Curvature` (Chỉ tuyến tính) | `25.04 ms` (`39.9`) | — | `50.77%` | `0` | `0.86` (Tuyến tính) | `208 / 441` | — |
| `w/o Corridor Smoother` (Bỏ lọc pha lái) | `26.60 ms` (`37.6`) | — | `50.77%` | `0` | `3.03` (`11.0`, kém `3x`) | — | — |
| `w/o Virtual Lane 2 (VL2)` | `24.87 ms` (`40.2`) | — | `50.77%` | `0` | — | `0 / 560` (`+120` mù) | — |
| `Pitch +8 px` (FOE cố định chưa hiệu chuẩn) | `27.12 ms` (`36.9`) | — | `50.77%` | `0` | — | — | `8.00` |
| **`Proposed + Online Auto-FOE (+8 px)`** | **`25.36 ms` (`39.4`)** | **`5.36`** | **`50.77%`** | **`0`** | — | — | **`2.44` (`-69.5%`)** |

*\*Đo trong phiên ablation chung 9 biến thể (`25.98 ms / 38.50 FPS` trong phiên kiểm định độc lập toàn tập 21 chuỗi / `8,008` khung tại Bảng 6.6).*

### 1.6 Phân tích Ca lỗi và Kịch bản Biên

Soi trực quan trung thực các chuỗi chuyển tiếp liên tiếp trên 834 khung hình KITTI chỉ ra 4 tình huống biên còn tồn tại:
1. **Che khuất gần hoàn toàn**: Khi xe lớn ở làn bên che kín vạch kẻ hoặc người đi bộ bất ngờ bước ra từ sau xe tải đỗ, thị giác đơn mục không thể quan sát hình học bị khuất cho tới khi đối tượng lộ diện (được giảm nhẹ một phần nhờ `track_buffer = 30` của `StandaloneByteTracker` và làn lề phải `VL2`).
2. **Vật thể nhỏ ở cự ly xa (`< 32 x 32 px`)**: Ngoài khoảng cách `55–60 m`, người đi bộ và ô tô chiếm rất ít pixel ở độ phân giải đầu vào `640 x 640`, làm tăng độ rung hộp giới hạn và nhiễu độ sâu (được giảm nhẹ nhờ cổng `H4` ở cự ly `> 40 m` và cắt viền ROI `20%`).
3. **Giao lộ rộng không vạch kẻ (`353` khung hình)**: Tại các ngã tư rộng không sơn vạch kẻ và thưa vỉa hè, `LDW` chủ động chuyển về `Standby` (`441` khung hình) thay vì bịa đặt vạch làn ảo.
4. **Chói nắng tương phản mạnh / Bóng cây rậm**: Biến thiên phơi sáng đột ngột trên đại lộ rợp bóng cây (`Seq 0000`) đôi lúc làm giảm độ tin cậy tức thời của `UFLDv2`, được bộ làm mượt `B-Spline + EMA` hấp thụ trừ khi thời gian che khuất vượt quá `0.5 s`.

![Thư viện các ca lỗi định tính](./media/fig_exp_03_failure_gallery.jpg)

*Hình 6.14: Thư viện tình huống biên định tính từ bản chạy Tesla T4: (a) Che khuất gần & Hành lang hẹp, (b) Bóng râm tương phản cao & Ánh sáng loang lổ, và (c) Giao lộ không vạch kẻ & Vật thể nhỏ cự ly xa (`< 32 x 32 px`).*

## 2. Thảo luận

### 2.1 Giải đáp các Câu hỏi Nghiên cứu (RQ1–RQ4)

- **RQ1 (Ngân sách Thời gian thực & VRAM)**: **Đạt.** Trên toàn bộ 21 chuỗi KITTI Tracking (`8,008` khung hình), kiến trúc tách rời `1 -> 3 -> 2 -> 4` kèm bộ định tuyến ONNX/TensorRT có Cổng Parity/Speed đạt trung bình **`25.98 ms`** (**`38.50 FPS`**), `P95` **`29.52 ms`** (`<= 35.0 ms`) và VRAM đỉnh **`1738.88 MB`** (`< 2.0 GB`) trên Tesla T4—bác bỏ định kiến rằng 3 mô hình SOTA độc lập không thể chạy đồng thời trong ngân sách `35 ms` / `2 GB`.
- **RQ2 (Hiệu chuẩn Tỷ lệ Đơn mục & Độ chính xác TTC)**: **Đạt.** Ở độ phân giải chuẩn `518 px` cạnh ngắn (`4,294` cặp LiDAR), hiệu chuẩn OLS đạt **`MAE_Z = 0.671 m`** (`AbsRel = 2.35%`) và sai số vận tốc cận cảnh `0.21–0.33 m/s`. Ở chế độ nén thời gian thực `154 x 518` (`6.90 ms`), hiệu chuẩn Huber không rò rỉ dữ liệu `5 VKITTI -> 16 Strict-OOD` đạt **`MAE_Z = 1.439 m`** (`1.5–15 m`) và **`2.417 m`** (`1.5–25 m`), cho Precision FCW `76.27%–86.94%` và **triệt tiêu `98.73%` cảnh báo giả làn kề**.
- **RQ3 (Ổn định Động học Liên khung)**: **Đạt.** `ClothoidDepthVOEngine v5.1` đạt tương quan cao với OXTS GPS/IMU ($r_{\omega} = 0.960$, khóa tĩnh `97.41%`), giảm độ rung hành lang **`93.8%`** (`16.55 -> 1.03 px`), triệt tiêu trôi tĩnh (`0.000 px`), trễ thoát cua (`0 frames`), đảo dấu (`0`) và vẽ đè VRU (`0`), đồng thời giảm **`69.5%`** sai số đường chân trời do góc chúi `+8 px` nhờ `Online Auto-FOE`.
- **RQ4 (Khả năng Triển khai Biên Đa nền tảng)**: **Đạt.** `adas_app v1.0.0` loại bỏ hoàn toàn yêu cầu `PyTorch` và `scipy` trên máy Windows người dùng cuối nhờ ONNX Runtime (`DirectML`/`CUDA`/`TensorRT`) và ByteTrack thuần NumPy, đã xác thực bằng `28/28` kiểm thử tự động và CI.

### 2.2 Đánh đổi Kỹ thuật và Minh bạch Phạm vi

- **Đánh đổi Độ phân giải vs. Độ sâu Tầm xa (`518 px` vs. `154 x 518`)**: Nén ảnh toàn cảnh KITTI về `154 x 518` rút độ trễ `Depth Anything V2` xuống `6.90 ms` (tăng tốc `3.23x`) trong khi vẫn giữ sai số cận cảnh OOD `1.44 m` tại vùng phanh khẩn cấp (`Z <= 15 m`), đi kèm đánh đổi tự nhiên là phương sai độ sâu tăng dần ngoài `25–40 m` (`5.14 m` ở `1.5–40 m`; `7.25 m` toàn tập không lọc `1–80 m` bao gồm che khuất nặng).
- **Tesla T4 Cloud so với Đo thực địa Jetson Orin Nano**: Bộ công cụ triển khai Jetson (`setup_jetson.sh`, `jetson_max_perf.sh`, `kltn-adas.service`, luồng GStreamer `nvarguscamerasrc` và gói `jetson-bundle`) đã hoàn thiện đầy đủ trong trần `< 2.0 GB` VRAM, song nhật ký đo FPS thực địa trên bo mạch Jetson Orin Nano gắn xe thật chưa thực hiện và được ghi rõ là bước kiểm chứng kế tiếp.
- **Nghiệm thu kỹ thuật so với Khảo sát UAT tài xế**: Toàn bộ `12` Cổng nghiệm thu ứng dụng (`Bảng 5.3`) và `28/28` kiểm thử `pytest` đều đạt; khảo sát trải nghiệm người lái chính thức (SUS / CSAT) thuộc phạm vi phát triển sau khóa luận do cần phê duyệt buồng lái mô phỏng hoặc đường thử khép kín.

## 3. Khuyến nghị kỹ thuật

1. **Áp dụng Cổng Parity & Speed tự động trong Pipeline đa mô hình**: Không nên mặc định một trình biên dịch (`ONNX` hay `TensorRT`) luôn nhanh hơn cho mọi khung xương; cổng lọc theo từng mô hình đã tiết kiệm `3.12 ms/khung` trên `UFLDv2-R18` mà vẫn giữ nguyên độ chính xác.
2. **Thiết lập bộ đối chứng động học liên khung bên cạnh trung bình từng khung**: Các chỉ số trung bình (`ADE`, `mAP`) che giấu những lỗi an toàn nghiêm trọng như trễ thoát cua, trôi tĩnh và đảo dấu. Tích hợp bộ 11 cổng kiểm chứng (`G1–G6`, `H1–H5`) từ sớm giúp chống hồi quy hiệu quả.
3. **Ưu tiên kiến trúc đa luồng Không trễ hàng đợi (`maxsize = 1`) cho giao diện an toàn**: Tách biệt luồng thu ảnh, suy luận, hiển thị và ghi đĩa đảm bảo mọi độ trễ đĩa/UI thoáng qua không bao giờ làm chậm cảnh báo va chạm.

## 4. Chiêm nghiệm cá nhân

Thực hiện đồ án `FA26AI50` giúp nhóm nhận thức sâu sắc rằng việc chuyển hóa các mô hình học sâu từ notebook học thuật thành một ứng dụng an toàn tất định đòi hỏi kỷ luật kỹ thuật hệ thống khắt khe ngang bằng với việc tối ưu độ chính xác mô hình. Các phiên bản đầu từng gặp những lỗi thời gian tinh vi—như hiện tượng vẫy đuôi hành lang Clothoid khi thoát cua hay tràn số `FP16` `NaN` tại lớp chuẩn hóa Vision Transformer—chỉ lộ diện khi nhóm xây dựng quy trình soi chuỗi khung hình liên tiếp và bộ đối chứng vi sai 11 cổng. Việc chuẩn hóa hợp đồng dữ liệu bất biến (`FrameRecord v1.0.0`), kiểm thử CI tự động và nguyên tắc liêm chính khoa học tuyệt đối đã gắn kết ba mô-đun nghiên cứu độc lập thành một nền tảng ADAS hoàn chỉnh, dễ bảo trì.

<!-- pagebreak -->

# VII. Kết luận

## 1. Tóm tắt các phát hiện chính

Đồ án tốt nghiệp `FA26AI50` đã thiết kế, kiểm chứng và đóng gói thành công một hệ thống **Only-Vision Real-Time ADAS** thực hiện đồng thời phát hiện/bám vết 10 lớp vật cản, phát hiện làn đường neo lai, ước lượng độ sâu mét đơn mục đã hiệu chuẩn và cảnh báo FCW/LDW theo ngưỡng tham chiếu ISO 15623 / 17361 chỉ từ một camera RGB đơn mục. Nhờ **Kiến trúc Mô-đun Cộng hưởng Tách rời (`1 -> 3 -> 2 -> 4`, `synergistic_v3`)**, Cổng Parity/Speed ONNX/TensorRT tự động và lõi hợp nhất 3D `ClothoidDepthVOEngine v5.1`, hệ thống đạt độ trễ AI trung bình **`25.98 ms`** (**`38.50 FPS`**), `P95` **`29.52 ms`** (`<= 35.0 ms`), VRAM đỉnh **`1738.88 MB`** (`< 2.0 GB`), **`58.57%`** Car MOTA (`62.95%` HOTA), `MAE` độ sâu **`0.671 m`** (độc lập `518 px`) / **`1.44 m`** (vùng gần OOD không rò rỉ), **triệt tiêu `98.73%` cảnh báo giả làn kề** trên **100% toàn bộ 21 chuỗi KITTI Tracking (`8,008` khung hình)**, và **`11/11` `UNIFIED MASTER ALL_PASS`** trên tập kiểm chuẩn vi sai 834 khung.

## 2. Đóng góp và nhìn nhận về dự án

1. **Kiến trúc ADAS Cộng hưởng Tách rời**: Chứng minh định lượng rằng điều phối ba mô hình đơn nhiệm chuyên biệt (`YOLOv10s`, `UFLDv2-R18`, `Depth Anything V2 Metric ViT-S`) vừa xóa bỏ xung đột gradient của mạng đa nhiệm, vừa đáp ứng ngân sách `< 35 ms` và `< 2.0 GB` VRAM.
2. **Hợp nhất Động học 3D (`ClothoidDepthVOEngine v5.1`)**: Tích hợp hình học mặt đường 3D có mặt nạ vật thể, tổng hợp lề phải ảo (`VL2`), hiệu chuẩn chân trời trực tuyến `Auto-FOE` và bộ xác thực liên khung 11 cổng triệt tiêu trôi tĩnh (`0.000 px`) và trễ thoát cua (`0 frames`).
3. **Phần mềm Biên Đa nền tảng Hoàn chỉnh (`adas_app v1.0.0`)**: Bàn giao ứng dụng PySide6 desktop & nhúng độc lập với 5 luồng không trễ hàng đợi, ByteTrack thuần NumPy, giao diện Dark Automotive Desktop/Cockpit song ngữ (EN/VI), ghi hộp đen `SHA-256`, đóng gói 3 mục tiêu (`win-dml`, `win-rtx`, `jetson-bundle`) và kiểm thử CI tự động.

## 3. Hạn chế và hướng phát triển tương lai

1. **Đo đạc thực địa trên NVIDIA Jetson Orin Nano**: Triển khai gói `jetson-bundle` lên bo mạch Jetson Orin Nano (`JetPack 6`) lắp trên xe thử nghiệm để ghi nhận FPS thực tế từ camera MIPI CSI-2, đặc tính tản nhiệt và độ bền rung lắc.
2. **Thích nghi miền Thời tiết xấu & Ban đêm**: Mở rộng huấn luyện và hiệu chuẩn vượt khỏi điều kiện ban ngày của KITTI/BDD100K sang mưa lớn, chói đèn pha ban đêm và giao thông hỗn hợp mật độ xe máy cao tại Đông Nam Á.
3. **Lượng tử hóa INT8 (PTQ / QAT)**: Áp dụng hiệu chuẩn TensorRT `INT8` cho `YOLOv10s` và `Depth Anything V2` nhằm đẩy tốc độ Jetson Orin Nano vượt `45 FPS` trong khi vẫn giữ chặt tương đương số học (`Depth MAE <= 0.04 m`).
4. **Khảo sát người lái chính thức (UAT)**: Thực hiện đánh giá trải nghiệm người dùng (SUS / CSAT) có cấu trúc với tài xế có bằng lái trên đường thử hoặc buồng mô phỏng để tối ưu công thái học cảnh báo âm thanh-hình ảnh.

<!-- pagebreak -->

# VIII. Tài liệu Tham khảo (Chuẩn IEEE)

[1] International Organization for Standardization, *Intelligent transport systems — Forward vehicle collision warning systems — Performance requirements and test procedures*, ISO Standard 15623:2013, Geneva, Switzerland, 2013.

[2] International Organization for Standardization, *Intelligent transport systems — Lane departure warning systems — Performance requirements and test procedures*, ISO Standard 17361:2017, Geneva, Switzerland, 2017.

[3] H. Hirschmüller, "Stereo Processing by Semiglobal Matching and Mutual Information," *IEEE Transactions on Pattern Analysis and Machine Intelligence (TPAMI)*, vol. 30, no. 2, pp. 328–341, Feb. 2008.

[4] X. Pan, J. Shi, P. Luo, X. Wang, and X. Tang, "Spatial As Deep: Spatial CNN for Traffic Scene Understanding," in *Proc. AAAI Conference on Artificial Intelligence (AAAI)*, New Orleans, LA, USA, 2018, pp. 7276–7283.

[5] Z. Qin, H. Wang, and X. Li, "Ultra Fast Structure-Aware Deep Lane Detection," in *Proc. European Conference on Computer Vision (ECCV)*, Glasgow, UK, 2020, pp. 276–291.

[6] L. Tabelini, R. Berriel, T. M. Paixão, C. Badue, A. F. De Souza, and T. Oliveira-Santos, "Keep Your Eyes on the Lane: Real-Time Attention-Guided Lane Detection," in *Proc. IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)*, Nashville, TN, USA, 2021, pp. 294–302.

[7] D. Wu, M.-W. Liao, W.-T. Zhang, X.-G. Wang, X. Bai, W.-Q. Cheng, and W.-Y. Liu, "YOLOP: You Only Look Once for Panoptic Driving Perception," *Machine Intelligence Research*, vol. 19, no. 6, pp. 550–562, Dec. 2022.

[8] D. Vu, B. Ngo, and H. Phan, "HybridNets: End-to-End Perception Network," *arXiv preprint arXiv:2203.09035*, Mar. 2022.

[9] C. Han, Q. Zhao, S. Zhang, Y. Chen, Z. Zhang, and J. Yuan, "YOLOPv2: Better, Faster, Stronger for Panoptic Driving Perception," *arXiv preprint arXiv:2208.11434*, Aug. 2022.

[10] A. Wang, H. Chen, L. Liu, K. Chen, Z. Lin, J. Han, and G. Ding, "YOLOv10: Real-Time End-to-End Object Detection," in *Advances in Neural Information Processing Systems (NeurIPS)*, Vancouver, Canada, 2024.

[11] Z. Qin, P. Zhang, and X. Li, "Ultra Fast Deep Lane Detection with Hybrid Anchor Driven Ordinal Classification," *IEEE Transactions on Pattern Analysis and Machine Intelligence (TPAMI)*, vol. 46, no. 5, pp. 2555–2567, May 2024 (Early Access 2022).

[12] L. Yang, B. Kang, Z. Huang, Z. Zhao, X. Xu, J. Feng, and H. Zhao, "Depth Anything V2," in *Advances in Neural Information Processing Systems (NeurIPS)*, Vancouver, Canada, 2024.

[13] L. Piccinelli, Y.-H. Yang, C. Sakaridis, M. Segu, S. Li, L. Van Gool, and F. Yu, "UniDepth: Universal Monocular Metric Depth Estimation," in *Proc. IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)*, Seattle, WA, USA, 2024, pp. 10106–10116.

[14] M. Hu, W. Yin, C. Zhang, Z. Cai, X. Long, H. Chen, K. Wang, G. Yu, C. Shen, and S. Shen, "Metric3D v2: A Versatile Monocular Geometric Foundation Model for Zero-Shot Metric Depth and Surface Normal Estimation," *IEEE Transactions on Pattern Analysis and Machine Intelligence (TPAMI)*, vol. 46, no. 12, pp. 10579–10596, Dec. 2024.

[15] Y. Zhang et al., "ByteTrack: Multi-Object Tracking by Associating Every Detection Box," in *Proc. European Conference on Computer Vision (ECCV)*, Tel Aviv, Israel, 2022, pp. 1–21.

[16] N. Aharon, R. Orfaig, and B.-Z. Bobrovsky, "BoT-SORT: Robust Associations Multi-Pedestrian Tracking," *arXiv preprint arXiv:2206.14651*, Jun. 2022.

[17] T. Zheng, H. Fang, Y. Zhang, W. Tang, Z. Yang, H. Liu, and D. Cai, "RESA: Recurrent Feature-Shift Aggregator for Lane Detection," in *Proc. AAAI Conference on Artificial Intelligence (AAAI)*, Virtual, 2021, pp. 3547–3554.

[18] T. Zheng et al., "CLRNet: Cross Layer Refinement Network for Lane Detection," in *Proc. IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)*, New Orleans, LA, USA, 2022, pp. 856–865.

[19] M. Vajgl, P. Hurtik, and T. Nejezchleba, "Dist-YOLO: Fast Object Detection with Distance Estimation," *Applied Sciences*, vol. 12, no. 3, p. 1354, Jan. 2022.

[20] M. Z. Shahzad, M. A. Hanif, and M. Shafique, "DECADE: Towards Designing Efficient-yet-Accurate Distance Estimation Modules for Collision Avoidance in Mobile Advanced Driver Assistance Systems," in *Proc. IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS)*, Piscataway, NJ, USA: IEEE, 2024, pp. 334–340.

[21] F. Yu et al., "BDD100K: A Diverse Driving Dataset for Heterogeneous Multitask Learning," in *Proc. IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)*, Seattle, WA, USA, 2020, pp. 2636–2645.

[22] A. Geiger, P. Lenz, and R. Urtasun, "Are We Ready for Autonomous Driving? The KITTI Vision Benchmark Suite," in *Proc. IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*, Providence, RI, USA, 2012, pp. 3354–3361.

<!-- pagebreak -->

# IX. Phụ lục

## Phụ lục A: Sổ đăng ký thực nghiệm chính thức và Bằng chứng toàn vẹn mật mã (`SHA-256`)

Để bảo đảm tính tái lập tuyệt đối và liêm chính khoa học không giả lập xuyên suốt các cột mốc, mọi tệp trọng số lõi và lần chạy đánh giá chính thức đều được lưu vết kèm định danh và dấu vân tay `SHA-256`.

**Bảng A.1**: Sổ đăng ký các lần chạy thực nghiệm chính thức và bằng chứng toàn vẹn mật mã (`SHA-256`).

| Hiện vật / Lần chạy thực nghiệm | Định danh / Tên tệp | Kích thước / Phạm vi | Mã băm (`SHA-256` Prefix) / Kết quả |
| :--- | :--- | :---: | :--- |
| **Bộ phát hiện Phân hệ 1** | `yolov10s best.pt` (BDD100K 100 ep, 3 seeds) | `15.76 MB` | `ec10d544...` (`mAP50 = 53.52%`, `3-seed MOTA = 55.09 ± 0.87%`) |
| **Mô hình làn Phân hệ 2** | `culane_res18.pth` (`UFLDv2-R18`) | `787.03 MB` | `95661637...` (`4.70 ms` GPU thuần, `71.50%` phân tầng / `76.20%` `[Ref]`) |
| **Độ sâu mét Phân hệ 3** | `depth_anything_v2_metric_vkitti_vits.pth` | `94.63 MB` | `9203e538...` (`0.671 m` chuẩn 518px / `1.439 m` OOD không rò rỉ) |
| **Master Pipeline `v6.0` (21 chuỗi)** | `q2_scientific_benchmark_report.json` | `8,008` khung KITTI (`21` chuỗi) | `mean = 25.98 ms` (`38.50 FPS`), `P95 = 29.52 ms`, `VRAM = 1738.88 MB`, `98.73%` Adj. Supp. |
| **Ablation 9 biến thể & Replay `v5.4`** | `master_case_4_20261129T073527Z` | `834` khung KITTI (`9` biến thể) | `Proposed Full = 27.34 ms` cùng phiên, `-93.8%` jitter, `-69.5%` sai số Auto-FOE |
| **Bộ đối chứng 11 cổng** | `offline_replay_benchmark.py` | `834` khung hình KITTI | `UNIFIED MASTER ALL_PASS = True` (`H1–H5`, `G1–G6`, `SAFETY`) |
| **Video UI Replay (Mức 2)** | `render_ui_replay_video.py` | `834` frames (`Desktop` & `Cockpit`) | Video MP4 kết xuất PySide6 offscreen (`EN`, `--no-vl2`) |
| **CI & Kiểm thử tự động** | `.github/workflows/ci.yml` | `28` `pytest` + `audit_adas_rules.py` | `28/28 PASSED`, mã thoát kiểm toán `0` (`PASS`) |

## Phụ lục B: Lược đồ `FrameRecord Contract v1.0.0` & Cấu hình YAML 6 khối

Mọi khung hình xuất từ `PerceptionWorkerThread` đều tuân thủ hợp đồng JSON bất biến `FrameRecord v1.0.0` lưu trong hộp đen (`frames.jsonl`) và làm đầu vào cho `offline_replay_benchmark.py`:

```json
{
  "schema_version": "1.0.0",
  "run_id": "master_v60_21seq_benchmark",
  "seq_id": "0000",
  "frame_idx": 42,
  "timestamp_s": 4.20,
  "latency_ms": {
    "det": 3.46, "byt": 0.90, "dep": 6.90,
    "ttc": 0.76, "lan": 8.86, "fus": 5.27, "total_ai": 25.98
  },
  "tracks": [
    {
      "track_id": 7, "class_name": "car", "conf": 0.91,
      "bbox_xyxy": [540.2, 182.5, 688.4, 295.0],
      "distance_m": 16.42, "rel_velocity_mps": -2.15,
      "ttc_s": 7.64, "in_ego_lane": true, "fcw_level": "SAFE"
    }
  ],
  "lanes": {
    "l1_points": [], "l2_points": [], "vl2_active": false,
    "lateral_offset_m": 0.14, "ldw_state": "SAFE"
  },
  "safety": {
    "fcw_global": "SAFE", "ldw_global": "SAFE",
    "ego_stationary": false, "intersection_open": false
  }
}
```

Tệp cấu hình vận hành (`adas_config.yaml`) được tổ chức thành **6 khối nguyên tử**:

1. `input_source`: Đường dẫn camera/video/thư mục ảnh, FPS mục tiêu, chu kỳ tự kết nối lại và cờ GStreamer CSI.
2. `inference`: Thứ tự ưu tiên backend (`auto`, `tensorrt`, `cuda`, `directml`, `cpu`), đường dẫn mô hình và cờ `Warmup x10`.
3. `calibration`: Tiêu cự camera ($f_x, f_y$), chiều cao lắp đặt, góc ngẩng, `horizon_y`, `hood_y` và cờ `auto_foe_enabled`.
4. `safety`: Các ngưỡng khóa biên ISO 15623 (`fcw_ttc_critical_s`, `fcw_ttc_caution_s`) và ISO 17361 (`ldw_offset_thresh_m`, `ldw_persist_time_s`).
5. `hud`: Chế độ hiển thị (`Minimal`, `Standard`, `Debug`), ngôn ngữ (`en` / `vi`) và công tắc độc lập `[EGO]`, `[OUT]`, `L1/L2`, `VL2`, nhãn mục tiêu.
6. `recording_audio`: Tắt/mở âm thanh, cooldown, thư mục lưu hộp đen và cổng MJPEG không màn hình (`8080`).

## Phụ lục C: Ranh giới phạm vi và Ghi chú minh bạch

Tuân thủ nghiêm ngặt tính trung thực học thuật:
1. **Hai chế độ Độ phân giải & Hiệu chuẩn (`518 px` Độc lập vs. `154 x 518` Thời gian thực)**: Đánh giá độc lập ở độ phân giải chuẩn (`518 px` cạnh ngắn) đạt `MAE_Z = 0.671 m` (`15.04 ms`), trong khi đường ống tích hợp thời gian thực nén khung toàn cảnh KITTI về `154 x 518` (`6.90 ms` ORT-CUDA) kèm hiệu chuẩn Huber không rò rỉ dữ liệu (`Fit 5 VKITTI -> Test 16 Strict-OOD`), đạt `1.439 m` vùng gần (`1.5–15 m`) và `2.417 m` vùng FCW (`1.5–25 m`). Cả hai chế độ đều được báo cáo minh bạch tại Bảng 6.4.
2. **Nhật ký thực địa bo mạch Jetson Orin Nano**: Bộ công cụ triển khai Jetson (`setup_jetson.sh`, `jetson_max_perf.sh`, `kltn-adas.service`, GStreamer `nvarguscamerasrc` và `jetson-bundle`) đã hoàn thiện đầy đủ và VRAM đỉnh (`1738.88 MB`) nằm gọn trong bộ nhớ 8 GB dùng chung; đo đạc FPS thực địa trên xe gắn bo mạch Jetson thực tế sẽ tiến hành ở giai đoạn kiểm thử ngoài hiện trường.
3. **Phạm vi UAT người lái**: Mức độ sẵn sàng hệ thống được xác thực qua 12 Cổng nghiệm thu kỹ thuật (`Bảng 5.3`), 11 cổng động học/an toàn (`Bảng 6.7`) và bộ kiểm thử `pytest`; khảo sát trải nghiệm tài xế (SUS/CSAT) thuộc phạm vi sau đồ án.

## Phụ lục D: Hướng dẫn Tái lập và Biên dịch

Toàn bộ các bước kiểm chứng, kiểm thử và đóng gói có thể tái lập trực tiếp từ thư mục gốc `/KLTN-ADAS/`:

```powershell
# 1. Cài đặt thư viện phát triển/kiểm thử gọn nhẹ
pip install -r requirements.txt

# 2. Chạy kiểm toán liêm chính khoa học tĩnh (bắt buộc mã thoát 0 — PASS)
python scripts/audit_adas_rules.py

# 3. Chạy toàn bộ bộ kiểm thử đơn vị & tích hợp tự động
python -m pytest adas_app/tests/ -v

# 4. Chạy bộ đối chứng vi sai & động học 11 cổng trên replay Pipeline_test_v5.4
python scripts/offline_replay_benchmark.py

# 5. Đóng gói các bản phát hành đa nền tảng (Windows DirectML, Windows RTX, Jetson)
python adas_app/deploy/package_release.py --target win-dml
python adas_app/deploy/package_release.py --target win-rtx
python adas_app/deploy/package_release.py --target jetson-bundle
```
