# Đánh giá phản biện (peer review): Decoupled Synergistic Monocular ADAS Framework

*Bài đánh giá theo góc nhìn phản biện tạp chí Q1–Q4. Một số điểm dựa trên trí nhớ về tài liệu gốc (số liệu baseline, Virtual KITTI, số F1 của UFLDv2...) cần được tự xác minh lại trước khi sửa bài.*

## 1. Kết luận nhanh

| Mức tạp chí | Khả năng | Nhận xét |
| --- | --- | --- |
| Q1 (IEEE T-ITS, T-IV, Pattern Recognition, TR-C...) | Desk reject / Reject | Đóng góp khoa học yếu, đánh giá chưa chặt, thiếu ablation |
| Q2 | Reject hoặc Major revision nặng | Cần làm lại phần đánh giá |
| Q3–Q4 / tạp chí kỹ thuật ứng dụng | Major revision, có thể đạt | Sau khi sửa mâu thuẫn số liệu và bổ sung thực nghiệm |

Bài giống một **báo cáo kỹ thuật tích hợp hệ thống (system report)** hơn là một bài nghiên cứu có giả thuyết khoa học. Xếp hạng Q của từng tạp chí thay đổi theo năm và theo ngành, nên kiểm tra lại trên JCR/Scopus.

## 2. Phần đạt tiêu chuẩn

- Bài toán thực tế, động cơ rõ (camera-only ADAS, ràng buộc 35 ms / 2 GB).
- Báo cáo benchmark runtime khá đầy đủ: mean, P95, VRAM, phần cứng nêu rõ, có phân biệt `[Ref]` và `[Measured]`.
- Cơ chế Parity Gate / Speed Gate có giá trị kỹ thuật. Việc giữ UFLDv2 ở PyTorch vì ORT chậm hơn là quyết định dựa trên dữ liệu.
- Có đối chiếu độ sâu với LiDAR 64 tia và có mục Failure Analysis, Limitations (mục 6.2) khá trung thực.
- Công thức Auto-FOE (radial flow) đúng. Công thức clothoid hợp lý ở xấp xỉ góc nhỏ.

## 3. Phần chưa đạt (lỗi nghiêm trọng, reviewer khó tính sẽ bắt)

### 3.1. Hiệu chỉnh độ sâu và đánh giá trên cùng một tập (rò rỉ dữ liệu)

- OLS được fit trên 4,294 cặp, rồi MAE 0.671 m cũng báo trên chính 4,294 cặp đó. Không có train/test split theo sequence.
- α = 0.9978 và β = 0.059 gần như phép đồng nhất. Phép biến đổi này không thể giải thích việc AbsRel giảm từ 18.18% xuống 2.35%. Hoặc hai con số đo trên hai tập khác nhau (dense pixel và object median), hoặc phần "calibration" không phải nguồn cải thiện. Bài phải giải thích rõ.
- AbsRel 2.35% ở mức object trên KITTI tốt hơn đáng kể so với các SOTA (khoảng 4–6% trên dense depth). Điều này cần làm rõ trước khi tin.
- **Nghi vấn trùng miền dữ liệu:** theo trí nhớ, Virtual KITTI (dữ liệu fine-tune của DA-V2 Metric) được dựng từ các sequence KITTI Tracking 0001, 0002, 0006, 0018, 0020. Bài lại test trên seq 0001 và 0002. Cần kiểm tra điểm này. Nếu đúng, kết quả bị thiên lệch.
- 4,294 cặp là các quan sát tự tương quan (cùng vật thể qua nhiều frame), nên cỡ mẫu hiệu dụng nhỏ hơn nhiều.

### 3.2. Đánh giá tracking không có ý nghĩa

