# WORKSPACE AGENT RULES (KLTN-ADAS)

## 1. PERSISTENCE OF INDIVIDUAL PLANS & WALKTHROUGHS
- Mỗi nhiệm vụ phải lưu một file `implementation_plan_<ten_nhiem_vu>.md` riêng trong `e:\KLTN-ADAS\implementation_plans\`.
- Mỗi nhiệm vụ phải lưu một file `walkthrough_<ten_nhiem_vu>.md` riêng tương ứng trong `e:\KLTN-ADAS\implementation_plans\`.
- Không ghi đè chung một file duy nhất để duy trì lịch sử từng công việc.

## 2. STRICT BASELINE FOCUS
- Tuyệt đối tuân thủ hướng phát triển Baseline gốc trong `Phân chia/` (`Triết`, `Quân`, `Khang`).
- Không thêm các thư viện hay mô hình cải tiến Multitask SOTA trừ khi có chỉ đạo trực tiếp từ người dùng.

## 3. STRICT FACTUAL VERIFICATION & NO GUESSING
- Tuyệt đối KHÔNG trả lời phỏng đoán, suy diễn chủ quan, hoặc phóng đại sai sự thật.
- Khi người dùng yêu cầu rà soát/kiểm tra thư mục hoặc tệp tin, Agent BẮT BỘC phải trực tiếp kiểm tra tỉ mỉ thực tế, đọc kỹ nội dung để hiểu chính xác bản chất trước khi đưa ra nhận định.
- Mọi câu trả lời và giải pháp đưa ra phải dựa trên bằng chứng kỹ thuật thực tế 100%, không suy đoán cảm tính.

## 4. STRICT SCOPE & DELIVERABLES INTEGRITY (BẢO TOÀN SCOPE DỮ LIỆU & TIÊU CHUẨN BÀN GIAO)
Agent BẮT BỘC phải tuân thủ 100% các ràng buộc phạm vi dữ liệu và tiêu chuẩn nghiệm thu (Definition of Done - DoD) trong `Tiến độ.txt`, Đề cương và Slide bảo vệ:

### 4.1. Cấm Tự Ý Cắt Giảm Scope Dữ Liệu (Zero Ad-hoc Heuristic Slicing)
- Tuyệt đối CẤM chèn các lệnh cắt xén danh sách khung hình heuristic như `[:100]`, `[:150]`, `[:50]`.
- Mọi chuỗi video kiểm thử (Tracking / Replay) BẮT BỘC phải chạy trên **100% khung hình thực tế** của toàn bộ các chuỗi video được giao:
  + Dữ liệu KITTI Tracking: Duyệt trọn vẹn cả 3 sequence (Tổng 834 frames: `0000` = 154f, `0001` = 447f, `0002` = 233f).
  + Dữ liệu CULane (Quân): Đánh giá đầy đủ trên toàn bộ split được phân công (đủ 9 kịch bản: normal, crowded, night, no line, shadow, arrow, dazzle light, curve, crossroad).
  + Dữ liệu KITTI Depth / CARLA / CCD (Khang): Duyệt toàn vẹn chuỗi thời gian, không ngắt quãng cự ly.
- **Cơ chế DRY_RUN**:
  + Khi `DRY_RUN = True`: Chỉ dùng dữ liệu giả lập (Mock data) ngắn (3-5 frames) nhằm mục đích kiểm tra thông suốt cú pháp toàn bộ pipeline trong 30 giây mà không cần dataset.
  + Khi `DRY_RUN = False`: Tự động nạp và duyệt **100% dữ liệu thực tế**, bảo đảm tính toàn vẹn temporal của bám vết và hồi quy động học.

### 4.2. Tuân Thủ Đề Cương Nghiên Cứu & Cam Kết Học Thuật (Slide Review 1)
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
  + `KH-08`: Ma trận thực nghiệm 3 depth models x 4 TTC methods (Finite Difference, Linear Regression, Theil-Sen, Kalman CV) trên locked timebase ➔ 12 combinations với đầy đủ MAE/RMSE và runtime.
  + `KH-09`: Khóa định nghĩa dangerous-event theo tiêu chuẩn ISO 15623 / TTC threshold có nguồn trích dẫn; bootstrap CI và sensitivity analysis trên val; không tune ngưỡng trên test.
  + `KH-10`: Bóc tách Oracle distance/TTC upper-bound vs Predicted mode; TUYỆT ĐỐI không dùng Ground Truth trong predicted mode.
  + `KH-11`: Stress-test chất lượng rủi ro trên CCD dataset và CARLA oracle/predicted protocol; CCD không được claim metric-depth GT.
  + `KH-12`: Full pipeline replay với frozen UFLD/YOLOv10s/ByteTrack trên Integration val; xuất đầy đủ depth/TTC traces, JSONL/CSV/video, đo runtime/VRAM.
  + `KH-13`: Báo cáo error propagation, 95% CI, failure cases, reproducibility package bàn giao hoàn chỉnh.

### 4.3. Toàn Vẹn Handoff Downstream Giữa Các Thành Viên
- Mọi gói nén bàn giao (`artifacts_*.zip`) phải đảm bảo tính tự túc (self-contained): Thành viên nhận gói (downstream member) có thể giải nén và sử dụng ngay lập tức các tệp kết quả (quỹ đạo jsonl, ma trận depth, tọa độ lane) để chạy Replay mà không cần phải chạy lại các bước tiền xử lý hay training.
- Luôn niêm phong tính toàn vẹn bằng bảng băm `SHA256SUMS.txt`.

### 4.4. Quy Định Bắt Buộc Về Tệp Chứng Thực Tái Lập `run_manifest.json` (Zero Missing Manifest Rule)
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

### 4.5. Quy Định Tập Trung Hóa Không Gian Làm Việc (Centralized Workspace Layout Rule)
- **Tập trung một mối duy nhất**: Toàn bộ dữ liệu staging đệm (symlinks ảnh, nhãn `.txt` sau khi convert từ JSON), file cấu hình YAML (`bdd100k.yaml`), tệp nhật ký và kết quả thực nghiệm (`runs/detect/...`) BẮT BỘC phải được tổ chức tập trung bên trong thư mục làm việc chính (`WORKSPACE`, ví dụ: `/kaggle/working/KLTN_Detection` cho Triết, `KLTN_Lane` cho Quân, `KLTN_Depth` cho Khang).
- **Cấm Lưu Phân Tán**: Tuyệt đối CẤM lưu dữ liệu staging hay file YAML vương vãi trực tiếp ngoài gốc `/kaggle/working/` (ví dụ: cấm dùng `/kaggle/working/bdd100k_yolo` hoặc `/kaggle/working/bdd100k.yaml`).
- **Cấu trúc Thư mục Chuẩn mực cho Nhánh Triết**:
  + Thư mục gốc dự án: `WORKSPACE = "/kaggle/working/KLTN_Detection"`
  + Thư mục dữ liệu staging: `YOLO_DATA_DIR = Path(WORKSPACE) / "data" / "bdd100k_yolo"`
  + Thư mục file cấu hình: `YAML_PATH = Path(WORKSPACE) / "bdd100k.yaml"` (hoặc `bdd100k_val.yaml`, `bdd100k_finetune.yaml`)
  + Thư mục kết quả & checkpoint: `RUN_DIR = Path(WORKSPACE) / "runs" / "detect" / <run_name>`
- **Bảo Vệ Tính Toàn Vẹn Khi Đóng Gói**: Khi nén artifacts bàn giao (`zip`), chỉ nén đúng thư mục kết quả (`runs/detect/<run_name>`) hoặc các deliverables đã quy định, loại trừ thư mục `data/` để không làm phình dung lượng gói nén quá giới hạn Kaggle (20GB).

### 4.6. Lộ Trình Chuẩn Hóa Dataset BDD100K 10 Lớp (BDD100K 10-Class Dataset Roadmap)
- **Bối Cảnh Lịch Sử & Bản Chất Kỹ Thuật**:
  + Bộ nhãn BDD100K cũ trong `01_TRIET_KAGGLE` (`kltn-adas-merged-data`) bị sót quy tắc ánh xạ bí danh (`BDD100K_CATEGORY_ALIASES`), dẫn đến việc $755.927$ nhãn bị drop và 3 lớp quan trọng (`pedestrian`, `motorcycle`, `bicycle`) bị mang giá trị 0 instance trong toàn bộ tập train/val.
  + Nhãn gốc đã được tải chính thức từ Berkeley DeepDrive tại `e:\KLTN_ADAS_LABEL_BDD100K\bdd100k_labels.zip` và đã được chuyển đổi hoàn chỉnh 100% ra đầy đủ 10 lớp tại `e:\KLTN_ADAS_LABEL_BDD100K\labels\` (gói nén `bdd100k_labels_10classes.zip`, 65.26 MB gồm đủ 91.405 pedestrians, 7.225 bicycles, 3.002 motorcycles).
- **Lộ Trình Thực Thi 2 Giai Đoạn (Two-Stage Execution Protocol)**:
  + **Giai đoạn 1 (Fast Verification / Thử nghiệm nhanh)**:
    * Upload gói nhãn phụ `bdd100k_labels_10classes.zip` (65 MB) lên Kaggle làm Dataset riêng mang tên `bdd100k-labels-10classes`.
    * Trong Notebook huấn luyện/fine-tune của Triết: Kết hợp ảnh từ dataset cũ (`01_TRIET_KAGGLE` / `kltn-adas-merged-data`) và nhãn từ dataset mới (`bdd100k-labels-10classes`).
    * Chạy xác thực thực nghiệm 15 epochs (và các bài đo multi-seed) để đảm bảo mô hình nhận diện mượt mà và trọn vẹn cả 10 lớp đối tượng mà không tốn hàng giờ upload dữ liệu lớn.
  + **Giai đoạn 2 (Canonical Consolidation / Đóng gói niêm phong lâu dài - ĐÃ HOÀN THÀNH)**:
    * Thư mục nhãn 10 lớp chuẩn đã được tích hợp trực tiếp, đồng bộ song song cùng thư mục ảnh trong dataset mới: `canonical/BDD100K/images/100k/` và `canonical/BDD100K/labels/100k/` (train, val).
    * Bộ dữ liệu BDD100K được niêm phong độc lập trong dataset `kltn-adas-merged-data` (4.69 GB, 160k files), tự túc hoàn toàn không cần nhãn phụ.

### 4.7. Kiến Trúc Bộ Dữ Liệu Kaggle Chính Thức (Official Multi-Dataset Layout)
Kể từ tháng 10/2026, toàn bộ hệ thống thực nghiệm KLTN-ADAS được chuẩn hóa thành 3 dataset dữ liệu và cấu hình độc lập, tối ưu tốc độ I/O và tính module hóa:
1. **`kltn-adas-merged-data`** (4.69 GB, 160k files):
   - **Mục đích**: Chuyên dụng duy nhất cho bài toán Object Detection (BDD100K 10 lớp).
   - **Cấu trúc**:
     + `canonical/BDD100K/images/100k/{train, val}`
     + `canonical/BDD100K/labels/100k/{train, val}` (Đủ 10 lớp, khôi phục 100% pedestrian, bicycle, motorcycle)
     + `canonical/conversion_report.json` và script chuyển đổi nhãn.
2. **`kltn-adas-integration-data`** (5.33 GB):
   - **Mục đích**: Chuyên dụng cho Replay Tracking, Monocular Metric Depth, TTC và Tích hợp liên module.
   - **Cấu trúc**:
     + `canonical/Integration/`: Dữ liệu kịch bản tích hợp val / stress-test.
     + `canonical/KITTI/Tracking/`: Chuỗi hình ảnh KITTI Tracking thực tế (`training/image_02/`, `label_02/`, `calib/`, `devkit/`).
3. **`kltn-adas-config`**:
   - **Mục đích**: Lưu trữ các file cấu hình YAML dùng chung (`bdd100k.yaml`, `bytetrack.yaml`, các siêu tham số định lượng). Cung cấp chung cho cả 2 dataset trên.
4. **`kltn-adas-trained-artifacts`**:
   - **Mục đích**: Lưu trữ checkpoint mô hình (`best.pt`, `last.pt`) qua các mốc thực nghiệm.

### 4.8. Quy Chuẩn Độ Phân Giải Đầu Vào Cho Monocular Depth (Chống Bùng Nổ Token Vision Transformer)
- **Bản chất kỹ thuật**: Trong các mạng Vision Transformer (ViT) như Depth Anything V2, độ phức tạp của ma trận Self-Attention tỷ lệ thuận với bình phương số lượng token $O(N^2)$. Hàm mặc định `infer_image` dùng `resize_method='lower_bound'`, khi gặp ảnh có tỷ lệ siêu rộng như KITTI ($1242 \times 374$) sẽ ép cạnh ngắn $374 \to 518$, khiến cạnh dài bị phóng đại lên $1722\text{ pixels}$. Số lượng token tăng vọt lên $4.551$ tokens ($37 \times 123$), ma trận Attention bùng nổ lên hơn $20.7$ triệu phép tính/lớp $\implies$ GPU T4 mất hơn $420\text{ ms}$ (hệ thống tụt xuống 2.3 FPS).
- **Quy tắc bắt buộc**:
  + Bắt buộc khóa cạnh dài tối đa (Upper-bound scaling) ở mức $518\text{ pixels}$ (ví dụ: kích thước tensor chuẩn KITTI là $154 \times 518\text{ pixels}$, chỉ tạo ra $407$ tokens).
  + Khối lượng tính toán Attention giảm $125$ lần, bảo đảm độ trễ suy luận của Depth Anything V2 nằm chặt chẽ trong khoảng **$12 - 15\text{ ms}$** trên GPU T4, giữ vững tốc độ khung hình toàn hệ thống $\ge 27\text{ FPS}$.

### 4.9. Cấm Tuyệt Đối Hành Vi Giả Lập Vỏ Bọc (Zero Facade Implementation Rule)
- **Cấm ngụy tạo nạp mô hình**: Tuyệt đối CẤM hành vi chỉ kiểm tra tệp trọng số bằng lệnh `if path.exists(): print(...)` rồi bên dưới lại chạy thuật toán xử lý ảnh thủ công (như dùng Canny Edge + HoughLinesP + polyfit để thay thế cho mạng nơ-ron sâu UFLDv2 `culane_res18.pth`).
- **Thực thi Deep Learning thực chất 100%**: Mọi phân hệ đã cam kết nạp trọng số Deep Learning SOTA bắt buộc phải có kiến trúc mạng PyTorch hoàn chỉnh, nạp checkpoint đúng chuẩn `model.load_state_dict()` và suy luận tensor trên GPU.
- **Xử lý tình huống thiếu vạch kẻ**: Khi xe di chuyển trong khu vực đô thị không có vạch sơn kẻ đường hoặc bị phương tiện khác che khuất (như chuỗi KITTI 0000, 0001), phải kích hoạt cơ chế hành lang phối cảnh xe chủ (Ego-path Corridor) dựa trên tâm xe thay vì để các thuật toán biên cạnh thô sơ bắt nhầm vỉa hè, quầy báo hay cản xe phía trước.

### 4.10. Kiến Trúc Tự Đóng Gói Thuần PyTorch Cho Suy Luận (Pure PyTorch Standalone Inference Architecture)
- **Bản chất kỹ thuật**: Các kho mã nguồn huấn luyện (như `cfzd/Ultra-Fast-Lane-Detection-v2`) thường đi kèm toàn bộ hệ thống phục vụ huấn luyện phân tán nhiều GPU, phụ thuộc vào các thư viện cấu hình và nạp dữ liệu cồng kềnh (`addict`, `nvidia.dali`, v.v.), gây lỗi xung đột môi trường runtime khi triển khai suy luận trên Kaggle, máy trạm Desktop hoặc thiết bị biên (NVIDIA Jetson Nano/Orin).
- **Quy chuẩn tự đóng gói sạch (Standalone Inference)**:
  + Đối với pha suy luận (Inference & Replay Pipeline): Ưu tiên giải pháp tự đóng gói kiến trúc mạng nơ-ron thuần PyTorch (`nn.Module`, `torchvision.models`), loại bỏ hoàn toàn việc phụ thuộc vào mã nguồn huấn luyện bên ngoài (`zero external training repo dependencies`).
  + Nạp trực tiếp checkpoint trọng số đã huấn luyện (`culane_res18.pth`, `depth_anything_v2_*.pth`) thông qua cơ chế lọc và tương thích `state_dict`.
  + **Tối ưu hóa đa nền tảng**: Kiến trúc thuần PyTorch sạch giúp loại bỏ hoàn toàn rủi ro thiếu mạng (zero `git clone`), giảm thời gian khởi tạo adapter về $0\text{ ms}$, đồng thời tạo nền tảng chuẩn mực $100\%$ để xuất sang định dạng ONNX và biên dịch sang TensorRT (FP16/INT8) trên các nền tảng nhúng biên.

### 4.11. Quy Chuẩn Đo Đạc Latency GPU Thuần & Tách Rời Pha Render Video (Decoupled Benchmarking & Live Deployment Rule)
- **Bản chất kỹ thuật (Chống Nhiễu Đo Lường do Tụt Xung Nhịp GPU)**:
  + Khi chạy vòng lặp suy luận tích hợp, nếu nhồi các tác vụ CPU nặng như vẽ HUD (`cv2.putText`, `cv2.rectangle`) hoặc mã hóa video MP4 (`cv2.VideoWriter.write`) vào giữa các khung hình, CPU sẽ bị chiếm dụng từ $20 - 35\text{ ms}$. Trong khoảng thời gian này, GPU rơi vào trạng thái rảnh rỗi (idle 0%), khiến trình điều khiển phần cứng tự động hạ xung nhịp để tiết kiệm năng lượng (tụt từ trạng thái hiệu năng cao P0 Boost Clock ~1.590 MHz xuống P5/P8 ~300 - 585 MHz).
  + Khi khung hình kế tiếp được nạp vào, GPU bị "nguội" và mất thêm thời gian tăng xung (clock ramp-up), làm sai lệch kết quả đo đạc độ trễ của các mô hình Deep Learning (ví dụ: Depth Anything V2 bị kéo dài từ $14.5\text{ ms} \to 25.9\text{ ms}$).
- **Quy tắc bắt buộc khi Lập trình Thực nghiệm Replay (Two-Phase Decoupled Pipeline)**:
  + **Pha 1 (AI Perception Pipeline thuần GPU)**: Chạy toàn bộ luồng suy luận liên tục trên GPU, đo đạc Latency thuần của từng phân hệ (`Det`, `Track`, `Lane`, `Depth`, `TTC`) bằng cơ chế đồng bộ chính xác `torch.cuda.synchronize()`, xuất kết quả ra file dữ liệu và metadata (JSONL, CSV, summary JSON). Giữ GPU liên tục ở P-State P0 để phản ánh đúng 100% năng lực tính toán của mô hình.
  + **Pha 2 (Render Demo Video / HUD độc lập)**: Đọc lại ảnh gốc và metadata đã trích xuất từ Pha 1 để tiến hành vẽ dải Banner HUD, Bounding Boxes, và ghi tệp video MP4. Tuyệt đối không để thời gian mã hóa video CPU làm méo mó bộ đếm thời gian thực của GPU.
  + **Bộ nhớ an toàn (Anti-OOM)**: Ở Pha 1, chỉ lưu cấu trúc metadata nhẹ (tọa độ hộp, cự ly số, TTC, mini depth map $93 \times 310$), giới hạn dung lượng RAM $\le 80\text{ MB}$, tuyệt đối không lưu dồn mảng ảnh gốc $3.4\text{ GB}$ gây tràn bộ nhớ trên Kaggle.
  + **Minh bạch trên giao diện HUD**: Banner video bắt buộc bóc tách rõ ràng:
    * `AI Pipeline E2E Latency`: Tổng thời gian thực thi của chuỗi mạng Deep Learning trên GPU (ví dụ: `26.8ms (37.3 FPS)`).
    * `Display/Render Latency`: Thời gian xử lý giao diện CPU (ví dụ: `UI/Render: 15.2ms (CPU Async)`).
- **Quy chuẩn Kiến trúc Triển khai Thực địa (Live Stream & Long Video Deployment)**:
  + Khi triển khai hệ thống trên luồng camera Live hoặc video hành trình dài nhiều giờ, cấm áp dụng cơ chế tích lũy dữ liệu vào RAM.
  + Bắt buộc áp dụng **Kiến trúc Đa luồng Producer - Consumer với Hàng đợi trượt (Circular Ring Buffer / Leaky Queue)** chuẩn công nghiệp (theo chuẩn NVIDIA DeepStream / Autoware ROS 2):
    * **Luồng 1 (AI Perception - GPU/NPU)**: Xử lý frame, xuất ngay lập tức tín hiệu an toàn (FCW/AEB) qua CAN Bus / Zero-copy IPC trong thời gian $< 1\text{ ms}$ tới hệ thống phanh, không chờ đợi luồng hiển thị.
    * **Luồng 2 (Display/HUD - CPU/GPU)**: Lấy metadata từ Circular Buffer (kích thước cố định $2 - 3$ frames) để vẽ giao diện HUD gối đầu (Pipelining), giữ độ trễ từ camera đến màn hình cố định đúng 1 khung hình ($\le 33\text{ ms} \approx 30\text{ FPS}$). Nếu CPU bị nghẽn, tự động kích hoạt `leaky queue` bỏ khung hình giao diện cũ để không bao giờ làm trễ tín hiệu an toàn AI.

## 5. ACADEMIC TONE & ANONYMIZATION OF RESEARCH DOCUMENTS (QUY CHUẨN VĂN PHONG HỌC THUẬT & TRUNG LẬP TÀI LIỆU)

### 5.1. Tuyệt Đối Không Ghi Tên Riêng Cá Nhân Trong Tài Liệu Nghiên Cứu & Báo Cáo Đối Chứng
- **Cấm đưa tên riêng vào tài liệu**: Tuyệt đối KHÔNG đưa tên riêng của các thành viên (ví dụ: `Triết`, `Khang`, `Quân`), mã số sinh viên (MSSV) hay đại từ nhân xưng vào tiêu đề, đề mục, phần nội dung hoặc bảng biểu của các tài liệu nghiên cứu học thuật (`reference/*.md`, `reference/*.html`, báo cáo so sánh, tài liệu đối chứng).
- **Chuẩn hóa danh xưng học thuật**:
  + Thay thế tên riêng bằng định danh phân hệ hoặc vai trò học thuật chuẩn:
    * `Phân hệ 1: Phát hiện & Bám vết Vật thể Thời gian thực (Object Detection & Tracking)`
    * `Phân hệ 2: Phát hiện Làn đường & Cảnh báo Chệch làn (Lane Detection & LDW)`
    * `Phân hệ 3: Ước lượng Độ sâu Đơn mục & Tính toán Thời gian Va chạm (Monocular Depth & TTC)`
    * `Hệ thống Tích hợp Toàn diện (Master Integrated Pipeline)`
  + Trong văn bản diễn giải phương pháp, sử dụng cụm từ khoa học trung tính: *"Nghiên cứu đề xuất"*, *"Phương pháp đề xuất"*, *"Nhóm tác giả"*, thay vì *"Triết đề xuất"*, *"Giải pháp của Khang"*.

### 5.2. Loại Bỏ Hoàn Toàn Văn Phong Cường Điệu, Ảo Giác Mang Tính Agent (Strict Neutral Scientific Language)
- **Cấm các cụm từ phô trương, tuyệt đối hóa phi học thuật**:
  + CẤM sử dụng các từ ngữ phóng đại như: *"tính tin cậy tuyệt đối"*, *"không một vết nứt"*, *"loại trừ ngẫu nhiên may rủi"*, *"điểm ngọt Pareto hoàn hảo"*, *"bức tranh toàn cảnh đỉnh cao"*, *"đột phá vô song"*, *"thần kỳ"*, v.v.
  + CẤM sử dụng các tiền tố khẩu hiệu/PR của Agent như: `[XÁC THỰC THỰC TẾ 100%]`, `[HOÀN HẢO]`, `[ĐỈNH CAO SOTA]`.
- **Chuẩn hóa văn phong thuần khoa học (Pure Academic & Objective Tone)**:
  + Mọi nhận định kỹ thuật phải dựa trên con số đo đạc cụ thể, khoảng tin cậy (Confidence Interval), và đối chuẩn từ paper gốc có nguồn trích dẫn rõ ràng.
  + Diễn đạt khách quan, khiêm tốn học thuật:
    * Thay *"bảo đảm tin cậy tuyệt đối loại trừ ngẫu nhiên"* bằng *"đánh giá tính ổn định hội tụ và độ nhạy của mô hình đối với việc khởi tạo trọng số ngẫu nhiên qua đa hạt giống (Multi-seed validation)"*.
    * Thay *"kết nối không một vết nứt"* bằng *"bảo đảm tính tương thích định dạng dữ liệu và liên kết đồng bộ giữa các mô-đun nối tầng"*.
    * Thay *"kết quả thực nghiệm vượt trội thần kỳ"* bằng *"kết quả thực nghiệm cho thấy cải thiện có ý nghĩa thống kê (+X% mAP / -Y ms latency)"*.

### 4.12. Quy Chuẩn Đối Chuẩn Thực Nghiệm Với LiDAR 64 Tia Cho Phân Hệ Depth & TTC (LiDAR 64-Beam Ground-Truth Alignment)
- **Bản chất kỹ thuật**: Trong hệ thống ADAS thị giác đơn mục (Monocular Vision), cự ly ước lượng từ mô hình học sâu (Depth Anything V2) khi kết hợp với hộp bao 2D từ bộ phát hiện (YOLOv10s BDD100K) bắt buộc phải được đối chứng định lượng trực tiếp với dữ liệu quét thực địa từ cảm biến LiDAR 64 tia (Velodyne HDL-64E) trên tập dữ liệu KITTI.
- **Quy tắc bắt buộc đối với Phân hệ Depth & TTC**:
  1. **Co ngót ROI Bounding Box (Adaptive ROI Inset)**: Tuyệt đối không lấy toàn bộ diện tích BBox 2D (dễ bị nhiễm bẩn bóng đổ gầm xe hoặc phông nền). Bắt buộc co ngót 20% mỗi cạnh ngang và lấy phần thân trên vỏ kim loại xe để tính trung vị tensor GPU thuần (`torch.median`).
  2. **Hiệu chuẩn Tuyến tính dựa trên LiDAR thực tế**: Sai số cự ly phải được hiệu chuẩn bằng hàm hồi quy thực nghiệm đối chuẩn với LiDAR (`Z_calib = alpha * Z_pred + beta`), nghiêm cấm nhân hệ số góc hoặc gán tĩnh cảm tính.
  3. **Bộ lọc Kalman CV 1D Thích Nghi (Adaptive Kalman CV Filter)**:
     - Bắt buộc tích hợp ma trận hiệp phương sai đo lường $R(z)$ thích nghi theo phương sai thực đo với LiDAR: Khi $z < 15\text{m}$ ($R \approx 0.05$, tin camera); khi $z > 40\text{m}$ ($R \approx 3.39$, tin quán tính động học).
     - Bắt buộc có cơ chế bảo toàn quán tính (Inertial State Latching / Coasting) trong 1–3 khung hình để loại bỏ triệt để hiện tượng gián đoạn `TTC = N/A` khi xe chạy đều ($v_{rel} \approx 0$).
     - Ràng buộc gia tốc vật lý ô tô ($|a| \le 6.0\text{ m/s}^2$) để triệt tiêu các cú nhảy vọt số đo bất thường.

## 5. ACADEMIC TONE & ANONYMIZATION OF RESEARCH DOCUMENTS (QUY CHUẨN VĂN PHONG HỌC THUẬT & TRUNG LẬP TÀI LIỆU)

### 5.1. Tuyệt Đối Không Ghi Tên Riêng Cá Nhân Trong Tài Liệu Nghiên Cứu & Báo Cáo Đối Chứng
- **Cấm đưa tên riêng vào tài liệu**: Tuyệt đối KHÔNG đưa tên riêng của các thành viên (ví dụ: `Triết`, `Khang`, `Quân`), mã số sinh viên (MSSV) hay đại từ nhân xưng vào tiêu đề, đề mục, phần nội dung hoặc bảng biểu của các tài liệu nghiên cứu học thuật (`reference/*.md`, `reference/*.html`, báo cáo so sánh, tài liệu đối chứng).
- **Chuẩn hóa danh xưng học thuật**:
  + Thay thế tên riêng bằng định danh phân hệ hoặc vai trò học thuật chuẩn:
    * `Phân hệ 1: Phát hiện & Bám vết Vật thể Thời gian thực (Object Detection & Tracking)`
    * `Phân hệ 2: Phát hiện Làn đường & Cảnh báo Chệch làn (Lane Detection & LDW)`
    * `Phân hệ 3: Ước lượng Độ sâu Đơn mục & Tính toán Thời gian Va chạm (Monocular Depth & TTC)`
    * `Hệ thống Tích hợp Toàn diện (Master Integrated Pipeline)`
  + Trong văn bản diễn giải phương pháp, sử dụng cụm từ khoa học trung tính: *"Nghiên cứu đề xuất"*, *"Phương pháp đề xuất"*, *"Nhóm tác giả"*, thay vì *"Triết đề xuất"*, *"Giải pháp của Khang"*.

### 5.2. Loại Bỏ Hoàn Toàn Văn Phong Cường Điệu, Ảo Giác Mang Tính Agent (Strict Neutral Scientific Language)
- **Cấm các cụm từ phô trương, tuyệt đối hóa phi học thuật**:
  + CẤM sử dụng các từ ngữ phóng đại như: *"tính tin cậy tuyệt đối"*, *"không một vết nứt"*, *"loại trừ ngẫu nhiên may rủi"*, *"điểm ngọt Pareto hoàn hảo"*, *"bức tranh toàn cảnh đỉnh cao"*, *"đột phá vô song"*, *"thần kỳ"*, v.v.
  + CẤM sử dụng các tiền tố khẩu hiệu/PR của Agent như: `[XÁC THỰC THỰC TẾ 100%]`, `[HOÀN HẢO]`, `[ĐỈNH CAO SOTA]`.
- **Chuẩn hóa văn phong thuần khoa học (Pure Academic & Objective Tone)**:
  + Mọi nhận định kỹ thuật phải dựa trên con số đo đạc cụ thể, khoảng tin cậy (Confidence Interval), và đối chuẩn từ paper gốc có nguồn trích dẫn rõ ràng.
  + Diễn đạt khách quan, khiêm tốn học thuật:
    * Thay *"bảo đảm tin cậy tuyệt đối loại trừ ngẫu nhiên"* bằng *"đánh giá tính ổn định hội tụ và độ nhạy của mô hình đối với việc khởi tạo trọng số ngẫu nhiên qua đa hạt giống (Multi-seed validation)"*.
    * Thay *"kết nối không một vết nứt"* bằng *"bảo đảm tính tương thích định dạng dữ liệu và liên kết đồng bộ giữa các mô-đun nối tầng"*.
    * Thay *"kết quả thực nghiệm vượt trội thần kỳ"* bằng *"kết quả thực nghiệm cho thấy cải thiện có ý nghĩa thống kê (+X% mAP / -Y ms latency)"*.

### 5.3. Cấm Tuyệt Đối Sử Dụng Dấu Đô-la Math Block Trong Tin Nhắn Trao Đổi (Zero-Dollar Chat Communication Rule)
- **Bản chất kỹ thuật**: Trình hiển thị chat IDE khi gặp các thẻ đô-la (`$`, `$$`) kết hợp với ký tự `%`, đơn vị vật lý hoặc ký tự tiếng Việt sẽ tự động kích hoạt parser KaTeX bị lỗi cú pháp ("unclosed math block"), dẫn đến việc toàn bộ giao diện tin nhắn bị vỡ định dạng và hiển thị thô ráp.
- **Quy tắc bắt buộc 100% trong toàn bộ tin nhắn chat với Người dùng**:
  + **CẤM TUYỆT ĐỐI việc sử dụng dấu đô-la (`$`) dưới mọi hình thức trong tin nhắn chat**.
  + Mọi công thức toán học, biến số, tỷ lệ phần trăm và đơn vị vật lý bắt buộc phải được biểu diễn bằng **văn bản thông thường và ký tự Unicode trực quan** (ví dụ: `Delta t = 0.1s`, `Z_calib = alpha * Z_pred + beta`, `v_rel = -d(dist)/dt`, `TTC <= 2.0s`, `15m`, `23 cm`, `20%`, `60%`, `100%`).
  + Chỉ được phép sử dụng công thức KaTeX chuẩn mực bên trong các tệp tài liệu báo cáo `.md` chính thức, tuyệt đối không mang vào khung chat.

### 5.4. Quy Chuẩn Về Đường Dẫn Khả Chuyển & Cơ Sở Xác Thực Khoa Học (Portable Path & Scientific Verification Standard)
- **Không đưa tài liệu nội bộ làm căn cứ xác thực khoa học**:
  + Các kế hoạch nghiên cứu, báo cáo thảo luận nội bộ hay tài liệu tự soạn thảo trong quá trình thực hiện (`reference/*.md`, `implementation_plans/*.md`) chỉ mang tính chất tham khảo nội bộ nhóm, tuyệt đối KHÔNG đưa vào làm nguồn chứng thực (verification source) cho các số liệu hay khẳng định trong tài liệu học thuật.
  + Cơ sở xác thực khoa học chỉ bao gồm:
    1. Nhật ký thực nghiệm nguyên bản (Raw logs, CSV kết quả đo tự thân).
    2. Các bài báo khoa học chính thức đã xuất bản hoặc công bố trên arXiv/hội nghị/tạp chí và bộ chuẩn benchmark chính thống.
- **Quy chuẩn đường dẫn khả chuyển (Portable Paths)**:
  + Tuyệt đối KHÔNG gắn cứng đường dẫn tuyệt đối chứa tên ổ đĩa máy cá nhân (như `e:/...`, `file:///e:/...`, `c:/...`, `d:/...`).
  + Mọi đường dẫn liên kết tệp tin trong repo phải sử dụng đường dẫn gốc dự án `/KLTN-ADAS/...` hoặc đường dẫn tương đối để đảm bảo tài liệu không bị hỏng liên kết (broken links) khi chuyển đổi giữa các môi trường lưu trữ (máy cá nhân khác, Kaggle `/kaggle/working/`, Google Colab, Linux server).


