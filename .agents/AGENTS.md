# WORKSPACE AGENT RULES (KLTN-ADAS)

## 1. CẤM TUYỆT ĐỐI TẠO SỐ LIỆU GIẢ & SỐ LIỆU GÁN CỨNG (ZERO MOCK / HARDCODED METRICS RULE - QUY TẮC TỐI THƯỢNG SỐ 1)
- **Bản chất nguyên tắc**: Tính liêm chính khoa học là giá trị sống còn của Đề tài Khóa luận Tốt nghiệp. Mọi hành vi tạo số liệu giả, số liệu gán cứng (hardcoded) hay đóng giả quá trình thực nghiệm đều bị nghiêm cấm vô điều kiện trên toàn bộ workspace.
- **Cấm Tuyệt Đối Gán Cứng Số Liệu Đo Đạc**:
  + Tuyệt đối CẤM gán cứng (hardcode) các từ điển Python (`dict`), mảng numpy, danh sách đối tượng hay DataFrame chứa các chỉ số đo đạc hiệu năng (như F1-score, Precision, Recall, Accuracy, GPU Latency ms, FPS, Peak VRAM, Jitter, Line IoU, MAE, RMSE...) trong các script hoặc notebook thực thi mà không có quá trình chạy thực tế qua mô hình và dữ liệu.
  + Tuyệt đối CẤM hành vi đóng giả thực thi: Không được viết code chỉ in ra một bảng số liệu đẹp mắt đã được gán sẵn trong khi GPU/CPU không hề thực thi quá trình suy luận tương ứng.
- **Tất Cả Số Liệu Thực Nghiệm Phải Đo Đếm Thực Tế 100%**:
  + Mọi số liệu thực nghiệm báo cáo trong các bảng kết quả (`.csv`, `.json`, logs) BẮT BỘC phải được tính toán và đo đạc trực tiếp từ phần cứng thực tế:
    * Đo thời gian suy luận GPU thuần bằng `torch.cuda.Event` hoặc `torch.cuda.synchronize()` qua từng frame thực tế.
    * Đo bộ nhớ GPU thực tế bằng `torch.cuda.max_memory_allocated() / (1024**2)`.
    * Đo độ chính xác (F1, IoU, Precision, Recall) bằng cách chạy forward pass tensor ảnh thật qua checkpoint mô hình thật và so sánh trực tiếp với nhãn Ground Truth (`.lines.txt`, BBox labels).
- **Quy Chuẩn Xuất Log Trong Các Cell Code (Strict Dynamic Console Logging & Zero Fake Success)**:
  + Trong các cell code, CHỈ ĐƯỢC PHÉP in ra các kết quả đo đếm và trích xuất trực tiếp bằng thực nghiệm từ các đối tượng / tensor đang chạy thực tế trên máy.
  + Tuyệt đối CẤM in các giá trị hardcoded: Không được in các chuỗi văn bản gán tĩnh mô tả kích thước tensor, số lượng điểm hoặc số đo hiệu năng mà không truy vấn trực tiếp từ thuộc tính của biến thực tế (ví dụ: cấm in chuỗi cố định `[200, 72, 4] = 57,600` mà phải đọc từ `loc_row.shape` và `loc_row.numel()`).
  + Tuyệt đối CẤM ngụy tạo thông báo thành công: Nghiêm cấm việc in thông báo "thành công" hoặc lưu tệp kiểm chứng khi kết quả giải mã là rỗng, danh sách tọa độ có 0 điểm hoặc thuật toán không phát hiện được đối tượng. Mọi trường hợp không sinh ra kết quả thực tế hợp lệ BẮT BỘC phải kích hoạt cơ chế báo lỗi Fail Fast (`RuntimeError`, `ValueError`) để dừng chương trình minh bạch.
- **Phân Định Minh Bạch: "Số Liệu Thực Nghiệm Chạy Máy" vs "Số Liệu Tham Chiếu Bài Báo Gốc"**:
  + Đối với các mô hình baseline mà nhóm KHÔNG có checkpoint hoặc không đủ điều kiện chạy lại (ví dụ CLRNet, RESA, SCNN, LaneATT...):
    * BẮT BỘC phải ghi rõ nguồn gốc là: `Tham chiếu từ bài báo gốc (Official Paper Reference - [Tác giả et al., Năm])`.
    * Phải tách biệt hoàn toàn thành một bảng lý thuyết riêng hoặc ghi chú nguồn rõ ràng. TUYỆT ĐỐI CẤM gộp chung vào bảng kết quả chạy máy để làm cho người đọc lầm tưởng là do nhóm tự đo đạc trên GPU.
- **Cơ Chế Báo Lỗi Trung Thực (Fail Fast & Honesty)**:
  + Khi thiếu checkpoint hoặc thiếu dataset: Agent BẮT BỘC phải dừng chương trình và báo lỗi rõ ràng (`FileNotFoundError`, `ValueError`), hoặc thừa nhận trung thực với người dùng rằng chưa có mô hình để chạy. TUYỆT ĐỐI CẤM âm thầm sinh số liệu giả để "chữa cháy" hoặc tạo cảm giác hoàn thành giả tạo.