- MOTA 3.41%, HOTA 1.02% là số vô nghĩa vì lệch lớp (BDD 10 lớp, KITTI 2 lớp). Cách đúng là ánh xạ lớp hoặc lọc lớp rồi đánh giá bằng TrackEval.
- Bảng 2 cho thấy **YOLOv10n tốt hơn YOLOv10s ở MOTA, IDF1, HOTA và latency**, chỉ thua ở ID\_Sw. Lựa chọn YOLOv10s không được dữ liệu của chính bài ủng hộ.
- ID\_Sw 73/74/75 và MOTA 3.41/2.86/1.41 chỉ từ một lần chạy, không có phương sai, nên không kết luận "outperform" được. Hình 3 còn cắt trục y (70–76) làm phóng đại khác biệt.

### 3.3. Không có ground truth cho phần cốt lõi (lane, LDW, FCW, VO)

- KITTI Tracking không có nhãn làn đường, nên lane và LDW chỉ đánh giá định tính. Con số "giảm 71.4% jitter" không có bảng hay hình chứng minh.
- Không đánh giá ego-speed và yaw-rate với OXTS (KITTI có sẵn), trong khi đây là tuyên bố "không cần CAN-bus".
- FCW chỉ báo "0 false critical" mà không có recall, tức không biết hệ thống có cảnh báo đúng khi cần hay không.
- **Tuyên bố "compliant với ISO 15623/17361" là quá mức.** Hai chuẩn này yêu cầu quy trình thử nghiệm trên đường kín. Bài chỉ dùng ngưỡng TTC/offset.
- Các "11 gates" do tác giả tự đặt, tự chọn ngưỡng, thử trên đúng 834 frame đã dùng để phát triển, và có gate gắn với một frame cụ thể (f242). Một số gate hiển nhiên pass theo thiết kế: "0.000 px drift khi đứng yên" là do logic khóa khi v=0, không phải kết quả thực nghiệm.
- Chỉ dùng 3 trong 21 sequence KITTI, không có tập held-out. Cụm "100% of 834 frames" gây hiểu nhầm vì đó là 100% của tập con tự chọn.
- Không có ablation cho chính các đóng góp (Clothoid, phase machine, VL2, Auto-FOE). Mục 6.2 thừa nhận CASE 1–3 không được chạy lại.

### 3.4. Tính mới và so sánh

- Bài ghép các mô hình có sẵn (YOLOv10, ByteTrack, UFLDv2, DA-V2). Luận điểm "tách rời tốt hơn multi-task vì negative gradient transfer" không được kiểm chứng bằng thực nghiệm đối chứng cùng điều kiện.
- Bảng 8 so sánh số `[Ref]` từ phần cứng và điều kiện khác với số đo trên T4. Dòng "Modular w/ UniDepth ≈ 69 ms, 4.70 GB" có vẻ là ước lượng ghép, không phải đo. Cũng không có so sánh về độ chính xác TTC giữa các hệ thống.
- Tuyên bố "edge" nhưng đo trên Tesla T4 (datacenter), chưa chạy Jetson. Các tác giả đã tự nhận điểm này.

## 4. Mâu thuẫn số liệu nội bộ (cần sửa trước khi nộp)

