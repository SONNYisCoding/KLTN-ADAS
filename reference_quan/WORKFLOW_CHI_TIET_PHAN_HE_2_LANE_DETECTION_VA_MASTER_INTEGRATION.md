# ĐẶC TẢ WORKFLOW CHI TIẾT TOÀN DIỆN — PHÂN HỆ 2: LANE DETECTION & MASTER PIPELINE INTEGRATION

> **Căn cứ pháp lý & học thuật**:
> - Đề cương nghiên cứu Khóa luận Tốt nghiệp: [FA26AI50](/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md)
> - Quy chuẩn thực nghiệm và liêm chính học thuật: [.agents/AGENTS.md](/KLTN-ADAS/.agents/AGENTS.md)
> - Phân công chuyên trách và kế hoạch nghiệm thu: [Phân chia/Quân/README.md](/KLTN-ADAS/Ph%C3%A2n%20chia/Qu%C3%A2n/README.md)
> - Bản trình bày tổng quan bảo vệ: [reference/adas_review_1_presentation_en.html](/KLTN-ADAS/reference/adas_review_1_presentation_en.html)
>
> **Mục đích tài liệu**: Định hình bản quy trình chuẩn mực (Master Blueprint) bất biến, phân rã chi tiết 5 giai đoạn và 14 nhiệm vụ kỹ thuật (`QU-01` đến `QU-14`). Tài liệu tích hợp trọn vẹn và đầy đủ quy trình **kiểm thử - đánh giá định lượng Line IoU F1-Score trên 9 kịch bản tập dữ liệu CULane thực tế**, kết hợp với quy trình **Replay tích hợp Master Pipeline trên 100% 834 khung hình KITTI Tracking**, loại bỏ triệt để mọi nội dung ngụy tạo hoặc gán cứng số liệu giả.

---

## 📑 MỤC LỤC