## 2. PERSISTENCE OF INDIVIDUAL PLANS & WALKTHROUGHS
- Mỗi nhiệm vụ phải lưu một file `implementation_plan_<ten_nhiem_vu>.md` riêng trong `e:\KLTN-ADAS\implementation_plans\`.
- Mỗi nhiệm vụ phải lưu một file `walkthrough_<ten_nhiem_vu>.md` riêng tương ứng trong `e:\KLTN-ADAS\implementation_plans\`.
- Không ghi đè chung một file duy nhất để duy trì lịch sử từng công việc.

## 3. STRICT BASELINE FOCUS
- Tuyệt đối tuân thủ hướng phát triển Baseline gốc trong `Phân chia/` (`Triết`, `Quân`, `Khang`).
- Không thêm các thư viện hay mô hình cải tiến Multitask SOTA trừ khi có chỉ đạo trực tiếp từ người dùng.

## 4. STRICT FACTUAL VERIFICATION & NO GUESSING
- Tuyệt đối KHÔNG trả lời phỏng đoán, suy diễn chủ quan, hoặc phóng đại sai sự thật.
- Khi người dùng yêu cầu rà soát/kiểm tra thư mục hoặc tệp tin, Agent BẮT BỘC phải trực tiếp kiểm tra tỉ mỉ thực tế, đọc kỹ nội dung để hiểu chính xác bản chất trước khi đưa ra nhận định.
- Mọi câu trả lời và giải pháp đưa ra phải dựa trên bằng chứng kỹ thuật thực tế 100%, không suy đoán cảm tính.

## 5. STRICT SCOPE & DELIVERABLES INTEGRITY (BẢO TOÀN SCOPE DỮ LIỆU & TIÊU CHUẨN BÀN GIAO)
Agent BẮT BỘC phải tuân thủ 100% các ràng buộc phạm vi dữ liệu và tiêu chuẩn nghiệm thu (Definition of Done - DoD) trong `Tiến độ.txt`, Đề cương và Slide bảo vệ:

### 5.1. Cấm Tự Ý Cắt Giảm Scope Dữ Liệu (Zero Ad-hoc Heuristic Slicing)
- Tuyệt đối CẤM chèn các lệnh cắt xén danh sách khung hình heuristic như `[:100]`, `[:150]`, `[:50]`.
- Mọi chuỗi video kiểm thử (Tracking / Replay) BẮT BỘC phải chạy trên **100% khung hình thực tế** của toàn bộ các chuỗi video được giao:
  + Dữ liệu KITTI Tracking: Duyệt trọn vẹn cả 3 sequence (Tổng 834 frames: `0000` = 154f, `0001` = 447f, `0002` = 233f).
  + Dữ liệu CULane (Quân): Đánh giá đầy đủ trên toàn bộ split được phân công (đủ 9 kịch bản: normal, crowded, night, no line, shadow, arrow, dazzle light, curve, crossroad).
  + Dữ liệu KITTI Depth / CARLA / CCD (Khang): Duyệt toàn vẹn chuỗi thời gian, không ngắt quãng cự ly.
- **Cơ chế DRY_RUN**:
  + Khi `DRY_RUN = True`: Chỉ dùng dữ liệu giả lập (Mock data) ngắn (3-5 frames) nhằm mục đích kiểm tra thông suốt cú pháp toàn bộ pipeline trong 30 giây mà không cần dataset.
  + Khi `DRY_RUN = False`: Tự động nạp và duyệt **100% dữ liệu thực tế**, bảo đảm tính toàn vẹn temporal của bám vết và hồi quy động học.

### 5.2. Tuân Thủ Đề Cương Nghiên Cứu & Cam Kết Học Thuật (Slide Review 1)
- **Nhánh Triết (Detection & Tracking - `TR-07..TR-12`)**:
  + `TR-07`: Chạy ByteTrack trên cả 3 chuỗi KITTI (834 frames). Xuất file quỹ đạo `trajectories_*.jsonl`, `tracking_summary.json` và tệp nhật ký đánh giá chi tiết `raw_tracking_evaluation.log`.
  + `TR-08`: Bảng Pareto 24 cột đầy đủ (HOTA, MOTA, IDF1, ID Switches, FPS, Latency, Peak VRAM, Best Epoch, Val Box Loss) + biểu đồ `pareto_tradeoff.png`.
  + `TR-09`: Xác thực Top-2 models x Multi-seed (17, 29, 43). Nếu thiếu quota GPU Kaggle (30h/w), bắt buộc xuất văn bản giải trình kỹ thuật `compute_limited_memo_tr09.md`.
  + `TR-10`: **Ablation Study bắt buộc là bài toán ByteTrack** (`track_low_thresh`: 0.1 vs 0.2 vs 0.3) đo sự đánh đổi giữa `ID Switches` và `False Positive Tracks`. Phân loại Failure Gallery theo **3 nhóm kịch bản thực tế**: Che khuất (Occlusion), Ban đêm chói đèn (Night glare), Vật thể nhỏ ở xa (Small distant objects) kèm `failure_analysis_report.md`. CẤM đánh tráo sang detector confidence threshold.
  + `TR-11`: Full pipeline replay trên **toàn bộ 3 video KITTI (834 frames)**, render MP4 có visual banner chi tiết, xuất trọn bộ hợp đồng bất biến v1.0, đo đạc và cập nhật Peak VRAM thực tế trên GPU (không để `null`).
  + `TR-12`: Gói nén bàn giao `artifacts_triet_independent_pipeline.zip` BẮT BỘC chứa đầy đủ các file quỹ đạo TR-07 (`trajectories_*.jsonl`), tracking summaries, raw logs, ablation csv, failure gallery, training plots và file mã băm niêm phong `SHA256SUMS.txt`.
- **Nhánh Quân (Lane Detection & LDW - `QU-07..QU-14`)**:
  + `QU-07`, `QU-08`: Screening RESA và CLRNet theo official config, khóa 1 seed. Đo Overall F1 + 9 scenario F1, latency, VRAM.
  + `QU-09`: Lập Pareto table F1-robustness-latency-VRAM, chọn top-2 candidates, phân tích ảnh hưởng đến ego-path downstream.
  + `QU-10`: Xác thực top-2 candidates bằng 3 seeds; báo cáo Mean/Std và raw official evaluator output; tuyệt đối không tune trên official test split.
  + `QU-11`: Ablation study bóc tách thành phần (Baseline vs Proposed) trên cùng split/evaluator scope.
  + `QU-12`: Chạy lane candidate với frozen YOLOv10s/ByteTrack/depth/TTC trên Integration val; xuất warning artifacts hợp lệ, đo runtime/VRAM.
  + `QU-14`: Đóng gói bàn giao toàn diện, failure gallery 9 scenarios, clean rerun và đồng bộ group freeze.
- **Nhánh Khang (Metric Depth & TTC Engine - `KH-07..KH-13`)**:
  + `KH-07`: Khóa timebase giao thức TTC (official timestamp hoặc nominal `dt_s`), trích xuất distance trajectories theo `track_id`. Xử lý dropped frames, ID switches, non-closing objects (`TTC = null` kèm reason code chuẩn hóa).
  + `KH-08`: Ma trận thực nghiệm 3 depth models x 4 TTC methods (Finite Difference, Linear Regression, Theil-Sen, Kalman CV) trên locked timebase -> 12 combinations với đầy đủ MAE/RMSE và runtime.
  + `KH-09`: Khóa định nghĩa dangerous-event theo tiêu chuẩn ISO 15623 / TTC threshold có nguồn trích dẫn; bootstrap CI và sensitivity analysis trên val; không tune ngưỡng trên test.
  + `KH-10`: Bóc tách Oracle distance/TTC upper-bound vs Predicted mode; TUYỆT ĐỐI không dùng Ground Truth trong predicted mode.
  + `KH-11`: Stress-test chất lượng rủi ro trên CCD dataset và CARLA oracle/predicted protocol; CCD không được claim metric-depth GT.
  + `KH-12`: Full pipeline replay với frozen UFLD/YOLOv10s/ByteTrack trên Integration val; xuất đầy đủ depth/TTC traces, JSONL/CSV/video, đo runtime/VRAM.
  + `KH-13`: Báo cáo error propagation, 95% CI, failure cases, reproducibility package bàn giao hoàn chỉnh.

### 5.3. Toàn Vẹn Handoff Downstream Giữa Các Thành Viên
- Mọi gói nén bàn giao (`artifacts_*.zip`) phải đảm bảo tính tự túc (self-contained): Thành viên nhận gói (downstream member) có thể giải nén và sử dụng ngay lập tức các tệp kết quả (quỹ đạo jsonl, ma trận depth, tọa độ lane) để chạy Replay mà không cần phải chạy lại các bước tiền xử lý hay training.
- Luôn niêm phong tính toàn vẹn bằng bảng băm `SHA256SUMS.txt`.

### 5.4. Quy Định Bắt Buộc Về Tệp Chứng Thực Tái Lập `run_manifest.json` (Zero Missing Manifest Rule)
- **Bắt buộc hiện diện**: Tệp `run_manifest.json` là deliverable bắt buộc phải được sinh ra và đóng gói trong mọi gói bàn giao (`TR-12`, `KH-13`, `QU-14`).
- **Tuân thủ Hợp đồng Dữ liệu Chuẩn**: Bắt buộc tuân thủ 100% schema `RunManifest` và `ExperimentContext` trong `src/adas_baselines/contracts.py` (Contract v1.0.0):
  1. `run_id`: Định danh duy nhất phiên chạy (`<track>-<model>-<dataset>-<timestamp>`).
  2. `created_at`: Thời gian chuẩn ISO 8601 UTC (`%Y-%m-%dT%H:%M:%SZ`).
  3. `adapter`: Tên adapter thực thi (`ultralytics-bytetrack`, `depth-anything-v2-theilsen-ttc`, `master-integrated-pipeline`).
  4. `source`: Nguồn dữ liệu kiểm thử.
  5. `contract_version`: Bắt buộc là `"1.0.0"`.
  6. `experiment`: Đủ 16 trường siêu dữ liệu tái lập (`model_name`, `model_variant`, `paper_reference`, `git_revision`, `seed`, `config_sha256`, `dataset`, `split`, `hardware`, `environment`, `dependency_snapshot`, `image_width`, `image_height`, `preprocessing`, `started_at`, `finished_at`).
  7. `artifacts` & `file_hashes`: Tự động tính toán và nhúng trực tiếp bảng băm SHA-256 của từng file deliverable thành phần trước khi nén zip.
  8. `metadata`: Chứa các chỉ số đo đạc thực tế (`peak_vram_mb`, `mean_fps`, `total_frames`, `dod_status`).
- **Cấm Liệt Kê Ảo**: Tuyệt đối CẤM đưa `run_manifest.json` vào danh sách `deliverables` đóng gói mà không có đoạn code thực sự khởi tạo và `json.dump(...)` ra đĩa trước đó (gây lỗi cảnh báo `⚠️ Thiếu file`).
- **Niêm Phong Toàn Diện**: `run_manifest.json` bắt buộc phải được nén vào `artifacts_*.zip` và được niêm phong trong `SHA256SUMS.txt`.

### 5.5. Quy Định Tập Trung Hóa Không Gian Làm Việc (Centralized Workspace Layout Rule)
- **Tập trung một mối duy nhất**: Toàn bộ dữ liệu staging đệm (symlinks ảnh, nhãn `.txt` sau khi convert từ JSON), file cấu hình YAML (`bdd100k.yaml`), tệp nhật ký và kết quả thực nghiệm (`runs/detect/...`) BẮT BỘC phải được tổ chức tập trung bên trong thư mục làm việc chính (`WORKSPACE`, ví dụ: `/kaggle/working/KLTN_Detection` cho Triết, `KLTN_Lane` cho Quân, `KLTN_Depth` cho Khang).
- **Cấm Lưu Phân Tán**: Tuyệt đối CẤM lưu dữ liệu staging hay file YAML vương vãi trực tiếp ngoài gốc `/kaggle/working/` (ví dụ: cấm dùng `/kaggle/working/bdd100k_yolo` hoặc `/kaggle/working/bdd100k.yaml`).
- **Cấu trúc Thư mục Chuẩn mực cho Nhánh Triết**:
  + Thư mục gốc dự án: `WORKSPACE = "/kaggle/working/KLTN_Detection"`
  + Thư mục dữ liệu staging: `YOLO_DATA_DIR = Path(WORKSPACE) / "data" / "bdd100k_yolo"`
  + Thư mục file cấu hình: `YAML_PATH = Path(WORKSPACE) / "bdd100k.yaml"` (hoặc `bdd100k_val.yaml`, `bdd100k_finetune.yaml`)
  + Thư mục kết quả & checkpoint: `RUN_DIR = Path(WORKSPACE) / "runs" / "detect" / <run_name>`
- **Bảo Vệ Tính Toàn Vẹn Khi Đóng Gói**: Khi nén artifacts bàn giao (`zip`), chỉ nén đúng thư mục kết quả (`runs/detect/<run_name>`) hoặc các deliverables đã quy định, loại trừ thư mục `data/` để không làm phình dung lượng gói nén quá giới hạn Kaggle (20GB).

### 5.6. Lộ Trình Chuẩn Hóa Dataset BDD100K 10 Lớp (BDD100K 10-Class Dataset Roadmap)
- **Bối Cảnh Lịch Sử & Bản Chất Kỹ Thuật**:
  + Bộ nhãn BDD100K cũ trong `01_TRIET_KAGGLE` (`kltn-adas-merged-data`) bị sót quy tắc ánh xạ bí danh (`BDD100K_CATEGORY_ALIASES`), dẫn đến việc 755.927 nhãn bị drop và 3 lớp quan trọng (`pedestrian`, `motorcycle`, `bicycle`) bị mang giá trị 0 instance trong toàn bộ tập train/val.
  + Nhãn gốc đã được tải chính thức từ Berkeley DeepDrive tại `e:\KLTN_ADAS_LABEL_BDD100K\bdd100k_labels.zip` và đã được chuyển đổi hoàn chỉnh 100% ra đầy đủ 10 lớp tại `e:\KLTN_ADAS_LABEL_BDD100K\labels\` (gói nén `bdd100k_labels_10classes.zip`, 65.26 MB gồm đủ 91.405 pedestrians, 7.225 bicycles, 3.002 motorcycles).
- **Lộ Trình Thực Thi 2 Giai Đoạn (Two-Stage Execution Protocol)**:
  + **Giai đoạn 1 (Fast Verification / Thử nghiệm nhanh)**:
    * Upload gói nhãn phụ `bdd100k_labels_10classes.zip` (65 MB) lên Kaggle làm Dataset riêng mang tên `bdd100k-labels-10classes`.
    * Trong Notebook huấn luyện/fine-tune của Triết: Kết hợp ảnh từ dataset cũ (`01_TRIET_KAGGLE` / `kltn-adas-merged-data`) và nhãn từ dataset mới (`bdd100k-labels-10classes`).
    * Chạy xác thực thực nghiệm 15 epochs (và các bài đo multi-seed) để đảm bảo mô hình nhận diện mượt mà và trọn vẹn cả 10 lớp đối tượng mà không tốn hàng giờ upload dữ liệu lớn.
  + **Giai đoạn 2 (Canonical Consolidation / Đóng gói niêm phong lâu dài - ĐÃ HOÀN THÀNH)**:
    * Thư mục nhãn 10 lớp chuẩn đã được tích hợp trực tiếp, đồng bộ song song cùng thư mục ảnh trong dataset mới: `canonical/BDD100K/images/100k/` và `canonical/BDD100K/labels/100k/` (train, val).
    * Bộ dữ liệu BDD100K được niêm phong độc lập trong dataset `kltn-adas-merged-data` (4.69 GB, 160k files), tự túc hoàn toàn không cần nhãn phụ.

### 5.7. Kiến Trúc Bộ Dữ Liệu Kaggle Chính Thức (Official Multi-Dataset Layout)
Kể từ tháng 10/2026, toàn bộ hệ thống thực nghiệm KLTN-ADAS được chuẩn hóa thành các dataset độc lập:
1. **`kltn-adas-merged-data`** (4.69 GB, 160k files): Chuyên dụng cho Object Detection (BDD100K 10 lớp).
2. **`kltn-adas-integration-data`** (5.33 GB): Chuyên dụng cho Replay Tracking, Monocular Metric Depth, TTC và Tích hợp liên module.
3. **`kltn-adas-culane-eval`** (3.39 GB): Chuyên dụng cho đánh giá Lane Detection trên CULane validation set.
4. **`kltn-adas-baseline-models`**: Chuyên dụng lưu trữ checkpoint chính thống (`culane_res18.pth`, `yolov10s.pt`, `depth_anything_v2_metric_vkitti_vits.pth`).
5. **`kltn-adas-trained-artifacts`**: Chuyên dụng lưu trữ checkpoint mô hình (`best.pt`, `last.pt`) và output thực nghiệm.
6. **`kltn-adas-source-bundle`**: Chứa toàn bộ source code framework `adas_baselines`.

### 5.8. Quy Chuẩn Độ Phân Giải Đầu Vào Cho Monocular Depth (Chống Bùng Nổ Token Vision Transformer)
- **Bản chất kỹ thuật**: Trong các mạng Vision Transformer (ViT) như Depth Anything V2, độ phức tạp của ma trận Self-Attention tỷ lệ thuận với bình phương số lượng token $O(N^2)$.
- **Quy tắc bắt buộc**: Bắt buộc khóa cạnh dài tối đa (Upper-bound scaling) ở mức 518 pixels (kích thước tensor chuẩn KITTI là 154 x 518 pixels, chỉ tạo ra 407 tokens). Giữ độ trễ suy luận của Depth Anything V2 trong khoảng 12 - 15 ms trên GPU T4.

### 5.9. Cấm Tuyệt Đối Hành Vi Giả Lập Vỏ Bọc (Zero Facade Implementation Rule)
- **Cấm ngụy tạo nạp mô hình**: Tuyệt đối CẤM hành vi chỉ kiểm tra tệp trọng số bằng lệnh `if path.exists(): print(...)` rồi bên dưới lại chạy thuật toán xử lý ảnh thủ công (như dùng Canny Edge + HoughLinesP + polyfit để thay thế cho mạng nơ-ron sâu UFLDv2 `culane_res18.pth`).
- **Thực thi Deep Learning thực chất 100%**: Mọi phân hệ đã cam kết nạp trọng số Deep Learning SOTA bắt buộc phải có kiến trúc mạng PyTorch hoàn chỉnh, nạp checkpoint đúng chuẩn `model.load_state_dict()` và suy luận tensor trên GPU.
- **Xử lý tình huống thiếu vạch kẻ**: Khi xe di chuyển trong khu vực đô thị không có vạch sơn kẻ đường hoặc bị phương tiện khác che khuất (như chuỗi KITTI 0000, 0001), phải kích hoạt cơ chế hành lang phối cảnh xe chủ (Ego-path Corridor) dựa trên tâm xe thay vì để các thuật toán biên cạnh thô sơ bắt nhầm vỉa hè, quầy báo hay cản xe phía trước.

### 5.10. Kiến Trúc Tự Đóng Gói Thuần PyTorch Cho Suy Luận (Pure PyTorch Standalone Inference Architecture)
- Đối với pha suy luận (Inference & Replay Pipeline): Ưu tiên giải pháp tự đóng gói kiến trúc mạng nơ-ron thuần PyTorch (`nn.Module`, `torchvision.models`), loại bỏ hoàn toàn việc phụ thuộc vào mã nguồn huấn luyện bên ngoài (`zero external training repo dependencies`).
- Nạp trực tiếp checkpoint trọng số đã huấn luyện (`culane_res18.pth`, `depth_anything_v2_*.pth`) thông qua cơ chế lọc và tương thích `state_dict`.

### 5.11. Quy Chuẩn Đo Đạc Latency GPU Thuần & Tách Rời Pha Render Video (Decoupled Benchmarking & Live Deployment Rule)
- **Pha 1 (AI Perception Pipeline thuần GPU)**: Chạy toàn bộ luồng suy luận liên tục trên GPU, đo đạc Latency thuần của từng phân hệ (`Det`, `Track`, `Lane`, `Depth`, `TTC`) bằng cơ chế đồng bộ chính xác `torch.cuda.synchronize()`, xuất kết quả ra file dữ liệu và metadata (JSONL, CSV, summary JSON). Giữ GPU liên tục ở P-State P0 để phản ánh đúng 100% năng lực tính toán của mô hình.
- **Pha 2 (Render Demo Video / HUD độc lập)**: Đọc lại ảnh gốc và metadata đã trích xuất từ Pha 1 để tiến hành vẽ dải Banner HUD, Bounding Boxes, và ghi tệp video MP4. Tuyệt đối không để thời gian mã hóa video CPU làm méo mó bộ đếm thời gian thực của GPU.
- **Minh bạch trên giao diện HUD**: Banner video bắt buộc bóc tách rõ ràng:
  * `AI Pipeline E2E Latency`: Tổng thời gian thực thi của chuỗi mạng Deep Learning trên GPU (ví dụ: `26.8ms (37.3 FPS)`).
  * `Display/Render Latency`: Thời gian xử lý giao diện CPU (ví dụ: `UI/Render: 15.2ms (CPU Async)`).

### 5.12. Quy Chuẩn Đối Chuẩn Thực Nghiệm Với LiDAR 64 Tia Cho Phân Hệ Depth & TTC (LiDAR 64-Beam Ground-Truth Alignment)
- **Co ngót ROI Bounding Box (Adaptive ROI Inset)**: Bắt buộc co ngót 20% mỗi cạnh ngang và lấy phần thân trên vỏ kim loại xe để tính trung vị tensor GPU thuần (`torch.median`).
- **Hiệu chuẩn Tuyến tính dựa trên LiDAR thực tế**: Sai số cự ly phải được hiệu chuẩn bằng hàm hồi quy thực nghiệm đối chuẩn với LiDAR (`Z_calib = alpha * Z_pred + beta`), nghiêm cấm nhân hệ số góc hoặc gán tĩnh cảm tính.
- **Bộ lọc Kalman CV 1D Thích Nghi (Adaptive Kalman CV Filter)**:
  * Bắt buộc tích hợp ma trận hiệp phương sai đo lường R(z) thích nghi theo phương sai thực đo với LiDAR: Khi z < 15m (R ≈ 0.05, tin camera); khi z > 40m (R ≈ 3.39, tin quán tính động học).
  * Bắt buộc có cơ chế bảo toàn quán tính (Inertial State Latching / Coasting) trong 1–3 khung hình để loại bỏ triệt để hiện tượng gián đoạn `TTC = N/A` khi xe chạy đều.
  * Ràng buộc gia tốc vật lý ô tô (|a| <= 6.0 m/s^2) để triệt tiêu các cú nhảy vọt số đo bất thường.

### 5.14. Quy Chuẩn Đồng Nhất Thứ Tự Điểm Neo & Khóa Chặt Danh Tính 4 Làn Hybrid Anchor Cho Phân Hệ Làn Đường (Zero Lane Identity Ambiguity & Canonical Anchor Order Rule)
- **Bản chất kỹ thuật**:
  + Mô hình UFLDv2 Hybrid Anchor (IEEE TPAMI 2022) quản lý 4 làn với 2 cơ chế neo độc lập: 2 làn chủ ở giữa (Làn 1 và 2) giải mã qua 72 Hàng neo ngang (`loc_row`), 2 làn biên ngoài (Làn 0 và 3) giải mã qua 81 Cột neo dọc (`loc_col`).
  + Thứ tự điểm neo dọc theo trục y đóng vai trò sống còn trong việc tính toán làm mượt thời gian EMA, hồi quy Parabol và phán quyết lệch làn LDW.
- **Các quy tắc bắt buộc tuyệt đối**:
  1. **Quy chuẩn Thứ tự Điểm neo Thống nhất Duy nhất (Canonical Anchor Order Rule - Chuẩn CULane/UFLDv2)**:
     - Mọi vạch làn đường (`lane_pts`) và dải ma trận neo trên toàn bộ hệ thống BẮT BUỘC phải sắp xếp theo đúng quy ước chuẩn của CULane / UFLDv2: **TỪ ĐƯỜNG CHÂN TRỜI XUỐNG NẮP CAPO** (`y` tăng dần từ `y_norm = 0.42` lên `1.0`, tương ứng `Idx = 0` tại đường chân trời và `Idx = 71` tại nắp ca-pô).
     - Khi sắp xếp danh sách điểm tọa độ vạch: Bắt buộc sắp xếp theo chiều tung độ tăng dần `lane_pts.sort(key=lambda p: p[1], reverse=False)`.
     - Tuyệt đối CẤM để lẫn lộn chiều giữa các module, đảm bảo tính đồng nhất 100% giữa trọng số mô hình CULane và thuật toán hậu xử lý ADAS.
  2. **Quy chuẩn Khóa Chặt Danh Tính Làn bằng Từ Điển (Strict Dictionary Return Rule)**:
     - Hàm giải mã `decode_ufld_predictions` BẮT BUỘC phải trả về cấu trúc Từ điển Python (`dict`) với khóa là chính xác ID làn gốc của mạng: `{lane_idx: pts}` với `lane_idx in {0, 1, 2, 3}`:
       * `Làn 0`: Làn biên ngoài bên trái (Left-outer) -> Cột neo dọc `loc_col[:, :, 0]`.
       * `Làn 1`: Làn chủ bên trái xe (Left-ego) -> Hàng neo ngang `loc_row[:, :, 1]`.
       * `Làn 2`: Làn chủ bên phải xe (Right-ego) -> Hàng neo ngang `loc_row[:, :, 2]`.
       * `Làn 3`: Làn biên ngoài bên phải (Right-outer) -> Cột neo dọc `loc_col[:, :, 3]`.
     - Tuyệt đối CẤM hành vi gom các làn vào một danh sách `list` rồi dùng hàm `enumerate()` ở bên ngoài để gán lại chỉ số. Hành vi này làm tráo đổi danh tính làn (biến Làn 1 chủ thành Làn 0 biên, biến Làn 0 biên thành Làn 2 chủ), phá hủy hoàn toàn logic phân loại vạch và gating không gian.
  3. **Quy tắc Kiểm Chứng Mẫu Ảnh 4 Làn Chuẩn CULane (Zero Mock Ground Truth Rule)**:
     - Trong cell thăm dò checkpoint (Cell 2.5), khi nạp ảnh mẫu kiểm chứng 4 làn: BẮT BUỘC phải kiểm tra tệp nhãn `.lines.txt` có **đúng 4 dòng nhãn thật (`len(gt_lines) == 4`)** trước khi chấp nhận nạp.
     - Tuyệt đối CẤM việc nạp các ảnh có file nhãn `.lines.txt` rỗng (0 dòng) rồi in thông báo kiểm chứng 4 làn, gây mâu thuẫn trực tiếp giữa nhãn Ground Truth và kết quả dự đoán của GPU.
  4. **Quy Chuẩn Chuỗi Thứ Tự Xử Lý Bắt Buộc Cho Phân Hệ 2 (Canonical Lane Pipeline Execution Order)**:
     - Mọi module bám làn, tạo hành lang xe chủ và cảnh báo lệch làn (Cell 6, Replay Pipeline) BẮT BỘC phải tuân thủ nghiêm ngặt chuỗi thứ tự 5 bước độc lập:
       `[Bước 1: FIFO Tâm Xe Nắp Ca-pô] -> [Bước 2: Đối chuẩn Nhận diện UFLD-R18] -> [Bước 3: Thích nghi Bề rộng Làn Thực tế] -> [Bước 4: Xác định Điểm Neo Vạch Ảo] -> [Bước 5: Làm mịn Đường cong Sau cùng]`.
     - Phải giữ các hàm xử lý thành các hàm chức năng độc lập (Hàm 1: Ổn định tâm xe FIFO; Hàm 2: Tổng hợp điểm neo vạch thật/ảo; Hàm 3: Làm mịn hình học sau cùng).
     - Tuyệt đối CẤM hành vi gọi hàm làm mịn đường cong trước khi neo giữ tâm xe và bề rộng làn, ngăn chặn hoàn toàn hiện tượng uốn cong sai lệch và dị tật bẻ gập góc tại nắp ca-pô.

## 6. ACADEMIC TONE & ANONYMIZATION OF RESEARCH DOCUMENTS (QUY CHUẨN VĂN PHONG HỌC THUẬT & TRUNG LẬP TÀI LIỆU)

### 6.1. Tuyệt Đối Không Ghi Tên Riêng Cá Nhân Trong Tài Liệu Nghiên Cứu & Báo Cáo Đối Chứng
- **Cấm đưa tên riêng vào tài liệu**: Tuyệt đối KHÔNG đưa tên riêng của các thành viên (ví dụ: `Triết`, `Khang`, `Quân`), mã số sinh viên (MSSV) hay đại từ nhân xưng vào tiêu đề, đề mục, phần nội dung hoặc bảng biểu của các tài liệu nghiên cứu học thuật (`reference/*.md`, `reference/*.html`, báo cáo so sánh, tài liệu đối chứng).
- **Chuẩn hóa danh xưng học thuật**:
  + `Phân hệ 1: Phát hiện & Bám vết Vật thể Thời gian thực (Object Detection & Tracking)`
  + `Phân hệ 2: Phát hiện Làn đường & Cảnh báo Chệch làn (Lane Detection & LDW)`
  + `Phân hệ 3: Ước lượng Độ sâu Đơn mục & Tính toán Thời gian Va chạm (Monocular Depth & TTC)`
  + `Hệ thống Tích hợp Toàn diện (Master Integrated Pipeline)`

### 6.2. Loại Bỏ Hoàn Toàn Văn Phong Cường Điệu, Ảo Giác Mang Tính Agent (Strict Neutral Scientific Language)
- **Cấm các cụm từ phô trương, tuyệt đối hóa phi học thuật**:
  + CẤM sử dụng các từ ngữ phóng đại như: *"tính tin cậy tuyệt đối"*, *"không một vết nứt"*, *"loại trừ ngẫu nhiên may rủi"*, *"điểm ngọt Pareto hoàn hảo"*, *"bức tranh toàn cảnh đỉnh cao"*, *"đột phá vô song"*, *"thần kỳ"*, v.v.
  + CẤM sử dụng các tiền tố khẩu hiệu/PR của Agent như: `[XÁC THỰC THỰC TẾ 100%]`, `[HOÀN HẢO]`, `[ĐỈNH CAO SOTA]`.
- **Chuẩn hóa văn phong thuần khoa học**:
  + Mọi nhận định kỹ thuật phải dựa trên con số đo đạc cụ thể, khoảng tin cậy (Confidence Interval), và đối chuẩn từ paper gốc có nguồn trích dẫn rõ ràng.

### 6.3. Cấm Tuyệt Đối Sử Dụng Dấu Đô-la Math Block Trong Tin Nhắn Trao Đổi (Zero-Dollar Chat Communication Rule)
- **Bản chất kỹ thuật**: Trình hiển thị chat IDE khi gặp các thẻ đô-la (`$`, `$$`) kết hợp với ký tự `%`, đơn vị vật lý hoặc ký tự tiếng Việt sẽ tự động kích hoạt parser KaTeX bị lỗi cú pháp ("unclosed math block"), dẫn đến việc toàn bộ giao diện tin nhắn bị vỡ định dạng và hiển thị thô ráp.
- **Quy tắc bắt buộc 100% trong toàn bộ tin nhắn chat với Người dùng**:
  + **CẤM TUYỆT ĐỐI việc sử dụng dấu đô-la (`$`) dưới mọi hình thức trong tin nhắn chat**.
  + Mọi công thức toán học, biến số, tỷ lệ phần trăm và đơn vị vật lý bắt buộc phải được biểu diễn bằng **văn bản thông thường và ký tự Unicode trực quan** (ví dụ: `Delta t = 0.1s`, `Z_calib = alpha * Z_pred + beta`, `v_rel = -d(dist)/dt`, `TTC <= 2.0s`, `15m`, `23 cm`, `20%`, `60%`, `100%`).
  + Chỉ được phép sử dụng công thức KaTeX chuẩn mực bên trong các tệp tài liệu báo cáo `.md` chính thức, tuyệt đối không mang vào khung chat.

### 6.4. Quy Chuẩn Về Đường Dẫn Khả Chuyển & Cơ Sở Xác Thực Khoa Học (Portable Path & Scientific Verification Standard)
- **Không đưa tài liệu nội bộ làm căn cứ xác thực khoa học**:
  + Các kế hoạch nghiên cứu, báo cáo thảo luận nội bộ hay tài liệu tự soạn thảo trong quá trình thực hiện (`reference/*.md`, `implementation_plans/*.md`) chỉ mang tính chất tham khảo nội bộ nhóm, tuyệt đối KHÔNG đưa vào làm nguồn chứng thực cho các số liệu hay khẳng định trong tài liệu học thuật.
  + Cơ sở xác thực khoa học chỉ bao gồm:
    1. Nhật ký thực nghiệm nguyên bản (Raw logs, CSV kết quả đo tự thân).
    2. Các bài báo khoa học chính thức đã xuất bản hoặc công bố trên arXiv/hội nghị/tạp chí và bộ chuẩn benchmark chính thống.
- **Quy chuẩn đường dẫn khả chuyển (Portable Paths)**:
  + Tuyệt đối KHÔNG gắn cứng đường dẫn tuyệt đối chứa tên ổ đĩa máy cá nhân (như `e:/...`, `file:///e:/...`, `c:/...`, `d:/...`).
  + Mọi đường dẫn liên kết tệp tin trong repo phải sử dụng đường dẫn gốc dự án `/KLTN-ADAS/...` hoặc đường dẫn tương đối để đảm bảo tài liệu không bị hỏng liên kết (broken links) khi chuyển đổi giữa các môi trường lưu trữ (máy cá nhân khác, Kaggle `/kaggle/working/`, Google Colab, Linux server).

## 7. QUY TẮC GIỚI HẠN PHẠM VI CỐT LÕI & KHÔNG SỬA ĐỔI LAN MAN (STRICT LOCALITY & MINIMAL INVASIVE EDITING RULE)
- **Bản chất nguyên tắc**: Khi được giao nhiệm vụ khắc phục một vấn đề hoặc sửa lỗi tại một vị trí, cell hoặc tệp tin cụ thể, Agent phải tập trung tối đa nguồn lực để giải quyết đúng và trúng vị trí đó. Tuyệt đối không được mở rộng phạm vi tùy tiện làm xáo trộn hệ thống.
- **Cấm Tự Ý Sửa Lan Man Sang Các Cell Khác**:
  + Tuyệt đối CẤM tự ý sửa đổi, viết lại hoặc can thiệp vào các cell khác trong Notebook khi các cell đó đang hoạt động ổn định và không thuộc phạm vi yêu cầu của người dùng.
  + Mọi thay đổi mã nguồn trong notebook phải mang tính định vị cục bộ chính xác (local targeted fix), bảo toàn nguyên vẹn ngữ cảnh và logic của toàn bộ các cell xung quanh.
- **Cấm Tự Ý Sửa Nội Dung Ở Các Tài Liệu Khác**:
  + Tuyệt đối CẤM tự ý chỉnh sửa nội dung ở các tệp tài liệu đối chứng, tài liệu tham khảo, báo cáo hoặc module khác nếu người dùng không trực tiếp yêu cầu hoặc chưa có sự đồng ý rõ ràng.
  + Nghiêm cấm thói quen "tiện tay" mở rộng phạm vi công việc ra ngoài yêu cầu cụ thể của phiên làm việc hiện tại.
- **Tập Trung 100% Vào Vị Trí Đang Bị Lỗi (Laser-Focused Resolution)**:
  + Phân tích cặn kẽ và giải quyết triệt để nguyên nhân gốc rễ (Root Cause) tại đúng vị trí phát sinh lỗi.
  + Áp dụng nguyên tắc can thiệp tối thiểu (minimal invasion): chỉ thay đổi những dòng code thực sự cần thiết để giải quyết lỗi, đảm bảo tính ổn định cao nhất cho dự án.
  + Báo cáo trung thực, minh bạch, chỉ rõ vị trí và nội dung đã can thiệp, tuyệt đối không ngụy biện hay báo cáo sai lệch.