| Vị trí | Vấn đề |
| --- | --- |
| Bảng 6 | Tổng các stage = 3.458+1.246+6.786+1.033+8.741+6.369 = **27.63 ms**, trong khi tổng ghi **27.24 ms**, không giải thích |
| Lane latency | 4.70 ms (mục 5.2, Bảng 3) vs 6.78 ms (Bảng 5) vs 8.74 ms (Bảng 6). Con số 4.70 ms của "Measured" **trùng đúng** với số `[Ref]` |
| Detector / Depth | 9.31 / 11.36 / 5.04 / 3.46 ms (YOLO); 15.04 / 23.15 / 10.12 / 6.79 ms (Depth), chưa giải thích khác biệt điều kiện đo |
| Hình 8 | Overlay ghi **AI E2E 54.9 ms và 75.8 ms (13.2 FPS), Fus 30.57 ms**, mâu thuẫn trực tiếp với 27.24 ms |
| Bảng 1 vs 2 | Track FPS của YOLOv10s: 80.8 vs 81.8 |
| Số gate | "11 gates" (abstract) vs "12 acceptance gates" (6.2) vs H1–H5 + G1–G6 + SAFETY (Bảng 7, đếm ra nhiều hơn) |
| Bảng 3 | "Overall F1 71.50–76.20%" trộn số đo với số công bố. Cột Cross "42 (35f)" cho thấy tập validation rất nhỏ, không so sánh trực tiếp với số CULane chính thức được. No Line = 58.91 cao hơn cả CLRNet là bất thường |
| Bảng 1 | YOLOv10s và YOLO11s trùng Precision 74.02 và mAP50-95 30.22, cần kiểm tra có nhầm số không |
| VRAM depth | 86.9 MB cho ViT-S 24.8M tham số có vẻ quá thấp (riêng trọng số FP16 đã khoảng 50 MB). Cần nói rõ có tính CUDA context hay không |
| TTC | MAE\_vz = 0.30 m/s nhưng MAE\_TTC = 0.05 s, cần nêu rõ tập đánh giá. Công thức looming TTC = A/(dA/dt) thiếu hệ số 2 nếu A là diện tích (vì A ∝ 1/Z² nên TTC = 2A/Ȧ) |
| Chọn estimator | Theil-Sen tốt nhất (0.21) nhưng pipeline dùng Kalman, không giải thích |
| Bảng 3 `[Ref]` | Nên kiểm tra lại số F1 của UFLDv2-R18 và RESA-R34 với bài gốc (theo trí nhớ UFLDv2-R18 khoảng 75.0), cùng thời gian chạy của CLRNet-R18 (bài gốc báo nhanh hơn nhiều so với 25 ms) |

## 5. Phần hình thức và tài liệu tham khảo

- Thiếu tên tác giả (chỉ có "Consortium"), thiếu mục Data/Code Availability, Funding, Conflict of Interest, và khai báo sử dụng AI (hầu hết tạp chí hiện nay yêu cầu).
- Tài liệu \[12\] Dist-YOLO bị trống tên tác giả. \[24\] DECADE ("Y. Chen and others") không xác minh được. Nếu không tồn tại thì đó là tài liệu "ảo", lỗi rất nghiêm trọng.
- Thiếu các nhóm tài liệu liên quan: monocular 3D detection, BEV, ZoeDepth/Depth Pro, OC-SORT/StrongSORT, TTC từ optical flow, monocular VO với phục hồi tỉ lệ, openpilot/các hệ thống camera-only thương mại.
- Bảng 7 bị cắt cột cuối. Hình 3 bị chồng nhãn.
- Mục 4.6 còn dấu `**...**` của Markdown nằm trong văn bản LaTeX.

## 6. Dấu hiệu "văn phong AI" (nếu đánh giá khó tính)

Không thể khẳng định chắc chắn, đây chỉ là dấu hiệu văn phong. Bằng chứng mạnh nhất là các dấu `**` Markdown sót lại, tài liệu tham khảo không xác minh được, và phong cách "log kỹ thuật" dán vào bài.

1. **Tiêu đề và abstract:** tiêu đề rất dài với chuỗi danh từ ghép ("Decoupled Synergistic Monocular Vision Framework…"). Abstract dồn hàng chục con số (6 chữ số thập phân, phiên bản v3/v5.4/v5.1, "immutable data contract"). Thuật ngữ như "synergistic", "kinodynamic", "zero-queue-lag" dùng nhiều và lỏng.
2. **Mục 1:** liệt kê "4 bottleneck" và 4 contributions, mỗi mục có tiêu đề in đậm, câu rất dài chứa nhiều số liệu.
3. **Mục 2 (Related Work):** liệt kê model kèm thông số (params, VRAM, ms), thiếu tổng hợp phê phán và thiếu khoảng trống nghiên cứu.
4. **Mục 4:** các cụm tiêu đề in đậm, từ ngữ như "cleanly", "deliberately", "persistent", mô tả mang tính quảng bá.
5. **Mục 5:** các từ nối mẫu "Notably", "Conversely", "Meanwhile", "substantially outperform". Câu kiểu "the automated Speed Gate detected…" nhân cách hóa hệ thống.
6. **Mục 6.2:** "In accordance with transparent reporting practices, three scope boundaries are noted", một câu rất đặc trưng văn phong LLM.
7. **Dấu vết kỹ thuật phần mềm:** run id `master case 4 20261129T073527Z`, `CASE_4`, "5-file SHA-256 Blackbox", "Qt6 HUD", "Win x64 & Jetson Pack". Đây là nội dung của release note, không phải của bài báo.
8. **Giọng điệu:** toàn bài tích cực (pass, 0 lỗi, 100%), thiếu sự thận trọng và hoài nghi mà văn phong học thuật thật thường có.