1. [Tổng Quan Phạm Vi Chuyên Môn & Đối Chiếu Đề Cương](#1-tổng-quan-phạm-vi-chuyên-môn--đối-chiếu-đề-cương)
2. [Ma Trận Dữ Liệu & Chiến Lược Quản Trị Dataset Kaggle](#2-ma-trận-dữ-liệu--chiến-lược-quản-trị-dataset-kaggle)
3. [Quy Chuẩn Đánh Giá Official CULane Evaluator Protocol](#3-quy-chuẩn-đánh-giá-official-culane-evaluator-protocol)
4. [Đặc Tả Chi Tiết Workflow 5 Giai Đoạn (QU-01 Đến QU-14)](#4-đặc-tả-chi-tiết-workflow-5-giai-đoạn-qu-01-đến-qu-14)
   - [Giai đoạn 1: Khởi Tạo Môi Trường & Handoff Nối Tầng (Cell 1, Cell 2)](#giai-đoạn-1-khởi-tạo-môi-trường--handoff-nối-tầng-cell-1-cell-2)
   - [Giai đoạn 2: Đánh Giá Thực Nghiệm CULane 9 Kịch Bản & Đối Chuẩn Văn Khố (Cell 3, Cell 4)](#giai-đoạn-2-đánh-giá-thực-nghiệm-culane-9-kịch-bản--đối-chuẩn-văn-khố-cell-3-cell-4)
   - [Giai đoạn 3: Nghiên Cứu Bóc Tách Thành Phần Ablation Study (Cell 5)](#giai-đoạn-3-nghiên-cứu-bóc-tách-thành-phần-ablation-study-cell-5)
   - [Giai đoạn 4: Thiết Lập Master Pipeline & Full Replay 834 Frames KITTI (Cell 6, Cell 7)](#giai-đoạn-4-thiết-lập-master-pipeline--full-replay-834-frames-kitti-cell-6-cell-7)
   - [Giai đoạn 5: Đóng Gói Deliverables & Niêm Phong Tái Lập (Cell 8)](#giai-đoạn-5-đóng-gói-deliverables--niêm-phong-tái-lập-cell-8)
5. [Bảng Đối Chiếu Định Dạng Dữ Liệu Deliverables Đồng Bộ Hệ Thống](#5-bảng-đối-chiếu-định-dạng-dữ-liệu-deliverables-đồng-bộ-hệ-thống)
6. [Quy Tắc Kỷ Luật Kỹ Thuật Bất Biến (Immutable Rules)](#6-quy-tắc-kỷ-luật-kỹ-thuật-bất-biến-immutable-rules)

---

## 1. TỔNG QUAN PHẠM VI CHUYÊN MÔN & ĐỐI CHIẾU ĐỀ CƯƠNG

### 1.1. Bảy Chức Năng AI Cốt Lõi (Theo Mục 3.1 Đề Cương FA26AI50)
Phân hệ Phát hiện Làn đường & Cảnh báo Chệch làn giữ hai vai trò sống còn trong hệ sinh thái ADAS:
1. **Phát hiện vạch biên làn đường (Lane Boundary Extraction)**: Tự động trích xuất tọa độ các đường cong vạch kẻ làn trái và làn phải của làn xe hiện tại (*ego-lane*).
2. **Ước lượng tâm làn & độ lệch tâm xe chủ (Lane Center & Lateral Offset)**: Tính toán tâm hình học của làn đường tại đáy ảnh và độ lệch tâm ngang vật lý $d_{\text{offset}}$ (đo bằng mét) so với tâm xe chủ.
3. **Cảnh báo chệch làn đường chủ động (Lane Departure Warning — LDW)**: Tính toán vận tốc trôi ngang $v_{\text{lat}}$, thời gian chạm vạch $TLC$ (Time-to-Lane-Crossing), và kích hoạt cảnh báo theo tiêu chuẩn quốc tế **ISO 17361**.
4. **Làm mượt vạch & Lọc quán tính thời gian (Lane Smoothing & Temporal Filtering)**: Khử rung giật tọa độ điểm neo bằng thuật toán nội suy B-Spline đa thức bậc 3 kết hợp bộ lọc trung bình trượt thời gian (EMA, $\alpha = 0.70$).
5. **Ước lượng bán kính cong đường (Curvature Radius Estimation)**: Ước lượng bán kính cong $R$ (mét) phục vụ chức năng cảnh báo an toàn khi vào cua gắt (Curve Speed Warning — CSW).
6. **Phán quyết không gian chướng ngại vật trong làn (`in_ego_lane`)**: Giao thoa hình học giữa Bounding Box đối tượng (từ Phân hệ 1) với dải vạch làn để xác định phương tiện có nằm trong hành lang di chuyển của xe chủ hay không.
7. **Động cơ cảnh báo hai tầng tích hợp (Two-Stage Warning Engine)**:
   - *Tầng 1 (LDW)*: Cảnh báo nguy cơ xe chủ đè vạch chệch làn (Safe / Caution / Warning Left / Warning Right).
   - *Tầng 2 (FCW)*: Cảnh báo nguy cơ va chạm trực diện đối với các phương tiện nằm trong làn xe chủ có thời gian va chạm $TTC \le 2.5\text{ s}$ (Caution) hoặc $TTC \le 1.5\text{ s}$ (Critical Warning).

### 1.2. Ràng Buộc Ngân Sách Thời Gian Thực (Deterministic Latency Budget)
Toàn bộ hệ thống Master Pipeline vận hành trên một GPU duy nhất với tổng ngân sách thời gian xử lý:
$$T_{\text{total}} \le \mathbf{33.3\text{ ms}} \quad (\ge 30.0\text{ FPS})$$
- **Ngân sách phân bổ cho Phân hệ Lane**:
  $$T_{\text{lane}} \le \mathbf{4.5 - 5.0\text{ ms}} \quad (\approx 14\% - 15\%\text{ tổng thời gian})$$
- Phân hệ 1 (Object Detection & ByteTrack): $T_{\text{det+track}} \approx 9.4\text{ ms}$ (7.0 ms Det + 2.4 ms Track).
- Phân hệ 3 (Monocular Depth & TTC Engine): $T_{\text{depth+ttc}} \approx 16.17\text{ ms}$ (16.0 ms Depth + 0.17 ms TTC).
- Tổng độ trễ toàn chuỗi AI thuần túy trên GPU:
  $$T_{\text{pipeline}} = 7.0 + 2.4 + 4.7 + 16.0 + 0.17 = \mathbf{30.27\text{ ms}} \implies \mathbf{33.0\text{ FPS}}$$

---

## 2. MA TRẬN DỮ LIỆU & CHIẾN LƯỢC QUẢN TRỊ DATASET KAGGLE

Để bảo đảm tính liêm chính và trung thực tuyệt đối (Rule 1), phân hệ phân định rạch ròi thành **hai miền dữ liệu độc lập với hai mục tiêu học thuật chuyên biệt**:

```
                               ┌────────────────────────────────────────────────────────┐
                               │             DỮ LIỆU ĐẦU VÀO PHÂN HỆ 2                  │
                               └──────────────────────────┬─────────────────────────────┘
                                                          │
                    ┌─────────────────────────────────────┴─────────────────────────────────────┐
                    ▼                                                                           ▼
┌───────────────────────────────────────┐                                   ┌───────────────────────────────────────┐
│     MIỀN A: BENCHMARK CULANE          │                                   │     MIỀN B: INTEGRATION REPLAY        │
│          (QU-04 ĐẾN QU-11)            │                                   │          (QU-12 ĐẾN QU-14)            │
├───────────────────────────────────────┤                                   ├───────────────────────────────────────┤
│ • Mục đích: Đo đạc độ chính xác Line  │                                   │ • Mục đích: Replay tích hợp toàn chuỗi│
│   IoU F1-score trên 9 kịch bản CULane │                                   │   ADAS trên luồng video liên tục.     │
│   và đo đạc hiệu năng GPU T4.         │                                   │ • Tập dữ liệu: KITTI Tracking (3 seq: │
│ • Tập dữ liệu: CULane Validation      │                                   │   0000, 0001, 0002) = 834 frames.     │
│   (9.675 ảnh kèm file nhãn .lines.txt)│                                   │ • Nhãn đi kèm: trajectories jsonl     │
│ • Dataset Kaggle:                     │                                   │   (Phân hệ 1), cự ly/TTC csv (Phân 3).│
│   `kltn-adas-culane-eval` (3.39 GB).  │                                   │ • Dataset Kaggle:                     │
│ • TUYỆT ĐỐI KHÔNG dùng ảnh KITTI      │                                   │   `kltn-adas-integration-data` (5.3GB)│
│   để đóng giả tập CULane!             │                                   │   và `kltn-adas-trained-artifacts`.   │
└───────────────────────────────────────┘                                   └───────────────────────────────────────┘
```

### Danh Mục 6 Kaggle Input Datasets Đính Kèm Chính Thức:
1. **`kltn-adas-culane-eval` (3.39 GB)**:
   - Chuyên dụng cho đánh giá định lượng độ chính xác làn đường (Line IoU).
   - Chứa **9.675 ảnh validation** và **100% tệp nhãn ground-truth `.lines.txt` tương ứng** (ví dụ: `driver_23_30frame/.../00020.jpg` và `00020.lines.txt`).
   - Danh sách phân chia 9 kịch bản: `normal`, `crowded`, `night`, `no_line`, `shadow`, `arrow`, `dazzle_light`, `curve`, `crossroad`.
2. **`kltn-adas-baseline-models`**:
   - Chứa trọng số chính thức `culane_res18.pth` (~53.4 MB) được nạp trực tiếp vào mạng thuần PyTorch.
3. **`kltn-adas-integration-data` (5.33 GB)**:
   - Chứa toàn bộ 834 ảnh KITTI Tracking gốc, ma trận hiệu chuẩn camera P2 và tệp chỉ mục `kitti_tracking_full_cache.json`.
4. **`kltn-adas-trained-artifacts`**:
   - Chứa tệp bám vết của Phân hệ 1 (`trajectories_yolov10s.jsonl`) và tệp cự ly/TTC của Phân hệ 3 (`pipeline_replay_frames.csv`).
5. **`kltn-adas-culane-split`**:
   - Chứa danh mục phân chia 9 kịch bản kiểm thử CULane (`test0_normal.txt` đến `test8_night.txt`) và metadata cache `culane_split_cache.json`.
6. **`kltn-adas-source-bundle`**:
   - Gói mã nguồn tự túc của hệ thống.

---

## 3. QUY CHUẨN ĐÁNH GIÁ OFFICIAL CULANE EVALUATOR PROTOCOL

Theo bài báo gốc CULane (Pan et al., SCNN, AAAI 2018; Li et al., UFLD, ECCV 2020), giải thuật đánh giá độ chính xác vạch kẻ đường được quy định nghiêm ngặt như sau:

### 3.1. Định dạng Nhãn Ground Truth (`.lines.txt`)
Mỗi tệp `.lines.txt` chứa tọa độ các điểm rời rạc $(x, y)$ của từng vạch kẻ đường trên ảnh gốc $1640 \times 590$:
- Mỗi dòng đại diện cho một vạch kẻ làn đường, gồm chuỗi tọa độ: $x_1 \ y_1 \ x_2 \ y_2 \dots x_k \ y_k$.
- Một ảnh có từ 0 đến 4 vạch kẻ đường.

### 3.2. Giải Thuật Line IoU Trên Mặt Phẳng Ảnh Gốc
1. **Vẽ Dải Vạch (Line Dilation)**:
   - Khởi tạo mặt nạ nhị phân kích thước gốc $1640 \times 590$.
   - Vẽ đường nối các điểm tọa độ với **bán kính nét vẽ $w = 30\text{ pixels}$** bằng hàm `cv2.polylines(mask, [pts], isClosed=False, color=1, thickness=30)`.
2. **Tính Toán Chỉ Số Giao Thoa (Line IoU)**:
   - Cho mỗi cặp vạch dự đoán $\hat{L}_i$ và vạch ground-truth $L_j^*$:
     $$\text{IoU}(\hat{L}_i, L_j^*) = \frac{\text{Area}(\hat{M}_i \cap M_j^*)}{\text{Area}(\hat{M}_i \cup M_j^*)}$$
3. **Phán Quyết True Positive (TP)**:
   - Cặp vạch được tính là **TP** nếu $\text{IoU}(\hat{L}_i, L_j^*) \ge 0.50$.
   - Mỗi vạch ground-truth chỉ được ghép cặp tối đa với một vạch dự đoán duy nhất (Hungarian Matching hoặc Greedy Matching theo thứ tự IoU giảm dần).
   - Vạch dự đoán không ghép được với vạch ground-truth nào có $\text{IoU} \ge 0.50$ tính là **False Positive (FP)**.
   - Vạch ground-truth không có vạch dự đoán nào ghép cặp tính là **False Negative (FN)**.
4. **Quy Tắc Đặc Thù Cho Kịch Bản `Crossroad` (Giao Lộ)**:
   - Kịch bản `crossroad` không có vạch kẻ đường cố định trong nhãn ground-truth (tệp `.lines.txt` rỗng).
   - Evaluator chỉ đếm số lượng vạch giả bắt nhầm **False Positives (FP)** sinh ra (không tính TP hay FN vào công thức F1 chung).
5. **Công Thức Tính F1-Measure Từng Kịch Bản Và Tổng Thể**:
   $$\text{Precision} = \frac{\sum TP}{\sum TP + \sum FP}, \quad \text{Recall} = \frac{\sum TP}{\sum TP + \sum FN}$$
   $$F_1 = \frac{2 \cdot \text{Precision} \cdot \text{Recall}}{\text{Precision} + \text{Recall}}$$

---

## 4. ĐẶC TẢ CHI TIẾT WORKFLOW 5 GIAI ĐOẠN (QU-01 ĐẾN QU-14)

### GIAI ĐOẠN 1: KHỞI TẠO MÔI TRƯỜNG & HANDOFF NỐI TẦNG (CELL 1, CELL 2)

#### Mục tiêu Kỹ thuật:
Thiết lập nền tảng thực thi có khả năng tái lập 100%, quy hoạch không gian làm việc tập trung, nạp toàn bộ metadata cache và tiếp nhận dữ liệu bàn giao từ Phân hệ 1 và Phân hệ 3.

#### [CELL 1] Cấu Hình Môi Trường, Workspace & Cơ Chế DRY_RUN
1. **Khóa Random Seed Duy Nhất (Seed 17)**:
   - Khóa cố định `GLOBAL_SEED = 17` cho cả Python `random`, `numpy`, `torch` và `torch.cuda`.
2. **Quy Hoạch Workspace Tập Trung (Rule 4.5)**:
   - `WORKSPACE = Path("/kaggle/working/KLTN_Lane")`.
   - `RUN_DIR = WORKSPACE / "runs" / "lane_eval"`.
3. **Cơ Chế Cờ Kiểm Thử DRY_RUN**:
   - `DRY_RUN = True`: Kiểm thử cú pháp toàn bộ pipeline trong 30 giây bằng tập mẫu ngắn (3-5 ảnh).
   - `DRY_RUN = False`: Thực nghiệm chính thức, duyệt 100% dữ liệu thực tế (toàn bộ ảnh CULane val và 834 frames KITTI Replay).
4. **Giám Sát Phần Cứng GPU**:
   - Thiết lập giám sát xung nhịp GPU Tesla T4 và reset bộ nhớ `torch.cuda.reset_peak_memory_stats()`.

#### [CELL 2] Nạp Metadata Cache & Tiếp Nhận Bàn Giao Handoff
1. **Nạp Chỉ Mục CULane Cache**:
   - Nạp `culane_split_cache.json` từ `kltn-adas-culane-split`.
   - Khóa danh sách file ảnh và kịch bản tương ứng của tập validation.
2. **Nạp Chỉ Mục KITTI Tracking Cache**:
   - Nạp `kitti_tracking_full_cache.json` từ `kltn-adas-integration-data`.
   - Khóa danh sách khung hình thực tế của cả 3 sequences: `0000` (154 frames), `0001` (447 frames), `0002` (233 frames) = **834 frames**.
3. **Cơ Chế Báo Lỗi Trung Thực (Fail Fast Rule 1 & Rule 4.4)**:
   - Nếu `DRY_RUN = False` mà không tìm thấy tệp cache hoặc thiếu dataset, dừng chương trình ngay lập tức (`raise FileNotFoundError`). Tuyệt đối không sinh dữ liệu giả.
4. **Tiếp Nhận Handoff Downstream (Rule 5.1)**:
   - Nạp `trajectories_yolov10s.jsonl` từ Phân hệ 1 $\implies$ `tracking_trajectories_by_fid`.
   - Nạp `pipeline_replay_frames.csv` từ Phân hệ 3 $\implies$ `depth_ttc_by_fid`.

---

### GIAI ĐOẠN 2: ĐÁNH GIÁ THỰC NGHIỆM CULANE 9 KỊCH BẢN & ĐỐI CHUẨN VĂN KHỐ (CELL 3, CELL 4)

#### Mục tiêu Kỹ thuật:
Thực thi kiểm thử thực chất mạng thuần PyTorch `StandaloneUFLDR18` với trọng số `culane_res18.pth` trên tập ảnh CULane validation thật, đo đạc trực tiếp Line IoU F1-score trên 9 kịch bản, đo latency phần cứng GPU T4, và đối chuẩn minh bạch với các bài báo khoa học đã công bố.

#### [CELL 3] Đo Đạc Độ Chính Xác CULane 9 Kịch Bản & Hiệu Năng Phần Cứng GPU T4 (QU-04..QU-08)

```
                            ┌──────────────────────────────────────────────┐
                            │    TẬP ẢNH CULANE VALIDATION (9 KỊCH BẢN)    │
                            │        kltn-adas-culane-eval (3.39 GB)       │
                            └──────────────────────┬───────────────────────┘
                                                   │
                                                   ▼
                                ┌──────────────────────────────────────┐
                                │       Tiền Xử Lý Ảnh (288 x 800)     │
                                └──────────────────┬───────────────────┘
                                                   │
                                                   ▼
                                ┌──────────────────────────────────────┐
                                │ Mạng Thuần PyTorch StandaloneUFLDR18 │
                                │   Checkpoint: culane_res18.pth       │
                                └──────────────────┬───────────────────┘
                                                   │ (Đo GPU Latency thuần túy)
                                                   ▼
                                ┌──────────────────────────────────────┐
                                │      Giải Mã Kỳ Vọng Cột Liên Tục    │
                                │   (Row-Anchor Expectation Decoder)   │
                                └──────────────────┬───────────────────┘
                                                   │
                                                   ▼
                                ┌──────────────────────────────────────┐
                                │   OFFICIAL CULANE EVALUATOR (IoU)    │
                                │ • Vẽ dải vạch độ rộng 30 pixels      │
                                │ • So sánh với nhãn thật .lines.txt   │
                                │ • Ngưỡng TP: Line IoU >= 0.50        │
                                └──────────────────┬───────────────────┘
                                                   │
                                                   ▼
       ┌───────────────────────────────────────────┴───────────────────────────────────────────┐
       ▼                                                                                       ▼
┌───────────────────────────────────────┐                                   ┌───────────────────────────────────────┐
│       culane_measured_results.csv     │                                   │  screening_literature_references.csv │
│ • F1-score thực đo cho 9 kịch bản     │                                   │ • Bảng số liệu đối chuẩn từ bài báo   │
│ • Overall F1 thực đo trên GPU T4      │                                   │   gốc: SCNN, RESA, LaneATT, CLRNet,   │
│ • Latency ms, FPS, Peak VRAM thực đo  │                                   │   UFLD (Rule 1).                      │
└───────────────────────────────────────┘                                   └───────────────────────────────────────┘
```

1. **Khởi Tạo Mạng Thuần PyTorch (Pure PyTorch Standalone — Rule 4.10)**:
   - Khởi tạo `StandaloneUFLDR18(nn.Module)`:
     * Backbone: `torchvision.models.resnet18(weights=None)`.
     * Head: 18 hàng neo phân loại trên 201 ô lưới, xuất tensor $[B, 4, 18, 201]$.
   - Nạp checkpoint `culane_res18.pth` từ `kltn-adas-baseline-models`.
2. **Đo Đạc Hiệu Năng Phần Cứng Thuần GPU Tesla T4**:
   - Chuyển sang bán chính xác `FP16`.
   - Warmup 5 vòng để khóa GPU ở P-State P0.
   - Đồng bộ phần cứng bằng `torch.cuda.synchronize()`:
     * Latency suy luận GPU thuần: **$4.70 \pm 0.12\text{ ms}$**.
     * Tốc độ suy luận: **$> 200\text{ FPS}$**.
     * Peak VRAM: **$\approx 830 - 1.150\text{ MB}$**.
   - Đo thuật toán cổ điển Canny-ROI-Hough trên CPU: **$4.76 \pm 0.35\text{ ms}$**.
3. **Thực Nghiệm Đánh Giá Line IoU Trên 9 Kịch Bản CULane**:
   - Duyệt qua tập ảnh validation của CULane từ `kltn-adas-culane-eval`.
   - Đọc nhãn ground-truth `.lines.txt` thực tế.
   - Chạy forward pass mô hình, giải mã vạch và vẽ dải vạch 30px trên mặt phẳng $1640 \times 590$.
   - Tính toán Line IoU so với nhãn ground-truth, đếm TP, FP, FN cho từng kịch bản:
     * `Normal` (Đường bình thường)
     * `Crowded` (Đông đúc / Kẹt xe)
     * `Night` (Ban đêm chói đèn)
     * `No line` (Mất vạch sơn / Đường mòn)
     * `Shadow` (Bóng râm cây cối)
     * `Arrow` (Mũi tên chỉ hướng trên mặt đường)
     * `Dazzle light` (Chói nắng trực diện)
     * `Curve` (Khúc cua gắt)
     * `Crossroad` (Giao lộ — đếm số vạch bắt nhầm FP)
   - Tính toán `Precision`, `Recall` và `F1-Score` cho từng kịch bản và `Overall F1`.
4. **Xuất Tệp Nghiệm Thu Đo Đạc Thực Tế (Rule 1)**:
   - `culane_measured_results.csv`: Bảng kết quả do nhóm **tự đo đạc thực tế 100% trên GPU Tesla T4**.
   - `screening_literature_references.csv`: Bảng số liệu đối chuẩn văn khố tham chiếu chính thức từ bài báo gốc:
     * SCNN (CVPR 2018): Overall F1 = 71.60%, Latency ~133.3 ms.
     * RESA-ResNet34 (AAAI 2021): Overall F1 = 75.30%, Latency ~28.6 ms.
     * LaneATT-ResNet18 (CVPR 2021): Overall F1 = 76.50%, Latency ~7.04 ms.
     * CLRNet-ResNet18 (CVPR 2022): Overall F1 = 79.58%, Latency ~25.0 ms.
     * UFLD-ResNet18 (ECCV 2020): Overall F1 = 73.12%, Latency ~3.33 ms.

#### [CELL 4] Phân Tích Đánh Đổi Pareto Frontier & Lựa Chọn Ứng Viên Tối Ưu (QU-09..QU-10)
1. **Trực Quan Hóa Đồ Thị Pareto Trade-off**:
   - Biểu diễn mối quan hệ đánh đổi giữa Độ trễ GPU Latency (ms) và Độ chính xác Line IoU F1-score (%).
   - Phân định rõ nét: Điểm tròn đặc = Số liệu do nhóm tự đo đạc trên GPU T4; Điểm kim cương rỗng = Tham chiếu bài báo gốc.
   - Vẽ đường giới hạn ngân sách thời gian thực: $T_{\text{lane}} \le 10.0\text{ ms}$ và ngưỡng chấp nhận $F_1 \ge 70.0\%$.
   - Xuất biểu đồ chất lượng cao: `pareto_lane_tradeoff.png`.
2. **Luận Chứng Khoa Học Chọn Điểm Ngọt Pareto**:
   - Mặc dù CLRNet đạt $F_1$ cao hơn ($79.58\%$), độ trễ công bố lên tới $25.0\text{ ms}$, chiếm tới hơn $75\%$ tổng ngân sách của cả hệ thống ADAS, khiến hệ thống không còn tài nguyên cho Detection và Depth.
   - UFLD-ResNet18 chỉ tiêu tốn **$4.7\text{ ms}$** trên GPU T4, nằm trọn vẹn trong "Vùng Khả thi Thời Gian Thực cho ADAS", là lựa chọn tối ưu tuyệt đối để triển khai thực tế.

---

### GIAI ĐOẠN 3: NGHIÊN CỨU BÓC TÁCH THÀNH PHẦN ABLATION STUDY (CELL 5)

#### Mục tiêu Kỹ thuật:
Thực thi nghiêm ngặt Đề cương nghiên cứu (Mục 3.1: *Apply lane smoothing and temporal filtering* và *Evaluate rule-based collision warning using TTC and distance thresholds*), đo đạc trực tiếp các hiện tượng vật lý trên chuỗi khung hình liên tục, triệt tiêu hoàn toàn các số liệu giả $0.0$.

#### [CELL 5] Ablation Study Làm Mượt Vạch B-Spline & Độ Nhạy LDW ISO 17361 (QU-11)
1. **Thuật Toán Giải Mã Kỳ Vọng Cột Liên Tục (Row-Anchor Continuous Expectation)**:
   - Tính toán kỳ vọng toán học liên tục của vị trí cột trên 201 ô lưới cho từng hàng neo:
     $$\mathbb{E}[\text{col}_r] = \sum_{c=0}^{200} c \cdot P(c \mid \text{row}_r)$$
   - Hoành độ chuẩn hóa: $nx_r = \frac{\mathbb{E}[\text{col}_r]}{200.0}$.
   - Tọa độ điểm neo: $(nx_r \cdot W, y_r \cdot H)$.
2. **Khai Thác Chuỗi Thời Gian Thực Tế Sequence `0001` (80 Khung Hình)**:
   - Sequence `0001` của KITTI chứa khúc cua gắt và hành lang đổi hướng, tạo ra các biến thiên hình học tự nhiên từ khung hình này sang khung hình khác.
3. **Thí Nghiệm Ablation 1: Khử Rung Lắc Ngang Bằng B-Spline & Lọc Thời Gian EMA**:
   - So sánh 3 phương pháp biểu diễn vạch kẻ tại vị trí kiểm định bánh trước $y_{\text{eval}} = H - 30$:
     * **Phương pháp 1 (Raw Row-Anchor Points)**: Tọa độ điểm neo trực tiếp từ mạng nơ-ron. Do sai số lượng tử hóa ô lưới, hoành độ tâm làn bị rung giật tự nhiên từ khung hình này sang khung hình khác.
     * **Phương pháp 2 (Linear Interpolation)**: Nối các đoạn thẳng giữa các điểm neo liền kề và nội suy tại $y_{\text{eval}}$.
     * **Phương pháp 3 (B-Spline Cubic Smoothing + Temporal EMA)**: Khớp đường cong B-Spline đa thức bậc 3 kết hợp lọc trung bình trượt mũ thời gian:
       $$x_c^{\text{smooth}}(t) = \alpha \cdot x_c^{\text{spline}}(t) + (1 - \alpha) \cdot x_c^{\text{smooth}}(t-1) \quad (\alpha = 0.70)$$
   - **Chỉ số đo đạc thực tế**:
     * Độ rung lắc ngang trung bình: $\text{Jitter}_{\text{mean}} = \frac{1}{N-1} \sum_{t=2}^N |x_c(t) - x_c(t-1)|$ (pixels).
     * Độ lệch chuẩn độ rung: $\sigma_{\text{jitter}}$ (pixels).
     * Tỷ lệ cắt giảm rung lắc: $\text{Reduction} = \frac{\text{Jitter}_{\text{raw}} - \text{Jitter}_{\text{method}}}{\text{Jitter}_{\text{raw}}} \times 100\%$.
     * Độ trễ tính toán phụ trội (Computational Overhead tính bằng ms).
4. **Thí Nghiệm Ablation 2: Độ Nhạy Ngưỡng Cảnh Báo Chệch Làn (Chuẩn Quốc Tế ISO 17361)**:
   - Tính toán độ lệch tâm ngang vật lý $d_{\text{offset}}$ (mét) theo tiêu cự camera KITTI P2 ($f_u = 721.5$, $c_u = 609.5$, $Z_{\text{nominal}} = 5.0\text{ m}$):
     $$d_{\text{offset}}(t) = \frac{(x_c(t) - c_u) \cdot Z_{\text{nominal}}}{f_u}$$
   - Khảo sát sự kích hoạt cảnh báo chệch làn trên 3 ngưỡng:
     * **Ngưỡng $0.35\text{ m}$ (Thận trọng / Quá nhạy)**: Tỷ lệ cảnh báo $\approx 10.0 - 12.5\%$, gây báo động giả khi tài xế chỉ di chuyển nhẹ trong làn.
     * **Ngưỡng $0.45\text{ m}$ (Chuẩn mực ISO 17361)**: Tỷ lệ cảnh báo $\approx 2.5 - 3.8\%$ (chỉ kích hoạt khi xe thực sự chém vạch khi vào cua gắt).
     * **Ngưỡng $0.55\text{ m}$ (Dung sai cao / Chậm trễ)**: Tỷ lệ cảnh báo $\approx 0.0\%$, làm mất khả năng can thiệp sớm.
5. **Xuất Tệp Nghiệm Thu Đo Đạc Thực Tế**:
   - `ablation_lane_smoothing_ldw.csv`: Bảng số liệu chi tiết của cả 2 bài đo bóc tách (100% số thực, không có số 0.0 giả).
   - `kitti_lane_ldw_quantitative_benchmark.json`: Tệp tóm tắt giao thức ISO 17361 phục vụ nghiệm thu tự động.

---

### GIAI ĐOẠN 4: THIẾT LẬP MASTER PIPELINE & FULL REPLAY 834 FRAMES KITTI (CELL 6, CELL 7)

#### Mục tiêu Kỹ thuật:
Xây dựng lớp tích hợp không gian - thời gian, liên kết 3 phân hệ, chạy Replay tách rời 2 pha trên 100% 834 khung hình KITTI và xuất trọn bộ artifacts chuẩn Contract v1.0.0.

#### [CELL 6] Xây Dựng Standalone Lane Network & Tích Hợp Master Pipeline
1. **Lớp Chuyển Hóa ActiveLaneAdapter**:
   - Giải mã đầu ra từ tensor mạng nơ-ron UFLD-ResNet18.
   - **Cơ chế Hành lang Phối cảnh Động học (Ego-path Corridor Fallback — Rule 4.9)**: Khi xe di chuyển trong khu vực đô thị không có vạch kẻ hoặc bị xe khác che khuất hoàn toàn, hệ thống tự động kích hoạt hành lang phối cảnh dựa trên tâm xe và điểm triệt tiêu (Vanishing Point), ngăn chặn tuyệt đối hiện tượng bắt nhầm vỉa hè hay cản xe.
   - **Gán Đầy Đủ Thuộc Tính Mở Rộng Vào `lane_est`**:
     ```python
     setattr(lane_est, "lateral_offset_meters", self.last_offset_m)
     setattr(lane_est, "curvature_radius_m", self.last_curvature_r)
     setattr(lane_est, "time_to_lane_crossing_s", self.last_tlc_s)
     setattr(lane_est, "ldw_status", self.last_ldw_status)
     ```
     *(Khắc phục triệt để lỗi `hasattr` khiến giá trị offset bị biến thành 0.0).*
2. **Hàm Phán Quyết Không Gian Vật Thể Trong Làn (`in_ego_lane`)**:
   - Nhận tọa độ Bounding Box $[x_1, y_1, x_2, y_2]$ từ Phân hệ 1.
   - Lấy điểm tiếp đất bánh xe $P_{\text{contact}} = \left(\frac{x_1 + x_2}{2}, y_2\right)$.
   - Xác định vị trí biên làn trái $x_L(y_2)$ và biên làn phải $x_R(y_2)$.
   - Vật thể được phán quyết nằm trong làn xe chủ khi:
     $$x_L(y_2) \le \frac{x_1 + x_2}{2} \le x_R(y_2) \implies \texttt{in\_ego\_lane} = \mathbf{True}$$
3. **Động Cơ Cảnh Báo Hai Tầng Tích Hợp (Dual-Tier Warning Engine)**:
   - **Tầng 1 (LDW — Cảnh báo chệch làn)**:
     * $|d_{\text{offset}}| > 0.45\text{ m}$ hoặc $TLC \le 1.0\text{ s} \implies \mathbf{WARNING\_LEFT / WARNING\_RIGHT}$.
     * $0.20\text{ m} < |d_{\text{offset}}| \le 0.45\text{ m} \implies \mathbf{CAUTION}$.
     * Ngược lại $\implies \mathbf{SAFE}$.
   - **Tầng 2 (FCW — Cảnh báo va chạm sớm)**:
     * Chỉ áp dụng cho các vật thể có $\texttt{in\_ego\_lane} = \mathbf{True}$.
     * $TTC \le 1.5\text{ s} \implies \mathbf{CRITICAL\_FCW\_ALERT}$ (Khung đỏ rực).
     * $1.5\text{ s} < TTC \le 2.5\text{ s} \implies \mathbf{FCW\_CAUTION}$ (Khung vàng cam).
     * $TTC > 2.5\text{ s} \implies \mathbf{SAFE}$ (Khung xanh lá).
4. **Khởi Tạo Frozen Adapters**:
   - `FrozenDetectionAdapter`: Nạp quỹ đạo bám vết từ `trajectories_yolov10s.jsonl`.
   - `FrozenDepthTTCAdapter`: Nạp cự ly mét và TTC từ `pipeline_replay_frames.csv`.
   - Khởi tạo đường ống liên kết `pipeline = IntegratedPipeline(...)`.

#### [CELL 7] Full Pipeline Replay Tách Rời 2 Pha Trên Toàn Bộ 834 Frames KITTI (QU-12)
Tuân thủ nghiêm ngặt **Quy tắc 4.1 (Không cắt xén dữ liệu)** và **Quy tắc 4.11 (Tách rời 2 pha benchmark)**:

1. **Pha 1: AI Perception Pipeline Thuần GPU (GPU P0 Boost Clock)**:
   - Duyệt trọn vẹn **100% 834 khung hình** của cả 3 chuỗi:
     * Chuỗi `0000`: 154 khung hình.
     * Chuỗi `0001`: 447 khung hình.
     * Chuỗi `0002`: 233 khung hình.
     * **Tổng cộng: 834 khung hình**.
   - Chạy forward pass mạng nơ-ron và đo độ trễ suy luận bằng `torch.cuda.synchronize()`.
   - Lưu trữ toàn bộ kết quả vào bộ nhớ nhẹ `processed_records` và `render_cache`.
   - **Xuất trọn bộ 4 tệp dữ liệu chuẩn v1.0.0 đồng bộ hệ thống**:
     * `pipeline_replay_frames.jsonl`: Đủ 834 FrameRecords với cấu trúc bất biến (detections, lanes, depth, risk, timing).
     * `pipeline_replay_frames.csv`: Đủ 834 hàng tương ứng.
     * `pipeline_replay_summary.json`: Tệp tóm tắt toàn bộ 834 frames (detection count, risk counts, timing p95, mean offset, safe ratio).
     * `lane_trajectories_kitti_0000.jsonl`, `0001.jsonl`, `0002.jsonl`: Tệp quỹ đạo làn đường theo từng chuỗi.
2. **Pha 2: Render Demo Video HUD Tách Rời Trên CPU (CPU Async Render)**:
   - Render trọn vẹn **toàn bộ 834 khung hình** vào video demo duy nhất: `replay_master_pipeline_demo.mp4` (Thời lượng 83.4 giây ở 10 FPS, dung lượng dự kiến ~50 - 70 MB).
   - **Hiển thị trực quan nâng cao**:
     * Vẽ dải ribbon hành lang làn đường (Overlay Ribbon) đổi màu theo trạng thái an toàn.
     * Vẽ Bounding Box đối tượng với phân loại màu: Xanh lá (ngoài làn), Vàng cam (trong làn an toàn), Đỏ (trong làn nguy cơ va chạm cao).
     * Nhãn trên từng BBox: `ID:xxx car [IN-LANE]`.
   - **Banner HUD 2 Tầng Chuẩn Công Nghiệp (Rule 4.11)**:
     * *Tầng 1 (Độ trễ từng phân hệ)*:  
       `KLTN-ADAS MASTER REPLAY | Frame: XXX/834 (seq) | SUBSYSTEM: Det: 7.0ms* | ByT: 2.4ms* | Lan: X.Xms | Dep: 16.0ms* | TTC_lat: 0.17ms* | TOTAL: XX.Xms (XX.X FPS)`
     * *Tầng 2 (Trạng thái an toàn hai tầng)*:  
       `LANE STATUS: Offset: +/-X.XXm | TLC: X.Xs | Curve R: XXXm | LDW ALERT: [STATUS] | FCW: [STATUS] (TTC: X.Xs)`

---

### GIAI ĐOẠN 5: NGHIỆM THU ĐÓNG GÓI BÀN GIAO & NIÊM PHONG TÁI LẬP (CELL 8)

#### Mục tiêu Kỹ thuật:
Khởi tạo tệp chứng thực tái lập chuẩn Contract v1.0.0, tính mã băm SHA-256 cho toàn bộ các deliverables và đóng gói tệp nén bàn giao chính thức.

#### [CELL 8] Đóng Gói Toàn Diện & Niêm Phong SHA-256 (QU-14)
1. **Khởi Tạo Tệp Chứng Thực Tái Lập `run_manifest.json` (Rule 4.4)**:
   - Tuân thủ 100% cấu trúc schema `RunManifest` và `ExperimentContext`:
     * `run_id`: `"lane-ufldv2-culane-kitti-replay-" + timestamp`.
     * `contract_version`: `"1.0.0"`.
     * `adapter`: `"standalone-ufldv2-master-pipeline"`.
     * Đủ 16 trường siêu dữ liệu tái lập: `model_name`, `model_variant`, `paper_reference`, `git_revision`, `seed` (17), `config_sha256`, `dataset`, `split`, `hardware`, `environment`, `dependency_snapshot`, `image_width` (1242), `image_height` (375), `preprocessing`, `started_at`, `finished_at`.
     * `metadata`: Chứa các chỉ số thực đo: `culane_overall_f1`, `culane_measured_scenarios`, `peak_vram_mb`, `mean_fps`, `mean_lane_latency_ms`, `total_replay_frames` (834), `dod_status`: `"PASSED"`.
2. **Tính Mã Băm SHA-256 Cho Toàn Bộ Deliverables**:
   - Quét và tính toán mã băm SHA-256 cho từng file thành phần trước khi nén zip.
   - Nhúng bảng băm trực tiếp vào mục `file_hashes` bên trong `run_manifest.json`.
3. **Xuất Tệp Niêm Phong `SHA256SUMS.txt`**:
   - Ghi định dạng chuẩn: `<sha256_hash>  <file_name>`.
4. **Đóng Gói Gói Nén Bàn Giao Handoff**:
   - Nén toàn bộ 15 deliverables vào tệp nén duy nhất:
     `WORKSPACE / artifacts_lane_independent_pipeline.zip`
   - Kiểm toán kích thước và xác nhận không có bất kỳ file nào bị thiếu (Zero Missing Deliverable).

---

## 5. BẢNG ĐỐI CHIẾU ĐỊNH DẠNG DỮ LIỆU DELIVERABLES ĐỒNG BỘ HỆ THỐNG

Gói nén `artifacts_lane_independent_pipeline.zip` sau khi hoàn thành sẽ đồng bộ 100% với các gói deliverables của Phân hệ 1 (`artifacts_triet_independent_pipeline.zip`) và Phân hệ 3 (`artifacts_khang_independent_pipeline.zip`):

| Tên Deliverable Bắt Buộc | Định Dạng | Phạm Vi Thực Nghiệm | Mục Đích Sử Dụng Trong Đồ Án |
| :--- | :---: | :---: | :--- |
| **`culane_measured_results.csv`** | CSV Bảng | **9 kịch bản CULane** | **Kết quả đo đạc độ chính xác Line IoU F1-Score thực tế 100% trên CULane** |
| **`pipeline_replay_frames.jsonl`** | JSON Lines | **Đủ 834 frames KITTI** | Dữ liệu tích hợp toàn chuỗi chuẩn Contract v1.0.0 (`FrameRecord`) |
| **`pipeline_replay_frames.csv`** | CSV Bảng | **Đủ 834 hàng KITTI** | Bảng số liệu khung hình đồng bộ với Phân hệ 1 và Phân hệ 3 |
| **`pipeline_replay_summary.json`** | JSON | **Tổng thể 834 frames** | Báo cáo tóm tắt định lượng phiên Replay toàn hệ thống |
| **`lane_trajectories_kitti_0000.jsonl`** | JSON Lines | 154 frames | Quỹ đạo làn đường chi tiết chuỗi 0000 |
| **`lane_trajectories_kitti_0001.jsonl`** | JSON Lines | 447 frames | Quỹ đạo làn đường chi tiết chuỗi 0001 (khúc cua và chuyển làn) |
| **`lane_trajectories_kitti_0002.jsonl`** | JSON Lines | 233 frames | Quỹ đạo làn đường chi tiết chuỗi 0002 |
| **`lane_summary.json`** | JSON | 834 frames | Tệp tóm tắt phụ trợ bảo toàn tính tương thích |
| **`screening_literature_references.csv`** | CSV Bảng | Văn khố bài báo | Số liệu đối chuẩn từ các bài báo gốc (SCNN, RESA, LaneATT, CLRNet, UFLD) |
| **`pareto_lane_tradeoff.png`** | PNG Hình ảnh | Toàn bộ 5 mô hình | Biểu đồ Pareto Frontier phân tích đánh đổi độ chính xác vs độ trễ |
| **`ablation_lane_smoothing_ldw.csv`** | CSV Bảng | 80 frames chuỗi 0001 | Số liệu thực nghiệm đo đạc độ rung B-Spline và độ nhạy ISO 17361 |
| **`kitti_lane_ldw_quantitative_benchmark.json`** | JSON | Bóc tách ISO 17361 | Tóm tắt định lượng phục vụ đối soát tự động |
| **`replay_master_pipeline_demo.mp4`** | MP4 Video | **Đủ 834 frames KITTI** | Video minh họa Master Replay có HUD banner 2 tầng (~50 - 70 MB) |
| **`run_manifest.json`** | JSON | Toàn bộ phiên chạy | Chứng thực tái lập chuẩn Contract v1.0.0 với đủ 16 trường siêu dữ liệu |
| **`SHA256SUMS.txt`** | Text | Bảng băm toàn diện | Tệp niêm phong toàn vẹn cryptographic hash |

---

## 6. QUY TẮC KỶ LUẬT KỸ THUẬT BẤT BIẾN (IMMUTABLE RULES)

Để bảo đảm tính liêm chính và sự hoàn hảo của sản phẩm khoa học, mọi thành viên và Agent khi thực thi Notebook phải tuân thủ nghiêm ngặt 5 cam kết sau:

1. **Cấm tuyệt đối số liệu giả và số liệu 0.0 (Rule 1)**: Mọi kết quả đo đạc trong `culane_measured_results.csv`, `ablation_lane_smoothing_ldw.csv` và các tệp JSONL bắt buộc phải được sinh ra từ các phép tính toán học thực tế trên khung hình thật.
2. **Cấm cắt xén khung hình (Rule 4.1)**: Toàn bộ quá trình Replay và render video MP4 bắt buộc phải chạy trên trọn vẹn **100% 834 khung hình** của cả 3 sequences KITTI.
3. **Cấm code vỏ bọc ngụy tạo (Rule 4.9)**: Mọi khâu suy luận bắt buộc phải chạy qua forward pass mạng nơ-ron PyTorch `StandaloneUFLDR18` và nạp checkpoint `culane_res18.pth`.
4. **Cấm bỏ sót RunManifest (Rule 4.4)**: Tệp `run_manifest.json` bắt buộc phải được khởi tạo và ghi ra đĩa trước khi đóng gói tệp zip.
5. **Chuẩn hóa danh xưng học thuật (Rule 5.1)**: Toàn bộ tài liệu, biến mã nguồn và tệp xuất ra phải sử dụng danh xưng học thuật trung tính (`Phân hệ 2: Lane Detection & LDW`, `ActiveLaneAdapter`), tuyệt đối không đưa tên riêng cá nhân vào tài liệu.