## 7. Nên chỉnh sửa những phần nào

Mục tiêu là bài **thực sự tốt hơn và do chính tác giả viết lại**, không chỉ "né dấu hiệu". Nếu có dùng AI hỗ trợ, hãy khai báo theo chính sách của tạp chí.

| Phần | Cần làm |
| --- | --- |
| Tiêu đề | Rút ngắn còn khoảng 12–15 từ, bỏ "synergistic", bỏ số phiên bản |
| Abstract | Còn khoảng 150–200 từ: bối cảnh → khoảng trống → phương pháp → 3–4 số liệu chính → hạn chế. Bỏ tên phiên bản, run id |
| Mục 1 | Viết dạng đoạn văn thay vì 4 bullet đậm. Nêu **một** giả thuyết khoa học rõ ràng. Rút contributions còn 3 ý, bỏ số liệu khỏi đó |
| Mục 2 | Viết lại theo chủ đề với phân tích so sánh và chỉ ra khoảng trống. Bổ sung tài liệu còn thiếu. Xác minh toàn bộ tài liệu tham khảo, sửa \[12\], xóa hoặc thay \[24\] nếu không tồn tại |
| Mục 4 | Bỏ thuật ngữ quảng bá. Định nghĩa đủ các ký hiệu (γ, v\_min, f\_ref). Sửa công thức looming. Mô tả "Adaptive Kalman" cho cụ thể. Chuyển chi tiết phần mềm (Qt6, SHA-256, threads) sang phụ lục hoặc bỏ |
| Mục 5 | Chuyển quy trình sang tách tập calibration/test theo sequence. Đánh giá lại MOT đúng chuẩn. Thêm ablation cho các module chính. Thêm đánh giá VO với OXTS. Thêm đánh giá lane trên tập có nhãn. Làm rõ định nghĩa đo latency và thống nhất số liệu giữa các bảng |
| Mục 5.6 / Bảng 8 | Chỉ so sánh số đo cùng phần cứng, hoặc ghi rõ đây là số công bố không so sánh trực tiếp được |
| Mục 6–7 | Viết lại thẳng thắn hơn về hạn chế (gate tự đặt, chưa có Jetson, tập nhỏ). Thay "compliant với ISO" bằng "dùng ngưỡng lấy cảm hứng từ ISO" |
| Hình thức | Xóa `**`, sửa bảng bị cắt, sửa Hình 3, thêm tên tác giả, Code/Data Availability, khai báo AI |

## 8. Lộ trình nâng cấp lên Q2–Q3

1. Tách calibration/test và kiểm tra trùng miền với Virtual KITTI.
2. Mở rộng thực nghiệm sang toàn bộ 21 sequence KITTI, thêm ít nhất một tập khác (nuScenes, BDD100K video, hoặc dữ liệu giao thông Việt Nam có nhiều xe máy, vốn là điểm khác biệt thực sự của nhóm).
3. Làm ablation và baseline multi-task cùng điều kiện để chứng minh luận điểm "decoupled".
4. Chạy thật trên Jetson Orin Nano.
5. Viết lại bài theo hướng "một câu hỏi nghiên cứu + bằng chứng", không theo hướng "báo cáo toàn bộ hệ thống".
