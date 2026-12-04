# THIẾT KẾ CHI TIẾT NOTEBOOK ĐỐI CHỨNG ĐỒNG GPU: YOLOPv2, HYBRIDNETS & YOLOPX TRÊN NVIDIA TESLA T4 (KAGGLE)

> **Mã tài liệu**: `THIET_KE_NOTEBOOK_BENCHMARK_YOLOPV2_HYBRIDNETS_YOLOPX_T4`  
> **Đối tượng triển khai**: `/KLTN-ADAS/notebooks/benchmark_yolopv2_hybridnets_t4.ipynb`  
> **Kế hoạch liên kết**: [implementation_plan_yolopv2_hybridnets_t4_benchmark.md](/KLTN-ADAS/implementation_plans/implementation_plan_yolopv2_hybridnets_t4_benchmark.md)  
> **Mục tiêu khoa học**: Thực thi đối chứng trực tiếp **3 hệ thống ADAS đa nhiệm chính thống** gồm **YOLOPv2** (2022, anchor-based), **HybridNets** (2022, anchor-based) và **YOLOPX** (*Pattern Recognition*, Q1, 2024, anchor-free) trên **cùng GPU NVIDIA Tesla T4** và **100% toàn bộ 21/21 chuỗi KITTI Tracking (`8,008` khung hình)** nhằm chuyển đổi bảng so sánh cấp hệ thống (`Table 10` & `Figure 9` của bài báo) từ số liệu trích dẫn `[Ref]` sang số liệu thực đo đồng phần cứng `[Measured T4]`.  
> **Cơ sở đối chiếu hệ thống đề xuất (`v6.0`)**: Nạp trực tiếp từ `/KLTN-ADAS/Research_paper/data/q2_scientific_benchmark_report.json` (`Mean AI = 25.98 ms / 38.50 FPS`, `P95 = 29.52 ms`, `Peak VRAM = 1,738.88 MB`, `Car Only MOTA = 58.57%`, `Adjacent-Lane False FCW Suppression = 98.73%`).

---

## MỤC LỤC
1. [Phân Tích Trở Ngại Kỹ Thuật Trên Kaggle (PyTorch 2.x + CUDA 12.x) & Cách Xử Lý](#1-phân-tích-trở-ngại-kỹ-thuật-trên-kaggle-pytorch-2x--cuda-12x--cách-xử-lý)
2. [Hai Cái Bẫy Phương Pháp Luận Q1 & Giao Thức Đối Chứng Công Bằng](#2-hai-cái-bẫy-phương-pháp-luận-q1--giao-thức-đối-chứng-công-bằng)
3. [Danh Mục Công Việc & Hợp Đồng Artifact Niêm Phong](#3-danh-mục-công-việc--hợp-đồng-artifact-niêm-phong)
4. [Thiết Kế Chi Tiết Kiến Trúc Notebook (`Cell 0` -> `Cell 9`)](#4-thiết-kế-chi-tiết-kiến-trúc-notebook-cell-0---cell-9)
5. [Nhật Ký Tinh Chỉnh Thực Chiến (Iteration & Debug Log)](#5-nhật-ký-tinh-chỉnh-thực-chiến-iteration--debug-log)
6. [Kết Quả Thực Nghiệm Chính Thức Đồng GPU Tesla T4 (21/21 Chuỗi, 8,008 Khung) & Phân Tích Phản Biện Q1](#6-kết-quả-thực-nghiệm-chính-thức-đồng-gpu-tesla-t4-2121-chuỗi-8008-khung--phân-tích-phản-biện-q1)
7. [Mã Nguồn Đầy Đủ 11 Cell Code (`benchmark_yolopv2_hybridnets_t4.ipynb`)](#7-mã-nguồn-đầy-đủ-11-cell-code-kltn-adasnotebooksbenchmark_yolopv2_hybridnets_t4ipynb)

---

## 1. PHÂN TÍCH TRỞ NGẠI KỸ THUẬT TRÊN KAGGLE (PYTORCH 2.x + CUDA 12.x) & CÁCH XỬ LÝ

Môi trường Kaggle hiện hành sử dụng **Python 3.10–3.12, PyTorch 2.x, CUDA 12.x, NumPy 1.26/2.x**, trong khi cả `YOLOPv2` (2022) và `HybridNets` (2022) đều được phát triển trong kỷ nguyên PyTorch 1.10–1.12. Bảng dưới đây tổng hợp toàn bộ trở ngại thực tế và phương án xử lý bắt buộc trước khi chạy 8,008 khung:

| Thành phần | Nguồn Chính Thức & SHA-256 Đã Xác Thực | Phát Hiện Thực Tế Khi Nội Soi Mã Nguồn & Checkpoint | Giải Pháp Kỹ Thuật Triển Khai trong Notebook |
| :--- | :--- | :--- | :--- |
| **YOLOPv2** (`CAIC-AD/YOLOPv2`) | `https://github.com/CAIC-AD/YOLOPv2/releases/download/V0.0.1/yolopv2.pt` *(chú ý chữ `V` hoa)*<br>• Dung lượng: `156,380,200 B` (`149.14 MB`)<br>• `SHA-256`: `f2a8c8374203ae3e...1627f1f8c` | 1. Xác nhận là **TorchScript archive** (`1,154` mục zip, có `code/`), nạp qua `torch.jit.load`.<br>2. **Phát hiện lỗi cắt cứng `12:372` trong `utils/utils.py`**: `LoadImages` của repo gốc ép resize ảnh về `1280 x 720` trước khi letterbox, và `driving_area_mask(seg)` cắt cứng `seg[:, :, 12:372, :]` (`scale_factor=2`). Nếu áp nguyên bản lên ảnh KITTI `1242 x 375` sẽ cắt lệch hoàn toàn mặt nạ đường!<br>3. `demo.py` tách rõ 3 pha: `model(img)` (`inf_time`), `split_for_trace_model` (`waste_time`), và `non_max_suppression` (`nms_time`). | 1. Nạp chuẩn qua `torch.jit.load(weight_path, map_location="cuda").eval()` và bật `.half()` (fallback `torch.amp.autocast("cuda", dtype=torch.float16)` nếu TorchScript lỗi kiểu).<br>2. **Thay thế hàm cắt cứng `12:372`**: Tự tính động `(pad_top, pad_bottom, pad_left, pad_right)` từ `letterbox(bgr_img, new_shape=640, auto=True, stride=32)`, cắt đúng vùng `seg[:, :, pad_top:H-pad_bottom, pad_left:W-pad_right]` rồi resize về `(375, 1242)`.<br>3. Đo đầy đủ cả `forward + split_for_trace_model + NMS + mask unpad/resize`. |
| **HybridNets** (`datvuthanh/HybridNets`) | `https://github.com/datvuthanh/HybridNets/releases/download/v1.0/hybridnets.pth`<br>• Dung lượng: `54,732,155 B` (`52.20 MB`)<br>• `SHA-256`: `b11271048773051c...761c2678e` | 1. Xác nhận là **PyTorch zip `state_dict`** (`1,504` mục zip, không chứa `code/`).<br>2. **Phát hiện lỗi import dây chuyền trong `encoders/__init__.py`**: Dù `HybridNetsBackbone(compound_coef=3)` chỉ dùng `efficientnet-b3` (`efficientnet_pytorch`), tệp `encoders/__init__.py` lại import vô điều kiện cả 18 bộ mã hóa (`pretrainedmodels`, `timm_resnest`, `timm_universal`...) gây sập trên `timm >= 0.9` của Kaggle.<br>3. `projects/bdd100k.yml` xác nhận chính thức: `obj_list: ['car']` (`obj_combine: ['car', 'bus', 'truck', 'train']`), `seg_list: ['road', 'lane']` (`MULTICLASS_MODE`: `0=bg, 1=road, 2=lane`), `anchors_scales: [2**0, 2**0.70, 2**1.32]`, `anchors_ratios: [(0.62, 1.58), (1.0, 1.0), (1.58, 0.62)]`.<br>4. `backbone.py` hỗ trợ sẵn cờ `onnx_export=True` (`set_swish(memory_efficient=False)`). | 1. **Không chạy** `pip install -r requirements.txt` cũ; chỉ cài `efficientnet_pytorch` (`pip install --no-deps efficientnet-pytorch`).<br>2. **Vá sạch `encoders/__init__.py`** (hoặc nạp trực tiếp `efficient_net_encoders`) và truyền `weights=None` cho `get_encoder('efficientnet-b3', weights=None)` vì ngay sau đó nạp toàn bộ `hybridnets.pth` bằng `torch.load(..., weights_only=False)` — vừa loại bỏ hoàn toàn phụ thuộc `timm`/`pretrainedmodels`, vừa tránh tải thừa trọng số ImageNet.<br>3. Giữ đúng bộ `anchors_scales`, `anchors_ratios`, `mean/std` ImageNet và giải mã `seg_mask` (`class 1 = drivable area`) có cắt động `pad_h, pad_w`. |
| **YOLOPX** (`jiaoZ7688/YOLOPX`, *Pattern Recognition* Q1, 2024) | Google Drive chính thức từ `README.md` (`id=1dlwaElu0dQQdoEeJkuP2LKGx1TSCjE-z`, `yolopx_epoch-195.pth`)<br>• Dung lượng: `396,551,195 B` (`378.18 MB`, chứa cả optimizer state)<br>• `SHA-256`: `52e989dc3d15c9e4...b8633de58` | 1. Xác nhận là **PyTorch zip checkpoint** (`1,856` mục zip, không chứa `code/`), cấu trúc khóa cấp cao gồm `'epoch'`, `'model'`, `'state_dict'` (`model.0.layer_1.0.conv.weight`, lưu trên `cuda:0`).<br>2. **Thuần PyTorch (`ELANNet + PaFPNELAN + YOLOXHead` anchor-free, `32.9M` tham số, `nc=1`)**: KHÔNG có toán tử CUDA/C++ biên dịch riêng (`DCNv2`/`mmcv`); hỗ trợ sẵn `model.fuse()` (`Conv+BN` + `RepConv`).<br>3. **Phát hiện 2 bẫy ẩn**: (a) `lib/models/YOLOX_Head_scales_noshare.py` dòng 6 có `from loguru import logger` không dùng nhưng **thiếu trong `requirements.txt`**; (b) `tools/demo.py` dòng 52 gọi `torch.load` thiếu `weights_only=False` (sẽ lỗi trên PyTorch 2.6+).<br>4. **Ưu điểm trên KITTI**: `tools/demo.py` dùng `RGB + ImageNet Normalize` (`mean=(0.485,0.456,0.406), std=(0.229,0.224,0.225)`) và đã tự động cắt động `pad_h, pad_w` trước khi `interpolate` về `(h, w)`. | 1. Chỉ cài thêm 2 gói nhẹ `yacs` và `loguru` (hoặc chèn stub `loguru`), **không cài** `requirements.txt` cũ (`pretrainedmodels`, `prefetch-generator`).<br>2. Nạp bằng `ckpt = torch.load(path, map_location="cuda", weights_only=False)`, gọi `model.load_state_dict(ckpt["state_dict"])`, lập tức `del ckpt; torch.cuda.empty_cache()` để giải phóng ~262 MB buffer optimizer; chạy `model.eval().half()` (đối chiếu thêm `model.fuse()` nếu ổn định).<br>3. Giữ đúng tiền xử lý `RGB + letterbox_for_img(640, auto=True) + ImageNet Normalize` và cắt động `(pad_h, pad_w)` cho cả `da_seg_out` và `ll_seg_out`. |
| **Đo Độ Trễ & Bộ Nhớ (Cả 3 mô hình)** | Input chuẩn `384 x 640` letterbox từ ảnh KITTI `1242 x 375` | 1. Đo thiếu pha hậu xử lý: nếu chỉ đo `model(x)` sẽ bỏ qua chi phí **NMS** và **giải mã/resize mặt nạ phân đoạn** (chiếm 15–30% tổng thời gian thực tế).<br>2. Quên `torch.cuda.synchronize()` khiến đồng hồ CPU chỉ đo thời gian đẩy kernel bất đồng bộ, gây ảo giác FPS quá cao.<br>3. Rò rỉ bộ nhớ giữa các lần đo làm sai lệch `Peak VRAM`. | 1. Tách rõ 3 đồng hồ có `torch.cuda.synchronize()` ở từng biên: `preprocess_ms`, `forward_ms`, `postprocess_ms` (`NMS + Mask Unpad/Resize`), tổng `total_ms`.<br>2. Chạy `warmup = 10` khung không tính vào thống kê.<br>3. Trước mỗi kịch bản, giải phóng hoàn toàn mô hình trước (`del model; gc.collect(); torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats()`). |

---

## 2. HAI CÁI BẪY PHƯƠNG PHÁP LUẬN Q1 & GIAO THỨC ĐỐI CHỨNG CÔNG BẰNG

Để kết quả đối chứng đứng vững trước vòng phản biện tạp chí Q1, notebook bắt buộc tuân thủ **3 quy tắc công bằng tuyệt đối**:

### 2.1. Chống Lệch Trình Biên Dịch (Compiler & Precision Parity)
- Hệ thống đề xuất (`v6.0`) chạy `YOLOv10s` ở **TensorRT FP16-Mixed** và `Depth Anything V2` ở **ORT-CUDA Mixed-FP16**.
- Do đó, `YOLOPv2` và `HybridNets` **bắt buộc** chạy ở **FP16 trên cùng GPU Tesla T4** (`batch_size = 1`, `warmup = 10`). Nếu xuất ONNX thành công cho `HybridNets`/`YOLOPv2` mà không lệch toán học, ghi nhận thêm cột `ORT-CUDA FP16` để so sánh song song; tuyệt đối không lấy kết quả PyTorch `FP32` để so sánh độ trễ với TensorRT `FP16`.

### 2.2. Tách Bạch Kịch Bản A (Native 2D) & Kịch Bản B (Augmented Fair ADAS)
- **Thực tế khách quan**: `YOLOPv2` và `HybridNets` chỉ thực hiện tác vụ **2D** (Detection 1 lớp xe + Drivable Area 2D + Lane 2D), hoàn toàn **không có bản đồ độ sâu mét** nên không thể tính khoảng cách mét $Z$ hay thời gian va chạm $TTC$. Ở chế độ 2D thuần, tốc độ riêng của `YOLOPv2` có thể cao hơn toàn chuỗi 3D của hệ thống đề xuất — cần ghi nhận trung thực con số này ở **Kịch bản A**.
- **Đối chứng công bằng năng lực ADAS đầy đủ (Kịch bản B)**: Ghép chính bộ bám vết **`StandaloneByteTracker` (`low_thresh = 0.30`)** và mô-đun độ sâu **`Depth Anything V2 ViT-S (ORT-CUDA Mixed-FP16, 154 x 518)`** của hệ thống đề xuất vào sau `YOLOPv2` và `HybridNets`:
  - `Baseline-A1`: `YOLOPv2 (FP16)` *(Native 2D, 2022, Anchor-based — không có Depth/TTC)*
  - `Baseline-A2`: `HybridNets (FP16)` *(Native 2D, 2022, Anchor-based — không có Depth/TTC)*
  - `Baseline-A3`: `YOLOPX (FP16)` *(Native 2D, Pattern Recognition Q1 2024, Anchor-free — không có Depth/TTC)*
  - `Baseline-B1`: `YOLOPv2 (FP16) + StandaloneByteTracker + DA-V2 ViT-S (ORT-CUDA) + Drivable-Area-2D Gating`
  - `Baseline-B2`: `HybridNets (FP16) + StandaloneByteTracker + DA-V2 ViT-S (ORT-CUDA) + Drivable-Area-2D Gating`
  - `Baseline-B3`: `YOLOPX (FP16) + StandaloneByteTracker + DA-V2 ViT-S (ORT-CUDA) + Drivable-Area-2D Gating`
  - `Proposed v6.0`: `YOLOv10s (TRT) + StandaloneByteTracker + DA-V2 ViT-S (ORT-CUDA) + UFLDv2-R18 (FP16) + Clothoid 3D Engine`

### 2.3. Công Bằng Hệ Lớp Đối Tượng & Lọc Cảnh Báo Giả Làn Kề
1. **Bám vết `Car Only` (`30,601` nhãn GT trên 21 chuỗi KITTI)**: Do trọng số chính thức của `YOLOPv2` và `HybridNets` chỉ phát hiện 1 lớp gộp phương tiện (`Vehicle/Car`), chỉ số bám vết được chấm công bằng theo chuẩn KITTI TrackEval **`Car Only`** (`Car + Van -> Car`, bỏ qua vùng `DontCare`, `IoU >= 0.50`) để so trực tiếp với **`58.57%` MOTA / `74.41%` IDF1 / `62.95%` HOTA** của hệ thống đề xuất.
2. **Minh bạch lỗ hổng an toàn VRU**: Ghi rõ trên cùng bảng đối chứng rằng **`Pedestrian Recall = 0.00%`** đối với cả `YOLOPv2` và `HybridNets` (do không có lớp người đi bộ trong trọng số đa nhiệm gốc), đối lập với `Official 2-Class MOTA = 53.75%` của hệ thống đề xuất.
3. **Đối chứng 3D GT FCW & Adjacent-Lane False FCW (`7,590` mục tiêu làn kề)**:
   - Với `Baseline-B1` và `Baseline-B2`, một phương tiện được coi là nằm trong hành lang xe (`in_ego_lane = True`) khi điểm đáy hộp bao $P_{\text{bot}} = ((x_1 + x_2)/2,\; y_2)$ nằm trong mặt nạ **Drivable Area 2D** của `YOLOPv2`/`HybridNets` (vì đây là đầu ra trực tiếp duy nhất của hai mạng này dùng để xác định vùng đường đi được).
   - So sánh trực tiếp số cảnh báo giả trên `7,590` mục tiêu ở làn lân cận ($|X| \in [1.4, 4.0]\text{ m}$, $Z \le 25\text{ m}$) với mức triệt tiêu **`98.73%`** (`2,905 -> 37`) của `Clothoid 3D Strict Ego-Corridor Gating`.

---

## 3. DANH MỤC CÔNG VIỆC & HỢP ĐỒNG ARTIFACT NIÊM PHONG

### 3.1. Danh mục Công việc Cần Thực hiện (Checklist)
1. **Khởi tạo Notebook**: Tạo `/KLTN-ADAS/notebooks/benchmark_yolopv2_hybridnets_t4.ipynb` gồm 10 cell độc lập (`Cell 0` -> `Cell 9`) có cờ `DRY_RUN` và kiểm tra Fail-Fast.
2. **Kiểm thử khô (`DRY_RUN = True`)**: Chạy 5 khung đầu trên Kaggle Tesla T4 xác nhận không lỗi import `timm`/TorchScript, không `NaN`, đúng kích thước `1242 x 375`, có BBox + Drivable Mask hợp lệ.
3. **Chạy toàn tập (`DRY_RUN = False`)**: Chạy 100% `21/21` chuỗi (`8,008` khung hình) cho cả Kịch bản A và Kịch bản B.
4. **Kiểm tra chéo & Niêm phong**: Xác thực `0` khung lỗi, xuất đầy đủ 4 tệp artifact + `SHA256SUMS.txt` và tải về `/KLTN-ADAS/Research_paper/data/`.
5. **Đồng bộ Bài báo & Kiểm toán**: Cập nhật `Table 10`, `Figure 9`, Mục `6.2` trong 3 biến thể LaTeX và chạy `audit_research_paper.py --audit-all --strict` + `scripts/audit_adas_rules.py`.

### 3.2. Hợp Đồng Schema Đầu Ra (`baseline_comparison_t4_report.json`)
```json
{
  "schema_version": "1.0.0",
  "hardware": { "gpu_name": "Tesla T4", "pytorch": "...", "cuda": "...", "ort": "..." },
  "dataset_scope": { "sequences": 21, "total_frames": 8008, "dry_run": false, "seed": 17 },
  "weights_sha256": { "yolopv2.pt": "...", "hybridnets.pth": "...", "yolopx_epoch-195.pth": "...", "da_v2_vits.onnx": "..." },
  "scenario_a_native_2d": {
    "yolopv2_fp16": {
      "precision_mode": "fp16_half|amp_autocast",
      "preprocess_ms": 0.0, "forward_ms": 0.0, "postprocess_ms": 0.0,
      "mean_ms": 0.0, "p95_ms": 0.0, "fps": 0.0, "peak_vram_mb": 0.0
    },
    "hybridnets_fp16": { "...": "..." },
    "yolopx_fp16": { "...": "..." }
  },
  "scenario_b_augmented_adas": {
    "yolopv2_plus_dav2": {
      "mean_ai_ms": 0.0, "p95_ai_ms": 0.0, "fps": 0.0, "peak_vram_mb": 0.0,
      "car_only_mot": { "mota": 0.0, "idf1": 0.0, "hota": 0.0, "id_sw": 0 },
      "pedestrian_recall": 0.0,
      "fcw_3d_gt": { "precision": 0.0, "recall": 0.0, "f1": 0.0, "specificity": 0.0 },
      "adj_lane_suppression": { "total_targets": 7590, "raw_false_fcw": 0, "gated_false_fcw": 0, "suppression_pct": 0.0 }
    },
    "hybridnets_plus_dav2": { "...": "..." },
    "yolopx_plus_dav2": { "...": "..." }
  }
}
```

---

## 4. THIẾT KẾ CHI TIẾT KIẾN TRÚC NOTEBOOK (`Cell 0` -> `Cell 9`)

Mỗi cell được thiết kế độc lập theo nguyên tắc **Fail-Fast** (phát sinh `RuntimeError` ngay nếu thiếu tệp, rỗng đầu ra hoặc xuất hiện `NaN`) và **Minimal Invasive Editing** (sửa lỗi một mô hình không ảnh hưởng các cell khác).

### Cell 0 — Cấu Hình Toàn Cục, Hạt Giống & Đường Dẫn Khả Chuyển
- **Trách nhiệm**: Khai báo `DRY_RUN`, `GLOBAL_SEED = 17`, `WARMUP_FRAMES = 10`, tự dò môi trường Kaggle (`/kaggle/input/...`, `/kaggle/working/baseline_t4_out`) hoặc cục bộ (`/KLTN-ADAS/...`), khóa hạt giống tất định (`random`, `numpy`, `torch`).
- **Biến cốt lõi**:
  ```python
  DRY_RUN = False          # Đặt True (5 khung/chuỗi đầu) khi debug cú pháp lần đầu
  GLOBAL_SEED = 17
  WARMUP_FRAMES = 10
  INPUT_HW = (384, 640)    # Độ phân giải chuẩn chính thức của YOLOPv2 & HybridNets
  DEPTH_ALPHA, DEPTH_BETA = 0.6434, -0.0897  # Hiệu chỉnh Huber 154x518 không rò rỉ (v6.0)
  ```
- **Điều kiện ĐẠT (Fail-Fast)**: Kiểm tra `torch.cuda.is_available() == True`; in tên GPU (xác nhận `Tesla T4`).

### Cell 1 — Kiểm Kê Phần Cứng & Xác Thực Đủ 21/21 Chuỗi KITTI (`8,008` Khung)
- **Trách nhiệm**: Quét toàn bộ thư mục `image_02` (`0000`..`0020`), `label_02` và `calib`, xác nhận tổng số khung hình đúng bằng `8,008` (khi `DRY_RUN = False`).
- **Điều kiện ĐẠT**: Nếu tổng khung `!= 8008` (khi `DRY_RUN = False`) hoặc thiếu bất kỳ tệp nhãn `label_02/{seq}.txt` nào -> lập tức `raise RuntimeError(...)`.

### Cell 2 — Gắn Kaggle Dataset Đóng Gói Sẵn (`kltn-adas-baselines-t4`), Cài 4 Gói Nhẹ & Kiểm Chứng SHA-256
- **Trách nhiệm**:
  - Bật `Internet = ON` trên Kaggle chỉ để cài 4 gói nhẹ: `onnxruntime-gpu`, `efficientnet-pytorch --no-deps`, `yacs`, `loguru` (**không ghi đè** `torch`/`torchvision` của Kaggle).
  - Nạp toàn bộ trọng số, mã nguồn rút gọn (`0.53 MB`) và cấu hình trực tiếp từ Kaggle Dataset đã đóng gói sẵn **`/kaggle/input/kltn-adas-baselines-t4/`** (`628.40 MB`, gồm `weights/`, `code/`, `configs/baseline_dataset_manifest.json`, `configs/q2_scientific_benchmark_report.json`) — loại bỏ 100% rủi ro đứt mạng hoặc chặn quota Google Drive khi tải `yolopx_epoch-195.pth`.
  - Xác thực `SHA-256` của đủ **4 tệp trọng số** đối chiếu trực tiếp với `configs/baseline_dataset_manifest.json`:
    - `yolopv2.pt` (`149.14 MB`): `f2a8c8374203ae3e67ff9c184e931f763957de92a993b23269e4e721627f1f8c`
    - `hybridnets.pth` (`52.20 MB`): `b11271048773051c54a3adbc2586fe2b395f9feb72c641a4fb45ce1761c2678e`
    - `yolopx_epoch-195.pth` (`378.18 MB`): `52e989dc3d15c9e4ee78be217f338e05f04821ade250bfce0a723a8b8633de58`
    - `depth_anything_v2_vits_154x518.onnx` (`48.32 MB`): `17d8c82d9fc1cb9d123e3817ea5f40d8aa67624b236dfbd2cbe7ac4a2d8de1fd`
- **Điều kiện ĐẠT (Fail-Fast)**: Cả 4 tệp tồn tại và khớp tuyệt đối `SHA-256` với `baseline_dataset_manifest.json`; nếu sai lệch lập tức `raise RuntimeError(...)`.

### Cell 3 — Bộ Bao Chuẩn Hóa `YOLOPv2Runner` (FP16 + Tách 3 Pha Đo)
- **Trách nhiệm**: Đóng gói suy luận `YOLOPv2` thành giao diện thống nhất `infer(bgr_img) -> dict(boxes_xyxy, scores, da_mask, ll_mask, timing_ms)`:
  - `preprocess`: Letterbox `1242 x 375 -> 384 x 640`, `BGR -> RGB`, chuẩn hóa `[0, 1]`, chuyển tensor CUDA (`fp16` hoặc `fp32` trong `autocast`).
  - `forward`: Chạy `pred, seg, ll = model(img_tensor)` có `torch.cuda.synchronize()`.
  - `postprocess`: Chạy `split_for_trace_model` + `non_max_suppression(conf_thres=0.25, iou_thres=0.45)`, unpad & `scale_coords` hộp về `1242 x 375`, cắt vùng pad letterbox của `seg` (`drivable_area_mask`) và resize về `(375, 1242)`.
- **Kiểm chứng tự động cuối cell**: Chạy trên 1 khung hình thật `0000/000000.png`, kiểm tra `da_mask.shape == (375, 1242)`, không `NaN`, có ít nhất 1 BBox xe và `da_mask.sum() > 0`.

### Cell 4 — Bộ Bao Chuẩn Hóa `HybridNetsRunner` (Vá `timm` + FP16 + Tách 3 Pha Đo)
- **Trách nhiệm**: Đóng gói `HybridNets` (`compound_coef=3`, `EfficientNet-B3 + BiFPN`) theo đúng giao diện chuẩn `infer(bgr_img) -> dict(boxes_xyxy, scores, da_mask, ll_mask, timing_ms)`:
  - Nạp trọng số với `torch.load(weight_path, map_location="cuda", weights_only=False)`.
  - Chuẩn hóa ImageNet `mean=(0.485, 0.456, 0.406)`, `std=(0.229, 0.224, 0.225)` trên ảnh letterbox `384 x 640`.
  - Giải mã hồi quy anchor + `torchvision.ops.nms(conf_thres=0.25, iou_thres=0.45)`, unpad hộp và `segmentation.argmax(1)` (`class 1 = drivable area`, `class 2 = lane`) về `(375, 1242)`.
- **Kiểm chứng tự động cuối cell**: Chạy trên 1 khung hình thật `0000/000000.png`, xác nhận đầu ra hợp lệ, không `NaN`.

### Cell 4b — Bộ Bao Chuẩn Hóa `YOLOPXRunner` (Anchor-Free 2024 + FP16 + Tách 3 Pha Đo)
- **Trách nhiệm**: Đóng gói `YOLOPX` (`ELANNet + PaFPNELAN + YOLOXHead`, `32.9M` tham số, `nc=1`) theo đúng giao diện chuẩn `infer(bgr_img) -> dict(boxes_xyxy, scores, da_mask, ll_mask, timing_ms)`:
  - Nạp trọng số với `ckpt = torch.load(weight_path, map_location="cuda", weights_only=False)`, trích `ckpt["state_dict"]` và giải phóng ngay `ckpt` để tránh giữ ~262 MB optimizer state trong RAM/VRAM.
  - Tiền xử lý: `BGR -> RGB`, `letterbox_for_img(img, 640, auto=True)`, `ToTensor()` + `ImageNet Normalize(mean=(0.485,0.456,0.406), std=(0.229,0.224,0.225))`, chuyển `.half()`.
  - Hậu xử lý: `non_max_suppression(inf_out, conf_thres=0.25, iou_thres=0.45)`, `scale_coords` về `1242 x 375`, cắt động `pad_h, pad_w` cho `da_seg_out` và `ll_seg_out` rồi nội suy `bilinear` về `(375, 1242)`.
- **Kiểm chứng tự động cuối cell**: Chạy trên 1 khung hình thật `0000/000000.png`, xác nhận `da_mask.shape == (375, 1242)`, không `NaN`, có ít nhất 1 BBox xe và `da_mask.sum() > 0`.

### Cell 5 — Nạp Bộ Thành Phần Dùng Chung Cho Kịch Bản B (`StandaloneByteTracker` + `DA-V2 ORT-CUDA` + `1D Kalman TTC`)
- **Trách nhiệm**: Tái sử dụng y nguyên mã nguồn `StandaloneByteTracker` (`track_high_thresh=0.50`, `track_low_thresh=0.30`, `track_buffer=30`), phiên `onnxruntime.InferenceSession` (`CUDAExecutionProvider`) cho `Depth Anything V2 Metric ViT-S` (`154 x 518`), trích xuất lõi ROI 20% + hiệu chỉnh Huber (`alpha=0.6434, beta=-0.0897`), và bộ lọc `1D Adaptive Kalman + Optical Looming (TTC = 2A / (dA/dt))`.
- **Ý nghĩa khoa học**: Đảm bảo mọi chênh lệch giữa `Baseline-B1`, `Baseline-B2`, `Baseline-B3` và `Proposed v6.0` đều xuất phát thuần túy từ kiến trúc nhận thức & hình học hành lang (Drivable Area 2D vs. Clothoid 3D), **không bị nhiễu** bởi khác biệt bộ bám vết hay bộ tính TTC.

### Cell 6 — Thực Thi Kịch Bản A: Native 2D Standalone (`8,008` Khung)
- **Trách nhiệm**: Chạy tuần tự `YOLOPv2Runner`, `HybridNetsRunner` rồi `YOLOPXRunner` trên toàn bộ `8,008` khung hình:
  1. Dọn GPU sạch & `torch.cuda.reset_peak_memory_stats()`.
  2. Chạy `10` khung warmup.
  3. Vòng lặp `8,008` khung ghi lại `preprocess_ms`, `forward_ms`, `postprocess_ms`, `total_ms` vào bảng `per_frame_rows`.
  4. Ghi nhận `Peak VRAM = torch.cuda.max_memory_allocated() / (1024 ** 2)`.

### Cell 7 — Thực Thi Kịch Bản B: Augmented Fair ADAS (`8,008` Khung)
- **Trách nhiệm**: Chạy tuần tự cả 3 nhánh `YOLOPv2`, `HybridNets` và `YOLOPX` ghép cùng `ByteTrack + DA-V2 ORT-CUDA + Drivable-2D Gating` trên toàn bộ `8,008` khung:
  - Đo tổng độ trễ đầu-cuối (`Mean`, `P95`, `FPS`) và `Peak VRAM` (bao gồm cả bộ nhớ ORT-CUDA qua `pynvml` / `nvidia-smi` peak polling để đo chính xác tổng VRAM toàn tiến trình, không bỏ sót bộ nhớ của ONNX Runtime!).
  - Lưu danh sách vết bám (`seq, frame, track_id, x1, y1, x2, y2, score`) phục vụ Cell 8 chấm TrackEval.
  - Với mỗi đối tượng, kiểm tra điểm đáy `da_mask[int(y2), int((x1+x2)/2)] == 1` để gán cờ `in_ego_lane` và quyết định `fcw_alert` theo đúng ngưỡng Balanced & High-Precision của `v6.0`.

### Cell 8 — Đánh Giá Định Lượng `Car Only TrackEval`, `3D GT FCW` & `Adjacent-Lane False FCW`
- **Trách nhiệm**:
  - Chấm `Car Only` (`Car + Van -> Car`, loại trừ `DontCare`, `IoU >= 0.50`) trên đủ `30,601` nhãn GT cho cả 3 nhánh `YOLOPv2`, `HybridNets`, `YOLOPX` + `ByteTrack` -> xuất `MOTA`, `IDF1`, `HOTA`, `ID_Sw`.
  - Khẳng định `Pedestrian Recall = 0.00%` (tính trực tiếp trên tập nhãn `Pedestrian` của KITTI, không gán cứng).
  - Khớp dự đoán FCW với 3D Ground Truth KITTI trên `8,008` khung -> xuất `Precision`, `Recall`, `F1`, `Specificity`.
  - Lọc đúng `7,590` mục tiêu làn kề ($|X| \in [1.4, 4.0]\text{ m}$, $Z \le 25\text{ m}$) -> đếm số cảnh báo giả khi không gating vs. khi dùng `Drivable Area 2D Mask` -> tính `suppression_pct`.

### Cell 9 — Tổng Hợp Bảng Đối Chứng Với `v6.0` & Niêm Phong Artifact (`SHA256SUMS.txt`)
- **Trách nhiệm**:
  - Nạp `q2_scientific_benchmark_report.json` của hệ thống đề xuất `v6.0` và in bảng đối chiếu 7 hàng (`YOLOPv2 2D`, `HybridNets 2D`, `YOLOPX 2D`, `YOLOPv2 + DA-V2`, `HybridNets + DA-V2`, `YOLOPX + DA-V2`, `Proposed v6.0`).
  - Xuất `baseline_comparison_t4_report.json`, `baseline_comparison_per_frame.csv`, `run_manifest_baselines_t4.json`, và `SHA256SUMS.txt`.
  - Đóng gói `baseline_t4_artifacts.zip` sẵn sàng tải về `/KLTN-ADAS/Research_paper/data/`.

---

## 5. NHẬT KÝ TINH CHỈNH THỰC CHIẾN (ITERATION & DEBUG LOG)

Bảng dưới đây dùng để ghi vết xuyên suốt quá trình chạy và tinh chỉnh notebook trên Kaggle cho tới khi khóa số liệu cuối cùng:

| Phiên bản | Ngày | Phạm vi Chạy (`DRY_RUN` / `8,008f`) | Vấn đề Phát sinh trên Kaggle T4 | Cách Sửa / Tinh chỉnh | Kết quả & Trạng thái |
| :---: | :---: | :---: | :--- | :--- | :--- |
| `v0.1` | 2026-12-04 | Thiết kế đặc tả | Khởi tạo bản thiết kế kiến trúc 10 cell và giao thức đo công bằng Q1 | Đã chốt giao thức `FP16`, tách Kịch bản A/B, đo VRAM toàn tiến trình (`pynvml`) | **Hoàn tất** |
| `v0.2` | 2026-12-04 | Bước 0 — Nội soi `YOLOPv2` & `HybridNets` | Tải `yolopv2.pt` (`149.14 MB`, `SHA-256: f2a8c837...`) và `hybridnets.pth` (`52.20 MB`, `SHA-256: b1127104...`); phát hiện lỗi cắt cứng `12:372` của YOLOPv2 và lỗi import dây chuyền 18 encoder (`pretrainedmodels`/`timm`) của HybridNets | Cập nhật bản vá cắt pad động cho YOLOPv2 và cô lập `efficientnet_pytorch` (`weights=None`) cho HybridNets | **Hoàn tất** |
| `v0.3` | 2026-12-04 | Bước 0b — Bổ sung & nội soi `YOLOPX` (Q1 2024) | Clone `jiaoZ7688/YOLOPX` và tải `yolopx_epoch-195.pth` (`378.18 MB`, `SHA-256: 52e989dc...`); xác nhận thuần PyTorch (0 custom CUDA ops), `nc=1`; bắt được 2 bẫy ẩn (`loguru` thiếu trong `requirements.txt`, `torch.load` thiếu `weights_only=False`, checkpoint kèm ~262 MB optimizer state) | Mở rộng thiết kế thành **3 baseline (`YOLOPv2` + `HybridNets` + `YOLOPX`)**, thêm `Cell 4b (YOLOPXRunner)` với bản vá `loguru`, `weights_only=False` và giải phóng ngay `ckpt` sau khi nạp `state_dict` | **Hoàn tất** |
| `v0.4` | 2026-12-04 | Bước 0c — Đóng gói Kaggle Dataset sạch (`kltn-adas-baselines-t4`) | Lọc bỏ `193.48 MB` GIF/video/git demo từ 3 repo gốc, giữ `0.53 MB` mã nguồn suy luận + 4 trọng số niêm phong (`627.83 MB`, gồm `depth_anything_v2_vits_154x518.onnx`) + `baseline_dataset_manifest.json` + bản sao đọc-chỉ `q2_scientific_benchmark_report.json` | Khóa hợp đồng gắn `/kaggle/input/kltn-adas-baselines-t4/` (`628.40 MB`) vào `Cell 2`; Notebook bật `Internet = ON` chỉ để cài 4 gói nhẹ | **Hoàn tất** |
| `v0.5` | 2026-12-04 | Bước 1 — Viết `/KLTN-ADAS/notebooks/benchmark_yolopv2_hybridnets_t4.ipynb` (`11` code cells) | Phát hiện thêm 3 bẫy khi đối chiếu toàn cục: (1) cả `HybridNets/utils/utils.py` và `YOLOPX/lib/utils/utils.py` đều gọi `from prefetch_generator import BackgroundGenerator`; (2) xung đột không gian tên `sys.modules["utils"]` giữa `YOLOPv2` và `HybridNets`; (3) BiFPN `P7` của `HybridNets` yêu cầu kích thước chia hết cho `128` (`384 = 3x128, 640 = 5x128`) | Chèn stub `prefetch_generator` ở `Cell 2`, cô lập nạp `_yolopv2_isolated_utils` + khôi phục `sys.modules["utils"]` cho `HybridNets`, khóa `letterbox_fixed_hw(..., (384, 640))` đồng nhất cả 3 mạng và xác thực `compile()` toàn bộ 11 cell | **Sẵn sàng tải lên Kaggle T4 chạy kiểm thử (`DRY_RUN = True -> False`)** |
| `v1.0` | 2026-12-04 | `DRY_RUN = True` (`5f` trên `Seq 0000`, Kaggle T4, PyTorch `2.11+cu130`, ORT `1.32`) | Cả 11 cells chạy xanh (`122.3s`), khớp 4 `SHA-256`, `Car MOTA = 100%`, `PedRec = 0.0%`. Phát hiện 4 điểm cần tinh chỉnh: (1) `YOLOPv2` ở Scenario A (`19.20 ms`) chậm hơn trong Scenario B (`15.94 ms`) do `warmup=10` chưa đủ hội tụ TorchScript/cuDNN; (2) `YOLOPX` giật `P95 = 54.37 ms` do `decode_outputs` cấp phát `meshgrid` trên CPU mỗi khung và chưa gọi `model.fuse()`; (3) PID container Kaggle lệch host PID của `pynvml`; (4) ORT 1.32 in 9 cảnh báo plugin-EP | Tăng `WARMUP_FRAMES = 25`; bật `model.fuse()` + cache lưới tĩnh GPU cho `YOLOXHead`; đổi đo VRAM sang `torch.cuda.mem_get_info(0)` đồng nhất 100% với `v6.0`; đặt `sess_opts.log_severity_level = 3`; bổ sung cờ tường minh `EVAL_SCOPE = "3SEQ_834"` (`0000, 0001, 0002` = `834` khung nguyên vẹn, giữ `DRY_RUN` đúng chuẩn 5 khung của `AGENTS.md`) | **Sẵn sàng chạy kiểm định `3SEQ_834` (`834f`) trước khi mở `FULL_21SEQ` (`8,008f`)** |
| `v1.0b` | 2026-12-04 | Vá lỗi `RepConv.fuse_repvgg_block` trên PyTorch `2.11` | Khi chạy `EVAL_SCOPE = "3SEQ_834"`, `self.model.fuse()` của `YOLOPX` tạo tensor trung gian có `grad_fn` khiến `self.model.requires_grad_(False)` báo lỗi `leaf variables` trên PyTorch 2.11 | Chuyển `self.model.requires_grad_(False)` lên **trước** `fuse()`, bọc `self.model.fuse()` trong `with torch.no_grad():` kèm `p.detach_()` | **Đã vá sạch, sẵn sàng chạy lại `3SEQ_834` (`834f`)** |
| `v1.1` | 2026-12-04 | `EVAL_SCOPE = "3SEQ_834"` (`834f`, `0000..0002`, Kaggle T4) | Cả 4 bản vá tốc độ đạt chuẩn (`YOLOPv2` 2D `16.14 ms` / B `26.51 ms`, `YOLOPX` 2D `21.87 ms` / B `34.17 ms`, `HybridNets` 2D `83.62 ms` / B `105.16 ms`). Phát hiện 1 lỗi hình học nghiêm trọng ở cổng lọc `2D Drivable Area`: điểm `y2 - 2` nằm bên trong cản/thân xe (nơi BDD100K gán `da_mask = 0`), làm `FCW Recall` của 3 baseline sụp xuống `0–5.8%` và `Adj-Lane = 0` giả tạo | Vá `Cell 5`: dò dải tiếp xúc mặt đường ngay dưới đáy bánh xe `y in [y2+1, min(H, y2+max(10, 0.10*bh))]`, rộng 50% tâm xe (ngưỡng `mean(da_mask) >= 0.25`) kèm nhánh biên khi `y2 >= H - 4` | **Đã vá `Cell 5`, sẵn sàng kiểm chứng lại `3SEQ_834` (~4 phút) trước khi chạy `FULL_21SEQ`** |
| `v1.1b` | 2026-12-04 | `EVAL_SCOPE = "3SEQ_834"` (`834f` sau vá `Cell 5`, Kaggle T4, `360s`) | Xác nhận 100% công bằng & nhất quán: `FCW-Bal Recall` lên mức thực `32.7–51.9%`, nhưng mặt nạ 2D không tách được làn chủ khiến `FCW-Bal Precision` chỉ đạt `14.8–16.4%` (`F1 = 21.8–24.9%` vs `65.99%` của `v6.0`) và gây `35–58` cú phanh khẩn cấp giả chỉ trong `834` khung (`Spec = 93.0–95.8%` vs `99.92%` của `v6.0`). Tốc độ: `YOLOPv2+DA-V2 = 25.39 ms`, `YOLOPX+DA-V2 = 31.43 ms`, `HybridNets+DA-V2 = 95.86 ms` | Khóa `EVAL_SCOPE = "FULL_21SEQ"` (`DRY_RUN = False`) để chạy chính thức `21/21` chuỗi (`8,008` khung, ước tính `~55–60` phút trên Tesla T4) | **PASS 100% — Đã mở `FULL_21SEQ` sẵn sàng chạy chính thức** |
| `v1.2` | 2026-12-04 | `EVAL_SCOPE = "FULL_21SEQ"` (`21/21` chuỗi, `8,008f`, Kaggle T4, `2,502s`) | Hoàn tất 100% `48,048` dòng CSV (`0` NaN/Inf), khớp `SHA256SUMS.txt` và Oracle `v6.0` (`Car GT = 30,601`, `Ped GT = 11,470`, `FCW GT = 669`). **`MonoClothoid-ADAS`** đạt `25.98 ms / 38.50 FPS`, `58.57% Car MOTA`, `55.08% PedRec`, `65.99% FCW-Bal F1`, `6 Crit FP` vs 3 baseline (`17.5–20.3% FCW F1`, `76–134 Crit FP`, `0.00% PedRec`) | Niêm phong kết quả chính thức `v1.0` và nhúng nguyên bản 11 cell code vào Mục 6 & Mục 7 tài liệu thiết kế | **SEALED — ĐẠT CHUẨN Q1 100%** |

---

## 6. KẾT QUẢ THỰC NGHIỆM CHÍNH THỨC ĐỒNG GPU TESLA T4 (21/21 CHUỖI, `8,008` KHUNG) & PHÂN TÍCH PHẢN BIỆN Q1

### 6.1. Kiểm Toán Toàn Vẹn Artifact (`v1.0`, `FULL_21SEQ`)
- **Phần cứng & Phần mềm thực đo**: `NVIDIA Tesla T4 (14,912 MB VRAM)`, `PyTorch 2.11.0+cu130`, `CUDA 13.0`, `ONNX Runtime 1.32.0`, `Seed = 17`, `Warmup = 25`, `INPUT_HW = (384, 640)`.
- **Độ toàn vẹn**: `48,048 / 48,048` dòng trong `baseline_comparison_per_frame.csv` (`6` lượt × `8,008` khung, `0` lỗi/NaN, tổng thời gian chạy `2,502 s` ≈ `41.7 phút`); toàn bộ 3 tệp đầu ra khớp 100% mã băm niêm phong trong `SHA256SUMS.txt`:
  - `baseline_comparison_t4_report.json`: `f85022a5f7e3e236ad2cbcb78c77f13ee3b92e64eec51f7ab2c14f4654badd85`
  - `baseline_comparison_per_frame.csv`: `171dcc30a7fff2a9fbea85821df396cb7b65a92f76bc20637c43851afa245a1f`
  - `run_manifest_baselines_t4.json`: `e94ca2be73b2d3bc55bda14f626c972983de5e6ae0c5b2353cfdb87a09126c36`
- **Tính nhất quán liên kịch bản**: `YOLOPv2` `Fwd = 11.03 ms` (Kịch bản A) vs `10.82 ms` (Kịch bản B); `YOLOPX` `Fwd = 16.02 ms` (A) vs `16.64 ms` (B); `Depth Anything V2 ORT-CUDA` `7.43–7.66 ms` (khớp `6.90 ms` của hệ thống đề xuất).

### 6.2. Bảng Đối Chứng 7 Hàng Đồng Phần Cứng (`[Measured T4]`, `8,008` Khung)

| Hệ thống (`[Measured T4]`, `8,008` khung) | Mean (`ms`) | P95 (`ms`) | FPS | VRAM (`MB`) | Car MOTA | 2-Class MOTA | Ped Rec | FCW-Bal F1 (`P / R`) | FCW Crit FP (`Spec%`) | Adj-Lane Sup% |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `YOLOPv2` (`FP16`) *[2D Only]* | `15.78` | `16.75` | `63.36` | `334.9` | — | — | `0.00%` | — | — | — |
| `HybridNets` (`FP16`) *[2D Only]* | `76.04` | `80.30` | `13.15` | `270.9` | — | — | `0.00%` | — | — | — |
| `YOLOPX` (`FP16`, *Pattern Recognition* Q1 2024) *[2D Only]* | `19.88` | `21.39` | `50.31` | `292.9` | — | — | `0.00%` | — | — | — |
| **`YOLOPv2 + ByteTrack + DA-V2`** | **`25.09`** | **`26.86`** | **`39.85`** | `476.9` | `49.86%` | `36.27%` | `0.00%` | `17.51%` (`15.7% / 19.7%`) | `134` (`98.32%`) | `93.23%` (`135`) |
| **`HybridNets + ByteTrack + DA-V2`** | `91.84` | `97.93` | `10.89` | **`412.9`** | `48.87%` | `35.55%` | `0.00%` | `17.89%` (`22.0% / 15.1%`) | `76` (`99.05%`) | `98.00%` (`39`) |
| **`YOLOPX + ByteTrack + DA-V2`** | `29.69` | `32.23` | `33.68` | `434.9` | `35.59%` | `25.88%` | `0.00%` | `20.28%` (`18.5% / 22.4%`) | `134` (`98.32%`) | `93.40%` (`132`) |
| **`MonoClothoid-ADAS` (Proposed, `Clothoid 3D`)** | `25.98` | `29.52` | `38.50` | `1,738.9` | **`58.57%`** | **`53.75%`** | **`55.08%`** | **`65.99%`** (`76.3% / 58.2%`) | **`6`** (`99.92%`) | **`98.73%`** (`37`) |

### 6.3. Phân Tích Định Lượng Trung Thực (Ưu Thế Áp Đảo & Điểm Đánh Đổi Pareto)
- **Bốn ưu thế áp đảo của `MonoClothoid-ADAS`**:
  1. **Độ tin cậy cảnh báo va chạm 3D (`FCW F1 = 65.99%` vs `17.51%–20.28%`, gấp `3.25×–3.77×`)**: Mặt nạ `Drivable Area 2D` không phân tách được hành lang xe chủ khỏi làn kế cận và làn ngược chiều, dẫn đến `359–707` cảnh báo Caution giả (`Precision` chỉ `15.7%–22.0%`) và **`76–134` cú phanh khẩn cấp giả** (gấp **`12.7×–22.3×`** so với chỉ `6` lần của `MonoClothoid-ADAS`).
  2. **Chất lượng nhận thức & bám vết đa miền + bảo vệ VRU**: Vượt `+8.7` đến `+23.0` điểm % ở `Car MOTA` và `+17.5` đến `+27.9` điểm % ở `Official 2-Class MOTA`, đồng thời đạt `55.08% Pedestrian Recall` so với `0.00%` ở cả 3 hệ panoptic.
  3. **Hiệu năng thời gian thực 3D (`25.98 ms / 38.50 FPS`)**: Nhanh hơn `YOLOPX + DA-V2` (`29.69 ms`, `+14.3% FPS`) và nhanh gấp **`3.5×`** `HybridNets + DA-V2` (`91.84 ms`) dù tích hợp trọn vẹn `Clothoid 3D + VO + UFLDv2 + Auto-FOE`.
  4. **Triệt tiêu báo giả làn kế cận cao nhất (`98.73%`)** mà vẫn duy trì độ nhạy FCW cao (`58.15%` Recall vs `15.10%` của `HybridNets`).
- **Ba điểm đánh đổi kỹ thuật cần nêu minh bạch trong bài báo Q1**:
  1. **Peak VRAM (`1,738.9 MB` vs `412.9–476.9 MB`)**: Cao hơn ~`3.6×` do chạy đồng thời 3 runtime độc lập (`TensorRT + ORT-CUDA + PyTorch`), nhưng vẫn nằm gọn trong giới hạn biên (`11.7%` Tesla T4 `16 GB` / `21.7%` Jetson Orin Nano `8 GB`).
  2. **Chênh `+0.89 ms` so với `YOLOPv2 + DA-V2` (`25.98 ms` vs `25.09 ms`)**: Đánh đổi dưới `1 ms` để tăng `+8.7%` Car MOTA, `+55.1%` Pedestrian Recall, `+48.5%` FCW F1 và giảm **`22.3×`** phanh khẩn cấp giả.
  3. **`Car Recall` đơn lớp thô**: `YOLOPX` (`81.80%`) và `YOLOPv2` (`80.42%`) có Recall thô cao hơn `74.14%`, nhưng trả giá bằng lượng FP tăng gấp `2–3×` (`13,795` và `9,046` FP vs `4,480` FP — kéo `Precision` tụt xuống `64.5%–73.1%` so với `83.51%`).

---

## 7. MÃ NGUỒN ĐẦY ĐỦ 11 CELL CODE (`/KLTN-ADAS/notebooks/benchmark_yolopv2_hybridnets_t4.ipynb`)

> Toàn bộ 11 cell code dưới đây được trích nguyên bản từ tệp thực thi `/KLTN-ADAS/notebooks/benchmark_yolopv2_hybridnets_t4.ipynb` (`v1.2`, `EVAL_SCOPE = "FULL_21SEQ"`, `8,008` khung hình, `SHA256SUMS.txt` đã niêm phong).

### 7.1. Cell 0 — Global Configuration, Deterministic Seeds & Path Discovery

```python
# ==============================================================================
# CELL 0 — GLOBAL CONFIGURATION, DETERMINISTIC SEEDS & PORTABLE PATH DISCOVERY
# ==============================================================================
from __future__ import annotations

import csv
import gc
import hashlib
import importlib.util
import json
import math
import os
import random
import shutil
import subprocess
import sys
import time
import types
import warnings
import zipfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import cv2
import numpy as np
import torch

warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=FutureWarning)

# ------------------------------------------------------------------------------
# Execution Scope Configuration (Zero Heuristic Frame Slicing — AGENTS.md Rule #2):
#   - DRY_RUN = True            : Syntax smoke-check ONLY (5 frames of Seq 0000)
#   - EVAL_SCOPE = "3SEQ_834"   : Canonical 3-seq validation (0000, 0001, 0002 = 834 frames, 100% intact)
#   - EVAL_SCOPE = "FULL_21SEQ" : Full benchmark (0000..0020 = 8,008 frames, 100% intact)
# ------------------------------------------------------------------------------
DRY_RUN: bool = False
DRY_RUN_FRAMES_PER_SEQ: int = 5
EVAL_SCOPE: str = "FULL_21SEQ"  # Official full 21/21 KITTI Tracking benchmark (8,008 frames, 100% intact)

if not torch.cuda.is_available():
    raise RuntimeError(
        "[CELL 0 FAIL-FAST] CUDA GPU is not available! "
        "Please select Accelerator -> GPU T4 x2 (or GPU T4) in Kaggle Notebook Settings."
    )

DEVICE = torch.device("cuda:0")
GPU_NAME = torch.cuda.get_device_name(0)
GPU_TOTAL_VRAM_MB = round(torch.cuda.get_device_properties(0).total_memory / (1024 ** 2), 2)

# Auto-discover `kltn-adas-baselines-t4` dataset root
def _discover_baseline_pkg() -> Path:
    candidates = [
        Path("/kaggle/input/kltn-adas-baselines-t4"),
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baselines-t4"),
        Path("./kltn-adas-baselines-t4"),
    ]
    if Path("/kaggle/input").is_dir():
        for p in sorted(Path("/kaggle/input").rglob("baseline_dataset_manifest.json")):
            candidates.insert(0, p.parent.parent)
    for c in candidates:
        if (c / "configs" / "baseline_dataset_manifest.json").is_file():
            return c.resolve()
    raise FileNotFoundError(
        "[CELL 0 FAIL-FAST] Could not locate `kltn-adas-baselines-t4` in `/kaggle/input`! "
        "Please attach dataset `kltn-adas-baselines-t4` before running."
    )

# Auto-discover `kltn-adas-integration-data` (KITTI Tracking 21 sequences)
def _discover_kitti_training_root() -> Path:
    candidates = [
        Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data/canonical/KITTI/Tracking/training"),
        Path("/kaggle/input/kltn-adas-integration-data/canonical/KITTI/Tracking/training"),
        Path("./Data/00_SHARED_INTEGRATION/canonical/KITTI/Tracking/training"),
    ]
    if Path("/kaggle/input").is_dir():
        for p in sorted(Path("/kaggle/input").rglob("image_02")):
            if p.is_dir() and (p / "0000").is_dir() and (p.parent / "label_02").is_dir():
                candidates.insert(0, p.parent)
    for c in candidates:
        if (c / "image_02").is_dir() and (c / "label_02").is_dir():
            return c.resolve()
    raise FileNotFoundError(
        "[CELL 0 FAIL-FAST] Could not locate KITTI Tracking `training/{image_02,label_02}` in `/kaggle/input`! "
        "Please attach dataset `kltn-adas-integration-data`."
    )

BASELINE_PKG_DIR = _discover_baseline_pkg()
KITTI_TRAIN_DIR = _discover_kitti_training_root()
OUT_DIR = (
    Path("/kaggle/working/baseline_t4_out")
    if Path("/kaggle/working").is_dir()
    else Path("./runs/baseline_t4_out")
)
OUT_DIR.mkdir(parents=True, exist_ok=True)

DATASET_MANIFEST: Dict[str, Any] = json.loads(
    (BASELINE_PKG_DIR / "configs" / "baseline_dataset_manifest.json").read_text(encoding="utf-8")
)
V6_REF_REPORT: Dict[str, Any] = json.loads(
    (BASELINE_PKG_DIR / "configs" / "q2_scientific_benchmark_report.json").read_text(encoding="utf-8")
)
_v6_case4_path = next(
    (
        p
        for p in [
            BASELINE_PKG_DIR / "configs" / "summary_metrics_case_4.json",
            *(sorted(Path("/kaggle/input").rglob("summary_metrics_case_4.json")) if Path("/kaggle/input").is_dir() else []),
        ]
        if p.is_file()
    ),
    None,
)
V6_SUMMARY_CASE4: Optional[Dict[str, Any]] = (
    json.loads(_v6_case4_path.read_text(encoding="utf-8")) if _v6_case4_path is not None else None
)

PROTO = DATASET_MANIFEST["shared_protocol"]
GLOBAL_SEED: int = int(PROTO["global_seed"])
# Use 25 warmup iterations so TorchScript profiling executor (YOLOPv2) & cuDNN autotuner
# reach steady-state latency BEFORE Scenario A starts!
WARMUP_FRAMES: int = max(25, int(PROTO["warmup_frames"]))
INPUT_HW: Tuple[int, int] = (384, 640)  # Exact (H, W) divisible by 128 for all 3 baselines
CONF_THRES: float = 0.25
IOU_THRES: float = 0.45

# Live v6.0 depth calibration & Zero-Leakage VKITTI Huber transfer parameters (from v6.0 report)
LIVE_LIDAR_ALPHA: float = 0.997823
LIVE_LIDAR_BETA: float = 0.059170
VKITTI_HUBER_ALPHA: float = float(
    V6_REF_REPORT["exp_2b_depth_cv_and_domain_audit"]["strict_train_vkitti_test_ood_transfer"]["fit_on_vkitti_huber_alpha"]
)
VKITTI_HUBER_BETA: float = float(
    V6_REF_REPORT["exp_2b_depth_cv_and_domain_audit"]["strict_train_vkitti_test_ood_transfer"]["fit_on_vkitti_huber_beta"]
)
VKITTI_OVERLAP_SEQS = set(V6_REF_REPORT["vkitti_overlap_seqs"])

def seed_everything(seed: int = GLOBAL_SEED) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = False
    torch.backends.cudnn.benchmark = True

seed_everything(GLOBAL_SEED)

print("=" * 88)
print("[CELL 0 PASS] GLOBAL CONFIGURATION & HARDWARE LOCKED")
print("=" * 88)
print(f"  • GPU Device        : {GPU_NAME} ({GPU_TOTAL_VRAM_MB:.0f} MB VRAM)")
print(f"  • PyTorch / CUDA    : {torch.__version__} / CUDA {torch.version.cuda}")
print(f"  • Baseline Pkg Dir  : {BASELINE_PKG_DIR}")
print(f"  • KITTI Train Dir   : {KITTI_TRAIN_DIR}")
print(f"  • Output Dir        : {OUT_DIR}")
print(f"  • Scope / Mode      : EVAL_SCOPE={EVAL_SCOPE} | DRY_RUN={DRY_RUN} | Seed={GLOBAL_SEED} | Warmup={WARMUP_FRAMES} | Input={INPUT_HW}")
print(f"  • Depth Calibration : Live=({LIVE_LIDAR_ALPHA:.4f}, {LIVE_LIDAR_BETA:.4f}) | VKITTI-Huber=({VKITTI_HUBER_ALPHA:.5f}, {VKITTI_HUBER_BETA:.6f})")
```

### 7.2. Cell 1 — Hardware & 21/21 KITTI Sequence Audit (`8,008` Frames)

```python
# ==============================================================================
# CELL 1 — KITTI 21/21 SEQUENCE AUDIT (8,008 FRAMES), CALIB & 3D GT PARSER
# ==============================================================================
IMAGE02_DIR = KITTI_TRAIN_DIR / "image_02"
LABEL02_DIR = KITTI_TRAIN_DIR / "label_02"
CALIB_DIR = KITTI_TRAIN_DIR / "calib"

EXPECTED_21_SEQS = [f"{i:04d}" for i in range(21)]
CANONICAL_3_SEQS = ["0000", "0001", "0002"]

if DRY_RUN:
    ACTIVE_SEQS = ["0000"]
elif EVAL_SCOPE == "3SEQ_834":
    ACTIVE_SEQS = CANONICAL_3_SEQS
elif EVAL_SCOPE == "FULL_21SEQ":
    ACTIVE_SEQS = EXPECTED_21_SEQS
else:
    raise ValueError(f"[CELL 1 FAIL-FAST] Invalid EVAL_SCOPE={EVAL_SCOPE!r}; use '3SEQ_834' or 'FULL_21SEQ'.")

SEQ_FRAME_PATHS: Dict[str, List[Tuple[int, Path]]] = {}
total_discovered_frames = 0

for seq in ACTIVE_SEQS:
    seq_img_dir = IMAGE02_DIR / seq
    lbl_file = LABEL02_DIR / f"{seq}.txt"
    if not seq_img_dir.is_dir():
        raise RuntimeError(f"[CELL 1 FAIL-FAST] Missing sequence image directory: {seq_img_dir}")
    if not lbl_file.is_file():
        raise RuntimeError(f"[CELL 1 FAIL-FAST] Missing KITTI label_02 file: {lbl_file}")
    pngs = sorted(seq_img_dir.glob("*.png"))
    if not pngs:
        raise RuntimeError(f"[CELL 1 FAIL-FAST] Zero PNG frames in {seq_img_dir}")
    if DRY_RUN:
        pngs = pngs[:DRY_RUN_FRAMES_PER_SEQ]
    items = [(int(p.stem), p) for p in pngs]
    SEQ_FRAME_PATHS[seq] = items
    total_discovered_frames += len(items)

if not DRY_RUN:
    expected_frames = 834 if EVAL_SCOPE == "3SEQ_834" else 8008
    if total_discovered_frames != expected_frames:
        raise RuntimeError(
            f"[CELL 1 FAIL-FAST] Expected {expected_frames} frames for EVAL_SCOPE={EVAL_SCOPE}, "
            f"found {total_discovered_frames}!"
        )


def parse_kitti_calib_p2(calib_path: Path) -> Dict[str, float]:
    if calib_path.is_file():
        for ln in calib_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if ln.startswith("P2:"):
                vals = [float(v) for v in ln.split()[1:13]]
                if len(vals) == 12:
                    return {
                        "f_u_px": vals[0],
                        "c_u_px": vals[2],
                        "f_v_px": vals[5],
                        "c_v_px": vals[6],
                        "depth_focal_ref_px": 721.5377,
                    }
    return {
        "f_u_px": 721.5377,
        "c_u_px": 609.5593,
        "f_v_px": 721.5377,
        "c_v_px": 172.8540,
        "depth_focal_ref_px": 721.5377,
    }


def parse_kitti_label02(lbl_path: Path) -> Tuple[Dict[int, List[Dict[str, Any]]], Dict[int, List[List[float]]]]:
    """Exact 17-column KITTI Tracking parser matching KLTN-ADAS v6.0 (`z_surface_m` closest bumper)."""
    by_frame: Dict[int, List[Dict[str, Any]]] = defaultdict(list)
    dontcare: Dict[int, List[List[float]]] = defaultdict(list)
    for ln in lbl_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        parts = ln.strip().split()
        if len(parts) < 17:
            continue
        f_idx = int(parts[0])
        tid = int(parts[1])
        ctype = parts[2]
        trunc = float(parts[3])
        occ = int(float(parts[4]))
        bbox = [float(parts[6]), float(parts[7]), float(parts[8]), float(parts[9])]
        h_m, w_m, l_m = float(parts[10]), float(parts[11]), float(parts[12])
        x_c, y_c, z_c = float(parts[13]), float(parts[14]), float(parts[15])
        ry = float(parts[16])
        if ctype == "DontCare":
            dontcare[f_idx].append(bbox)
            continue
        if ctype in ("Car", "Van"):
            k_cls = "Car"
        elif ctype == "Pedestrian":
            k_cls = "Pedestrian"
        elif ctype == "Cyclist":
            k_cls = "Cyclist"
        else:
            continue
        half_extent_z = 0.5 * (l_m * abs(math.sin(ry)) + w_m * abs(math.cos(ry)))
        z_surface_m = max(0.5, z_c - half_extent_z)
        by_frame[f_idx].append(
            {
                "track_id": tid,
                "kitti_class": k_cls,
                "truncated": trunc,
                "occluded": occ,
                "bbox": bbox,
                "w_m": w_m,
                "l_m": l_m,
                "x_cam_m": x_c,
                "y_cam_m": y_c,
                "z_cam_m": z_c,
                "z_surface_m": z_surface_m,
                "ry": ry,
            }
        )
    return by_frame, dontcare


CALIB_BY_SEQ: Dict[str, Dict[str, float]] = {}
GT_BY_SEQ: Dict[str, Tuple[Dict[int, List[Dict[str, Any]]], Dict[int, List[List[float]]]]] = {}
gt_class_totals: Dict[str, int] = defaultdict(int)

for seq in ACTIVE_SEQS:
    CALIB_BY_SEQ[seq] = parse_kitti_calib_p2(CALIB_DIR / f"{seq}.txt")
    gt_f, dc_f = parse_kitti_label02(LABEL02_DIR / f"{seq}.txt")
    GT_BY_SEQ[seq] = (gt_f, dc_f)
    valid_fids = {fi for fi, _ in SEQ_FRAME_PATHS[seq]}
    for fi in valid_fids:
        for g in gt_f.get(fi, []):
            gt_class_totals[g["kitti_class"]] += 1

if (not DRY_RUN) and EVAL_SCOPE == "FULL_21SEQ":
    exp_car_gt = int(V6_REF_REPORT["exp_2a_class_filtered_mot"]["Car"]["GT"])
    exp_ped_gt = int(V6_REF_REPORT["exp_2a_class_filtered_mot"]["Pedestrian"]["GT"])
    if gt_class_totals["Car"] != exp_car_gt or gt_class_totals["Pedestrian"] != exp_ped_gt:
        raise RuntimeError(
            f"[CELL 1 FAIL-FAST] GT count mismatch vs v6.0! "
            f"Got Car={gt_class_totals['Car']} (exp {exp_car_gt}), Ped={gt_class_totals['Pedestrian']} (exp {exp_ped_gt})."
        )


def load_sequence_bgr_ram(seq: str) -> List[Tuple[int, np.ndarray]]:
    """Pre-decode one sequence into CPU RAM with 8 threads before GPU timing (zero FUSE I/O jitter)."""
    items = SEQ_FRAME_PATHS[seq]

    def _read(pair: Tuple[int, Path]) -> Tuple[int, np.ndarray]:
        fidx, p = pair
        im = cv2.imread(str(p), cv2.IMREAD_COLOR)
        if im is None:
            raise RuntimeError(f"Failed to decode PNG frame: {p}")
        return fidx, im

    with ThreadPoolExecutor(max_workers=8) as ex:
        out = list(ex.map(_read, items))
    return out


sample_fidx, sample_bgr = load_sequence_bgr_ram("0000")[0]
print("=" * 88)
print("[CELL 1 PASS] KITTI TRACKING DATASET & 3D GROUND TRUTH VERIFIED")
print("=" * 88)
print(f"  • Sequences Active  : {len(ACTIVE_SEQS)} ({ACTIVE_SEQS[0]}..{ACTIVE_SEQS[-1]})")
print(f"  • Total Frames      : {total_discovered_frames} | Sample Frame 0000/{sample_fidx:06d} shape={sample_bgr.shape}")
print(f"  • GT Object Totals  : Car={gt_class_totals['Car']} | Pedestrian={gt_class_totals['Pedestrian']} | Cyclist={gt_class_totals['Cyclist']}")
```

### 7.3. Cell 2 — Lightweight Dependencies, Stubs & 4-Weight SHA-256 Verification

```python
# ==============================================================================
# CELL 2 — ONLINE LIGHTWEIGHT PACKAGES, ISOLATION STUBS & 4-WEIGHT SHA-256 AUDIT
# ==============================================================================
def _ensure_pkg(mod_name: str, pip_args: List[str]) -> None:
    if importlib.util.find_spec(mod_name) is None:
        print(f"  ⏳ Installing lightweight dependency `{mod_name}` ({' '.join(pip_args)})...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", *pip_args])

_ensure_pkg("onnxruntime", ["onnxruntime-gpu"])
_ensure_pkg("efficientnet_pytorch", ["efficientnet-pytorch", "--no-deps"])
_ensure_pkg("yacs", ["yacs"])
_ensure_pkg("loguru", ["loguru"])

import onnxruntime as ort

# Register surgical stub for `prefetch_generator` so neither HybridNets nor YOLOPX
# fails on unused training DataLoaderX imports!
if "prefetch_generator" not in sys.modules:
    sys.modules["prefetch_generator"] = types.SimpleNamespace(BackgroundGenerator=object)


class ProcessPeakVRAMMonitor:
    """Measures BOTH PyTorch allocator peak VRAM and full CUDA driver `cudaMemGetInfo` (`total - free`)
    used VRAM — 100% identical to KLTN-ADAS v6.0 (`1,738.88 MB`) and immune to Docker PID namespaces."""

    def __init__(self, device_index: int = 0) -> None:
        self.device_index = int(device_index)
        self.baseline_driver_mb: float = 0.0
        self.peak_driver_mb: float = 0.0

    def current_process_vram_mb(self) -> float:
        try:
            free_b, total_b = torch.cuda.mem_get_info(self.device_index)
            return float(total_b - free_b) / (1024 ** 2)
        except Exception:
            return float(torch.cuda.memory_reserved(self.device_index)) / (1024 ** 2)

    def reset(self) -> None:
        gc.collect()
        torch.cuda.empty_cache()
        torch.cuda.synchronize()
        torch.cuda.reset_peak_memory_stats(self.device_index)
        self.baseline_driver_mb = self.current_process_vram_mb()
        self.peak_driver_mb = self.baseline_driver_mb

    def sample(self) -> None:
        cur = self.current_process_vram_mb()
        if cur > self.peak_driver_mb:
            self.peak_driver_mb = cur

    def summary(self) -> Dict[str, float]:
        self.sample()
        torch_alloc_mb = float(torch.cuda.max_memory_allocated(self.device_index)) / (1024 ** 2)
        torch_res_mb = float(torch.cuda.max_memory_reserved(self.device_index)) / (1024 ** 2)
        return {
            "torch_peak_allocated_mb": round(torch_alloc_mb, 2),
            "torch_peak_reserved_mb": round(torch_res_mb, 2),
            "process_peak_total_mb": round(max(self.peak_driver_mb, torch_res_mb), 2),
        }


def compute_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


WEIGHTS_SHA256: Dict[str, str] = {}
WEIGHT_PATHS: Dict[str, Path] = {}

for w_name, w_info in DATASET_MANIFEST["weights"].items():
    w_path = BASELINE_PKG_DIR / w_info["rel_path"]
    if not w_path.is_file():
        raise RuntimeError(f"[CELL 2 FAIL-FAST] Missing weight file: {w_path}")
    actual_sha = compute_sha256(w_path)
    expected_sha = str(w_info["sha256"]).lower()
    if actual_sha.lower() != expected_sha:
        raise RuntimeError(
            f"[CELL 2 FAIL-FAST] SHA-256 mismatch for {w_name}! "
            f"Expected {expected_sha}, got {actual_sha}."
        )
    WEIGHTS_SHA256[w_name] = actual_sha
    WEIGHT_PATHS[w_name] = w_path

VRAM_MONITOR = ProcessPeakVRAMMonitor(0)

print("=" * 88)
print("[CELL 2 PASS] DEPENDENCIES READY & ALL 4 WEIGHTS SHA-256 VERIFIED")
print("=" * 88)
print(f"  • ONNX Runtime      : {ort.__version__} | Providers={ort.get_available_providers()}")
for wn, wh in WEIGHTS_SHA256.items():
    sz_mb = WEIGHT_PATHS[wn].stat().st_size / (1024 ** 2)
    print(f"  • [VERIFIED] {wn:<36} ({sz_mb:6.2f} MB) -> {wh[:16]}...{wh[-8:]}")
```

### 7.4. Cell 3 — Standardized `YOLOPv2Runner` (`FP16` + Dynamic `384x640` Unpad)

```python
# ==============================================================================
# CELL 3 — STANDARDIZED `YOLOPv2Runner` (TORCHSCRIPT FP16 + DYNAMIC UNPAD)
# ==============================================================================
def letterbox_fixed_hw(
    bgr_img: np.ndarray,
    target_hw: Tuple[int, int] = INPUT_HW,
    pad_color: Tuple[int, int, int] = (114, 114, 114),
) -> Tuple[np.ndarray, float, Tuple[int, int, int, int]]:
    """Aspect-ratio-preserving letterbox to exact `target_hw = (384, 640)` (`auto=False`).
    Returns `(padded_img, gain_r, (pad_top, pad_bottom, pad_left, pad_right))`."""
    h0, w0 = bgr_img.shape[:2]
    th, tw = int(target_hw[0]), int(target_hw[1])
    r = min(float(th) / float(h0), float(tw) / float(w0))
    new_w, new_h = int(round(w0 * r)), int(round(h0 * r))
    resized = (
        cv2.resize(bgr_img, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
        if (w0, h0) != (new_w, new_h)
        else bgr_img
    )
    dw = (tw - new_w) / 2.0
    dh = (th - new_h) / 2.0
    top, bottom = int(round(dh - 0.1)), int(round(dh + 0.1))
    left, right = int(round(dw - 0.1)), int(round(dw + 0.1))
    padded = cv2.copyMakeBorder(resized, top, bottom, left, right, cv2.BORDER_CONSTANT, value=pad_color)
    if padded.shape[:2] != (th, tw):
        padded = cv2.resize(padded, (tw, th), interpolation=cv2.INTER_LINEAR)
    return padded, r, (top, bottom, left, right)


def _load_isolated_module(mod_name: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(mod_name, str(file_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load spec for {file_path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


_yolopv2_utils = _load_isolated_module(
    "_yolopv2_isolated_utils", BASELINE_PKG_DIR / "code" / "YOLOPv2" / "utils" / "utils.py"
)


class YOLOPv2Runner:
    """Official `CAIC-AD/YOLOPv2` TorchScript runner with dynamic KITTI mask unpadding & 3-phase CUDA sync."""

    def __init__(
        self,
        weight_path: Path = WEIGHT_PATHS["yolopv2.pt"],
        device: torch.device = DEVICE,
        conf_thres: float = CONF_THRES,
        iou_thres: float = IOU_THRES,
        input_hw: Tuple[int, int] = INPUT_HW,
    ) -> None:
        self.device = device
        self.conf_thres = float(conf_thres)
        self.iou_thres = float(iou_thres)
        self.input_hw = input_hw
        self.precision_mode = "fp16_half"

        self.model = torch.jit.load(str(weight_path), map_location=device)
        self.model.to(device).eval()
        try:
            self.model.half()
            dummy = torch.zeros((1, 3, input_hw[0], input_hw[1]), device=device, dtype=torch.float16)
            with torch.no_grad():
                _ = self.model(dummy)
        except Exception:
            self.model = torch.jit.load(str(weight_path), map_location=device).to(device).eval()
            self.precision_mode = "amp_autocast_fp16"

    @torch.no_grad()
    def infer(self, bgr_img: np.ndarray) -> Dict[str, Any]:
        h0, w0 = bgr_img.shape[:2]
        th, tw = self.input_hw

        # Phase 1: Preprocess
        torch.cuda.synchronize(self.device)
        t0 = time.perf_counter()
        lb_bgr, gain, (pt, pb, pl, pr) = letterbox_fixed_hw(bgr_img, self.input_hw)
        rgb_chw = np.ascontiguousarray(lb_bgr[:, :, ::-1].transpose(2, 0, 1))
        x = torch.from_numpy(rgb_chw).to(self.device, non_blocking=True)
        x = (x.half() if self.precision_mode == "fp16_half" else x.float()) * (1.0 / 255.0)
        x = x.unsqueeze(0)
        torch.cuda.synchronize(self.device)
        t1 = time.perf_counter()

        # Phase 2: Network Forward
        if self.precision_mode == "fp16_half":
            (pred_list, anchor_grid), seg, ll = self.model(x)
        else:
            with torch.amp.autocast("cuda", dtype=torch.float16):
                (pred_list, anchor_grid), seg, ll = self.model(x)
        torch.cuda.synchronize(self.device)
        t2 = time.perf_counter()

        # Phase 3: Postprocess (Trace split + NMS + Dynamic Unpad & Resize of Drivable/Lane Masks)
        pred_cat = _yolopv2_utils.split_for_trace_model(list(pred_list), anchor_grid)
        det = _yolopv2_utils.non_max_suppression(
            pred_cat, conf_thres=self.conf_thres, iou_thres=self.iou_thres, classes=None, agnostic=False
        )[0]

        if det is not None and len(det) > 0:
            boxes = det[:, :4].clone().float()
            boxes[:, [0, 2]] = ((boxes[:, [0, 2]] - float(pl)) / max(gain, 1e-6)).clamp_(0.0, float(w0 - 1))
            boxes[:, [1, 3]] = ((boxes[:, [1, 3]] - float(pt)) / max(gain, 1e-6)).clamp_(0.0, float(h0 - 1))
            boxes_np = boxes.cpu().numpy()
            scores_np = det[:, 4].float().cpu().numpy()
        else:
            boxes_np = np.zeros((0, 4), dtype=np.float32)
            scores_np = np.zeros((0,), dtype=np.float32)

        y_slice_end = th - pb if pb > 0 else th
        x_slice_end = tw - pr if pr > 0 else tw
        da_crop = seg[:, :, pt:y_slice_end, pl:x_slice_end].float()
        da_up = torch.nn.functional.interpolate(da_crop, size=(h0, w0), mode="bilinear", align_corners=False)
        da_mask = torch.argmax(da_up, dim=1).squeeze(0).to(torch.uint8).cpu().numpy()

        ll_crop = ll[:, :, pt:y_slice_end, pl:x_slice_end].float()
        ll_up = torch.nn.functional.interpolate(ll_crop, size=(h0, w0), mode="bilinear", align_corners=False)
        ll_mask = (ll_up.squeeze(0).squeeze(0) >= 0.5).to(torch.uint8).cpu().numpy()

        torch.cuda.synchronize(self.device)
        t3 = time.perf_counter()

        pre_ms = (t1 - t0) * 1000.0
        fwd_ms = (t2 - t1) * 1000.0
        post_ms = (t3 - t2) * 1000.0
        return {
            "boxes_xyxy": boxes_np,
            "scores": scores_np,
            "da_mask": da_mask,
            "ll_mask": ll_mask,
            "timing_ms": {
                "preprocess": pre_ms,
                "forward": fwd_ms,
                "postprocess": post_ms,
                "total": pre_ms + fwd_ms + post_ms,
            },
        }


# Smoke-test on real KITTI frame 0000/000000.png
_t_runner = YOLOPv2Runner()
_t_out = _t_runner.infer(sample_bgr)
if _t_out["da_mask"].shape != sample_bgr.shape[:2] or int(_t_out["da_mask"].sum()) == 0:
    raise RuntimeError("[CELL 3 FAIL-FAST] YOLOPv2Runner produced invalid or empty drivable-area mask!")
if len(_t_out["boxes_xyxy"]) == 0 or not np.isfinite(_t_out["boxes_xyxy"]).all():
    raise RuntimeError("[CELL 3 FAIL-FAST] YOLOPv2Runner produced zero or non-finite boxes on 0000/000000.png!")
print("=" * 88)
print(
    f"[CELL 3 PASS] YOLOPv2Runner ({_t_runner.precision_mode}) | "
    f"BBoxes={len(_t_out['boxes_xyxy'])} | DrivablePx={int(_t_out['da_mask'].sum())} | "
    f"Total={_t_out['timing_ms']['total']:.2f} ms"
)
print("=" * 88)
del _t_runner, _t_out
gc.collect()
torch.cuda.empty_cache()
```

### 7.5. Cell 4 — Standardized `HybridNetsRunner` (Isolated `EfficientNet-B3` + `FP16`)

```python
# ==============================================================================
# CELL 4 — STANDARDIZED `HybridNetsRunner` (ISOLATED EFFICIENTNET-B3 + FP16)
# ==============================================================================
def _build_hybridnets_modules():
    """Load `HybridNetsBackbone` & postprocessing helpers while isolating `encoders` (EfficientNet-only,
    `weights=None`) and avoiding `sys.modules['utils']` collisions with YOLOPv2/YOLOPX."""
    hn_root = BASELINE_PKG_DIR / "code" / "HybridNets"

    # Build minimal isolated `encoders` package with ONLY `efficient_net_encoders`
    enc_pkg = types.ModuleType("encoders")
    enc_pkg.__path__ = [str(hn_root / "encoders")]
    sys.modules["encoders"] = enc_pkg

    _load_isolated_module("encoders._utils", hn_root / "encoders" / "_utils.py")
    _load_isolated_module("encoders._base", hn_root / "encoders" / "_base.py")
    eff_mod = _load_isolated_module("encoders.efficientnet", hn_root / "encoders" / "efficientnet.py")

    def _safe_get_encoder(name: str, in_channels: int = 3, depth: int = 5, weights=None, output_stride: int = 32, **kw):
        # Force `weights=None` because full `hybridnets.pth` state_dict is loaded immediately afterward!
        if name not in eff_mod.efficient_net_encoders:
            raise KeyError(f"Unsupported HybridNets encoder `{name}`")
        enc_cls = eff_mod.efficient_net_encoders[name]["encoder"]
        params = dict(eff_mod.efficient_net_encoders[name]["params"])
        params.update(depth=depth)
        encoder = enc_cls(**params)
        encoder.set_in_channels(in_channels, pretrained=False)
        if output_stride != 32:
            encoder.make_dilated(output_stride)
        return encoder

    enc_pkg.get_encoder = _safe_get_encoder  # type: ignore[attr-defined]

    # Ensure `timm` stub exists if unused `import timm` runs at top of `backbone.py`
    if importlib.util.find_spec("timm") is None and "timm" not in sys.modules:
        sys.modules["timm"] = types.ModuleType("timm")

    old_sys_path = list(sys.path)
    saved_utils = {k: v for k, v in sys.modules.items() if k == "utils" or k.startswith("utils.")}
    for k in list(saved_utils.keys()):
        sys.modules.pop(k, None)
    sys.path.insert(0, str(hn_root))
    try:
        hn_constants = importlib.import_module("utils.constants")
        hn_utils = importlib.import_module("utils.utils")
        hn_backbone = importlib.import_module("backbone")
    finally:
        sys.path[:] = old_sys_path
        for k in [m for m in sys.modules if m == "utils" or m.startswith("utils.")]:
            sys.modules.pop(k, None)
        sys.modules.update(saved_utils)

    return hn_backbone.HybridNetsBackbone, hn_utils, hn_constants


_HybridNetsBackbone, _hn_utils, _hn_constants = _build_hybridnets_modules()


class HybridNetsRunner:
    """Official `datvuthanh/HybridNets` (`compound_coef=3`, `EfficientNet-B3 + BiFPN`) FP16 runner."""

    def __init__(
        self,
        weight_path: Path = WEIGHT_PATHS["hybridnets.pth"],
        device: torch.device = DEVICE,
        conf_thres: float = CONF_THRES,
        iou_thres: float = IOU_THRES,
        input_hw: Tuple[int, int] = INPUT_HW,
    ) -> None:
        self.device = device
        self.conf_thres = float(conf_thres)
        self.iou_thres = float(iou_thres)
        self.input_hw = input_hw
        self.precision_mode = "fp16_half"

        hn_cfg = DATASET_MANIFEST["models"]["hybridnets"]
        ratios = [tuple(r) for r in hn_cfg["anchors_ratios"]]
        scales = [float(s) for s in hn_cfg["anchors_scales"]]

        state = torch.load(str(weight_path), map_location=device, weights_only=False)
        if isinstance(state, dict) and "model" in state and isinstance(state["model"], dict):
            state = state["model"]

        self.model = _HybridNetsBackbone(
            compound_coef=int(hn_cfg["compound_coef"]),
            num_classes=1,
            ratios=ratios,
            scales=scales,
            seg_classes=2,
            backbone_name=None,
            seg_mode=_hn_constants.MULTICLASS_MODE,
        )
        self.model.load_state_dict(state, strict=True)
        del state
        self.model.requires_grad_(False)
        self.model.to(device).eval().half()

        self.regress_boxes = _hn_utils.BBoxTransform()
        self.clip_boxes = _hn_utils.ClipBoxes()
        self.mean_gpu = torch.tensor([0.485, 0.456, 0.406], device=device, dtype=torch.float16).view(1, 3, 1, 1)
        self.inv_std_gpu = (1.0 / torch.tensor([0.229, 0.224, 0.225], device=device, dtype=torch.float16)).view(1, 3, 1, 1)

    @torch.no_grad()
    def infer(self, bgr_img: np.ndarray) -> Dict[str, Any]:
        h0, w0 = bgr_img.shape[:2]
        th, tw = self.input_hw

        # Phase 1: Preprocess (`384 x 640`, RGB + ImageNet normalization on GPU)
        torch.cuda.synchronize(self.device)
        t0 = time.perf_counter()
        lb_bgr, gain, (pt, pb, pl, pr) = letterbox_fixed_hw(bgr_img, self.input_hw)
        rgb_chw = np.ascontiguousarray(lb_bgr[:, :, ::-1].transpose(2, 0, 1))
        x = torch.from_numpy(rgb_chw).to(self.device, non_blocking=True).half().unsqueeze(0) * (1.0 / 255.0)
        x = (x - self.mean_gpu) * self.inv_std_gpu
        torch.cuda.synchronize(self.device)
        t1 = time.perf_counter()

        # Phase 2: Network Forward
        _, regression, classification, anchors, seg = self.model(x)
        torch.cuda.synchronize(self.device)
        t2 = time.perf_counter()

        # Phase 3: Postprocess (Anchor box decode + batched NMS + Multiclass Seg Unpad/Resize)
        preds = _hn_utils.postprocess(
            x, anchors, regression, classification, self.regress_boxes, self.clip_boxes, self.conf_thres, self.iou_thres
        )[0]
        rois = preds["rois"]
        if len(rois) > 0:
            boxes_np = np.asarray(rois, dtype=np.float32).copy()
            boxes_np[:, [0, 2]] = np.clip((boxes_np[:, [0, 2]] - float(pl)) / max(gain, 1e-6), 0.0, float(w0 - 1))
            boxes_np[:, [1, 3]] = np.clip((boxes_np[:, [1, 3]] - float(pt)) / max(gain, 1e-6), 0.0, float(h0 - 1))
            scores_np = np.asarray(preds["scores"], dtype=np.float32)
        else:
            boxes_np = np.zeros((0, 4), dtype=np.float32)
            scores_np = np.zeros((0,), dtype=np.float32)

        y_slice_end = th - pb if pb > 0 else th
        x_slice_end = tw - pr if pr > 0 else tw
        seg_crop = seg[:, :, pt:y_slice_end, pl:x_slice_end]
        seg_cls = torch.argmax(seg_crop, dim=1).squeeze(0).to(torch.uint8).cpu().numpy()
        seg_full = cv2.resize(seg_cls, (w0, h0), interpolation=cv2.INTER_NEAREST)
        da_mask = (seg_full == 1).astype(np.uint8)
        ll_mask = (seg_full == 2).astype(np.uint8)

        torch.cuda.synchronize(self.device)
        t3 = time.perf_counter()

        pre_ms = (t1 - t0) * 1000.0
        fwd_ms = (t2 - t1) * 1000.0
        post_ms = (t3 - t2) * 1000.0
        return {
            "boxes_xyxy": boxes_np,
            "scores": scores_np,
            "da_mask": da_mask,
            "ll_mask": ll_mask,
            "timing_ms": {
                "preprocess": pre_ms,
                "forward": fwd_ms,
                "postprocess": post_ms,
                "total": pre_ms + fwd_ms + post_ms,
            },
        }


# Smoke-test on real KITTI frame 0000/000000.png
_hn_runner = HybridNetsRunner()
_hn_out = _hn_runner.infer(sample_bgr)
if _hn_out["da_mask"].shape != sample_bgr.shape[:2] or int(_hn_out["da_mask"].sum()) == 0:
    raise RuntimeError("[CELL 4 FAIL-FAST] HybridNetsRunner produced invalid or empty drivable-area mask!")
if len(_hn_out["boxes_xyxy"]) == 0 or not np.isfinite(_hn_out["boxes_xyxy"]).all():
    raise RuntimeError("[CELL 4 FAIL-FAST] HybridNetsRunner produced zero or non-finite boxes on 0000/000000.png!")
print("=" * 88)
print(
    f"[CELL 4 PASS] HybridNetsRunner ({_hn_runner.precision_mode}) | "
    f"BBoxes={len(_hn_out['boxes_xyxy'])} | DrivablePx={int(_hn_out['da_mask'].sum())} | "
    f"Total={_hn_out['timing_ms']['total']:.2f} ms"
)
print("=" * 88)
del _hn_runner, _hn_out
gc.collect()
torch.cuda.empty_cache()
```

### 7.6. Cell 4b — Standardized `YOLOPXRunner` (*Pattern Recognition* Q1 2024 Anchor-Free + `FP16`)

```python
# ==============================================================================
# CELL 4b — STANDARDIZED `YOLOPXRunner` (PATTERN RECOGNITION Q1 2024 ANCHOR-FREE)
# ==============================================================================
def _build_yolopx_modules():
    ypx_root = BASELINE_PKG_DIR / "code" / "YOLOPX"
    if str(ypx_root) not in sys.path:
        sys.path.insert(0, str(ypx_root))
    from lib.config import cfg as ypx_cfg
    from lib.models import get_net as ypx_get_net
    from lib.core.general import non_max_suppression as ypx_nms
    return ypx_cfg, ypx_get_net, ypx_nms


_ypx_cfg, _ypx_get_net, _ypx_nms = _build_yolopx_modules()


class YOLOPXRunner:
    """Official `jiaoZ7688/YOLOPX` (`ELANNet + PaFPNELAN + YOLOXHead` anchor-free, 32.9M) FP16 runner."""

    def __init__(
        self,
        weight_path: Path = WEIGHT_PATHS["yolopx_epoch-195.pth"],
        device: torch.device = DEVICE,
        conf_thres: float = CONF_THRES,
        iou_thres: float = IOU_THRES,
        input_hw: Tuple[int, int] = INPUT_HW,
    ) -> None:
        self.device = device
        self.conf_thres = float(conf_thres)
        self.iou_thres = float(iou_thres)
        self.input_hw = input_hw
        self.precision_mode = "fp16_half"

        self.model = _ypx_get_net(_ypx_cfg)
        # Load on CPU first and immediately free ~262 MB AdamW optimizer buffers before moving to GPU!
        ckpt = torch.load(str(weight_path), map_location="cpu", weights_only=False)
        state_dict = ckpt["state_dict"] if isinstance(ckpt, dict) and "state_dict" in ckpt else ckpt
        self.model.load_state_dict(state_dict, strict=True)
        del ckpt, state_dict
        gc.collect()
        torch.cuda.empty_cache()

        self.model.eval()
        self.model.requires_grad_(False)
        # Structural Conv+BN & RepConv fusion MUST run inside `torch.no_grad()` AFTER `requires_grad_(False)`
        # so `RepConv.fuse_repvgg_block` creates pure leaf Parameters (fixes PyTorch 2.11 leaf-variable error!)
        if hasattr(self.model, "fuse"):
            import io, contextlib
            with torch.no_grad(), contextlib.redirect_stdout(io.StringIO()):
                self.model.fuse()
            for p in self.model.parameters():
                p.detach_()
                p.requires_grad_(False)

        # Cache static GPU coordinate grids in YOLOXHead.decode_outputs (zero mathematical difference,
        # eliminates per-frame CPU arange/meshgrid host->device synchronization spikes, matching HybridNets!)
        det_head = self.model.model[self.model.detector_index]
        det_head._gpu_grid_cache = {}

        def _cached_decode_outputs(head_self, outputs, dtype):
            key = (tuple((int(h), int(w)) for h, w in head_self.hw), outputs.device, outputs.dtype)
            cached = head_self._gpu_grid_cache.get(key)
            if cached is None:
                grids, strides = [], []
                for (hsize, wsize), stride in zip(head_self.hw, head_self.strides):
                    yv, xv = torch.meshgrid(
                        torch.arange(hsize, device=outputs.device),
                        torch.arange(wsize, device=outputs.device),
                        indexing="ij",
                    )
                    grid = torch.stack((xv, yv), 2).view(1, -1, 2)
                    grids.append(grid)
                    strides.append(torch.full((*grid.shape[:2], 1), stride, device=outputs.device))
                cached = (
                    torch.cat(grids, dim=1).to(outputs.dtype),
                    torch.cat(strides, dim=1).to(outputs.dtype),
                )
                head_self._gpu_grid_cache[key] = cached
            grids_t, strides_t = cached
            out = outputs.clone()
            out[..., :2] = (out[..., :2] + grids_t) * strides_t
            out[..., 2:4] = torch.exp(out[..., 2:4]) * strides_t
            return out

        det_head.decode_outputs = types.MethodType(_cached_decode_outputs, det_head)

        self.model.to(device).eval().half()

        self.mean_gpu = torch.tensor([0.485, 0.456, 0.406], device=device, dtype=torch.float16).view(1, 3, 1, 1)
        self.inv_std_gpu = (1.0 / torch.tensor([0.229, 0.224, 0.225], device=device, dtype=torch.float16)).view(1, 3, 1, 1)

    @torch.no_grad()
    def infer(self, bgr_img: np.ndarray) -> Dict[str, Any]:
        h0, w0 = bgr_img.shape[:2]
        th, tw = self.input_hw

        # Phase 1: Preprocess (`384 x 640`, RGB + ImageNet normalization)
        torch.cuda.synchronize(self.device)
        t0 = time.perf_counter()
        lb_bgr, gain, (pt, pb, pl, pr) = letterbox_fixed_hw(bgr_img, self.input_hw)
        rgb_chw = np.ascontiguousarray(lb_bgr[:, :, ::-1].transpose(2, 0, 1))
        x = torch.from_numpy(rgb_chw).to(self.device, non_blocking=True).half().unsqueeze(0) * (1.0 / 255.0)
        x = (x - self.mean_gpu) * self.inv_std_gpu
        torch.cuda.synchronize(self.device)
        t1 = time.perf_counter()

        # Phase 2: Network Forward
        det_out, da_seg_out, ll_seg_out = self.model(x)
        inf_out, _ = det_out
        torch.cuda.synchronize(self.device)
        t2 = time.perf_counter()

        # Phase 3: Postprocess (NMS + Dynamic Unpad & Bilinear Resize)
        det = _ypx_nms(
            inf_out, conf_thres=self.conf_thres, iou_thres=self.iou_thres, classes=None, agnostic=False
        )[0]
        if det is not None and len(det) > 0:
            boxes = det[:, :4].clone().float()
            boxes[:, [0, 2]] = ((boxes[:, [0, 2]] - float(pl)) / max(gain, 1e-6)).clamp_(0.0, float(w0 - 1))
            boxes[:, [1, 3]] = ((boxes[:, [1, 3]] - float(pt)) / max(gain, 1e-6)).clamp_(0.0, float(h0 - 1))
            boxes_np = boxes.cpu().numpy()
            scores_np = det[:, 4].float().cpu().numpy()
        else:
            boxes_np = np.zeros((0, 4), dtype=np.float32)
            scores_np = np.zeros((0,), dtype=np.float32)

        y_slice_end = th - pb if pb > 0 else th
        x_slice_end = tw - pr if pr > 0 else tw

        da_crop = da_seg_out[:, :, pt:y_slice_end, pl:x_slice_end].float()
        da_up = torch.nn.functional.interpolate(da_crop, size=(h0, w0), mode="bilinear", align_corners=False)
        da_mask = torch.argmax(da_up, dim=1).squeeze(0).to(torch.uint8).cpu().numpy()

        ll_crop = ll_seg_out[:, :, pt:y_slice_end, pl:x_slice_end].float()
        ll_up = torch.nn.functional.interpolate(ll_crop, size=(h0, w0), mode="bilinear", align_corners=False)
        ll_mask = torch.argmax(ll_up, dim=1).squeeze(0).to(torch.uint8).cpu().numpy()

        torch.cuda.synchronize(self.device)
        t3 = time.perf_counter()

        pre_ms = (t1 - t0) * 1000.0
        fwd_ms = (t2 - t1) * 1000.0
        post_ms = (t3 - t2) * 1000.0
        return {
            "boxes_xyxy": boxes_np,
            "scores": scores_np,
            "da_mask": da_mask,
            "ll_mask": ll_mask,
            "timing_ms": {
                "preprocess": pre_ms,
                "forward": fwd_ms,
                "postprocess": post_ms,
                "total": pre_ms + fwd_ms + post_ms,
            },
        }


# Smoke-test on real KITTI frame 0000/000000.png
_ypx_runner = YOLOPXRunner()
_ypx_out = _ypx_runner.infer(sample_bgr)
if _ypx_out["da_mask"].shape != sample_bgr.shape[:2] or int(_ypx_out["da_mask"].sum()) == 0:
    raise RuntimeError("[CELL 4b FAIL-FAST] YOLOPXRunner produced invalid or empty drivable-area mask!")
if len(_ypx_out["boxes_xyxy"]) == 0 or not np.isfinite(_ypx_out["boxes_xyxy"]).all():
    raise RuntimeError("[CELL 4b FAIL-FAST] YOLOPXRunner produced zero or non-finite boxes on 0000/000000.png!")
print("=" * 88)
print(
    f"[CELL 4b PASS] YOLOPXRunner ({_ypx_runner.precision_mode}) | "
    f"BBoxes={len(_ypx_out['boxes_xyxy'])} | DrivablePx={int(_ypx_out['da_mask'].sum())} | "
    f"Total={_ypx_out['timing_ms']['total']:.2f} ms"
)
print("=" * 88)
del _ypx_runner, _ypx_out
gc.collect()
torch.cuda.empty_cache()
```

### 7.7. Cell 5 — Shared Scenario-B Modules (`StandaloneByteTracker` + `DA-V2 ORT-CUDA` + `DepthTTCExtractor`)

```python
# ==============================================================================
# CELL 5 — SHARED SCENARIO-B COMPONENTS (`StandaloneByteTracker` + `DA-V2` + `TTC`)
# ==============================================================================
try:
    import lap as _bt_lap_mod  # type: ignore
except Exception:
    _bt_lap_mod = None
try:
    from scipy.optimize import linear_sum_assignment as _bt_scipy_lsa
except Exception:
    _bt_scipy_lsa = None


def _bt_xyxy_to_xyah(b: np.ndarray) -> np.ndarray:
    w, h = max(1.0, float(b[2] - b[0])), max(1.0, float(b[3] - b[1]))
    return np.array([b[0] + 0.5 * w, b[1] + 0.5 * h, w / h, h], dtype=np.float64)


def _bt_xyah_to_xyxy(s: np.ndarray) -> np.ndarray:
    h = max(1.0, float(s[3]))
    w = max(1.0, float(s[2]) * h)
    return np.array([s[0] - 0.5 * w, s[1] - 0.5 * h, s[0] + 0.5 * w, s[1] + 0.5 * h], dtype=np.float64)


def _bt_iou_matrix(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    if len(a) == 0 or len(b) == 0:
        return np.zeros((len(a), len(b)), dtype=np.float64)
    inter = np.maximum(0.0, np.minimum(a[:, None, 2], b[None, :, 2]) - np.maximum(a[:, None, 0], b[None, :, 0])) * np.maximum(
        0.0, np.minimum(a[:, None, 3], b[None, :, 3]) - np.maximum(a[:, None, 1], b[None, :, 1])
    )
    ua = np.maximum(0.0, a[:, 2] - a[:, 0]) * np.maximum(0.0, a[:, 3] - a[:, 1])
    ub = np.maximum(0.0, b[:, 2] - b[:, 0]) * np.maximum(0.0, b[:, 3] - b[:, 1])
    return inter / np.maximum(1e-6, ua[:, None] + ub[None, :] - inter)


def _bt_linear_assignment(cost: np.ndarray, thresh: float):
    nr, nc = cost.shape
    if nr == 0 or nc == 0:
        return [], list(range(nr)), list(range(nc))
    matches = []
    if _bt_lap_mod is not None:
        _, x, _ = _bt_lap_mod.lapjv(cost, extend_cost=True, cost_limit=float(thresh))
        for r, c in enumerate(x):
            if c >= 0:
                matches.append((r, int(c)))
    elif _bt_scipy_lsa is not None:
        rs, cs = _bt_scipy_lsa(cost)
        for r, c in zip(rs.tolist(), cs.tolist()):
            if cost[r, c] <= thresh:
                matches.append((r, c))
    else:
        pairs = sorted(((float(cost[r, c]), r, c) for r in range(nr) for c in range(nc) if cost[r, c] <= thresh))
        ur, uc = set(), set()
        for _, r, c in pairs:
            if r not in ur and c not in uc:
                matches.append((r, c))
                ur.add(r)
                uc.add(c)
    mr, mc = {r for r, _ in matches}, {c for _, c in matches}
    return matches, [r for r in range(nr) if r not in mr], [c for c in range(nc) if c not in mc]


class _ByteKalman8D:
    def __init__(self) -> None:
        self._F = np.eye(8, dtype=np.float64)
        for i in range(4):
            self._F[i, i + 4] = 1.0
        self._std_pos, self._std_vel = 1.0 / 20.0, 1.0 / 160.0

    def initiate(self, xyah: np.ndarray):
        mean = np.r_[xyah, np.zeros(4, dtype=np.float64)]
        h = max(1.0, float(xyah[3]))
        std = np.array(
            [2 * self._std_pos * h, 2 * self._std_pos * h, 1e-2, 2 * self._std_pos * h,
             10 * self._std_vel * h, 10 * self._std_vel * h, 1e-5, 10 * self._std_vel * h],
            dtype=np.float64,
        )
        return mean, np.diag(std * std)

    def predict(self, mean: np.ndarray, cov: np.ndarray):
        h = max(1.0, float(mean[3]))
        std = np.array(
            [self._std_pos * h, self._std_pos * h, 1e-2, self._std_pos * h,
             self._std_vel * h, self._std_vel * h, 1e-5, self._std_vel * h],
            dtype=np.float64,
        )
        return self._F @ mean, self._F @ cov @ self._F.T + np.diag(std * std)

    def update(self, mean: np.ndarray, cov: np.ndarray, xyah: np.ndarray):
        h = max(1.0, float(mean[3]))
        r_std = np.array([self._std_pos * h, self._std_pos * h, 1e-1, self._std_pos * h], dtype=np.float64)
        S = cov[:4, :4] + np.diag(r_std * r_std)
        K = np.linalg.solve(S, cov[:4, :]).T
        return mean + K @ (xyah - mean[:4]), cov - K @ S @ K.T


class _ByteSTrack:
    def __init__(self, det: Dict[str, Any], kf: _ByteKalman8D) -> None:
        self.track_id = 0
        self.mean, self.cov = kf.initiate(_bt_xyxy_to_xyah(np.asarray(det["bbox"], dtype=np.float64)))
        self.score = float(det["confidence"])
        self.class_id = int(det.get("class_id", 2))
        self.class_name = str(det.get("class", "car"))
        self.state, self.is_activated, self.frame_id, self.tracklet_len = "NEW", False, 0, 0

    @property
    def xyxy(self) -> np.ndarray:
        return _bt_xyah_to_xyxy(self.mean[:4])

    def predict(self, kf: _ByteKalman8D) -> None:
        if self.state != "TRACKED":
            self.mean[7] = 0.0
        self.mean, self.cov = kf.predict(self.mean, self.cov)

    def activate(self, track_id: int, frame_id: int) -> None:
        self.track_id = int(track_id)
        self.state = "TRACKED"
        self.is_activated = (frame_id == 1)
        self.frame_id = frame_id
        self.tracklet_len = 0

    def _apply_det(self, det: Dict[str, Any], kf: _ByteKalman8D, frame_id: int, inc_len: bool) -> None:
        self.mean, self.cov = kf.update(self.mean, self.cov, _bt_xyxy_to_xyah(np.asarray(det["bbox"], dtype=np.float64)))
        self.score = float(det["confidence"])
        self.class_id = int(det.get("class_id", 2))
        self.class_name = str(det.get("class", "car"))
        self.state, self.is_activated, self.frame_id = "TRACKED", True, frame_id
        self.tracklet_len = (self.tracklet_len + 1) if inc_len else 0


class StandaloneByteTracker:
    """100% identical `StandaloneByteTracker` (`high=0.50, low=0.30, new=0.60, buffer=30`) from KLTN-ADAS v6.0."""

    def __init__(
        self,
        track_high_thresh: float = 0.50,
        track_low_thresh: float = 0.30,
        new_track_thresh: float = 0.60,
        track_buffer: int = 30,
        match_thresh: float = 0.80,
        fuse_score: bool = True,
    ) -> None:
        self.track_high_thresh = float(track_high_thresh)
        self.track_low_thresh = float(track_low_thresh)
        self.new_track_thresh = float(new_track_thresh)
        self.max_time_lost = max(1, int(track_buffer))
        self.match_thresh = float(match_thresh)
        self.fuse_score = bool(fuse_score)
        self._kf = _ByteKalman8D()
        self.reset()

    def reset(self) -> None:
        self.tracked_stracks: List[_ByteSTrack] = []
        self.lost_stracks: List[_ByteSTrack] = []
        self.removed_stracks: List[_ByteSTrack] = []
        self.frame_id, self._next_id = 0, 1

    def _alloc_id(self) -> int:
        tid = self._next_id
        self._next_id += 1
        return tid

    def update(self, detections: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        self.frame_id += 1
        dets_high = [d for d in detections if float(d["confidence"]) >= self.track_high_thresh]
        dets_low = [d for d in detections if self.track_low_thresh <= float(d["confidence"]) < self.track_high_thresh]
        unconfirmed = [t for t in self.tracked_stracks if not t.is_activated]
        tracked = [t for t in self.tracked_stracks if t.is_activated]
        seen, strack_pool = set(), []
        for t in tracked + self.lost_stracks:
            if t.track_id not in seen:
                seen.add(t.track_id)
                strack_pool.append(t)
        for t in strack_pool + unconfirmed:
            t.predict(self._kf)
        activated, refind, lost, removed = [], [], [], []
        if strack_pool and dets_high:
            ious = _bt_iou_matrix(
                np.asarray([t.xyxy for t in strack_pool], dtype=np.float64),
                np.asarray([d["bbox"] for d in dets_high], dtype=np.float64),
            )
            if self.fuse_score:
                ious = ious * np.asarray([float(d["confidence"]) for d in dets_high], dtype=np.float64)[None, :]
            m1, ut1, ud1 = _bt_linear_assignment(1.0 - ious, self.match_thresh)
        else:
            m1, ut1, ud1 = [], list(range(len(strack_pool))), list(range(len(dets_high)))
        for it, idet in m1:
            trk = strack_pool[it]
            if trk.state == "TRACKED":
                trk._apply_det(dets_high[idet], self._kf, self.frame_id, True)
                activated.append(trk)
            else:
                trk._apply_det(dets_high[idet], self._kf, self.frame_id, False)
                refind.append(trk)
        r_tracked = [strack_pool[i] for i in ut1 if strack_pool[i].state == "TRACKED"]
        if r_tracked and dets_low:
            m2, ut2, _ = _bt_linear_assignment(
                1.0 - _bt_iou_matrix(
                    np.asarray([t.xyxy for t in r_tracked], dtype=np.float64),
                    np.asarray([d["bbox"] for d in dets_low], dtype=np.float64),
                ),
                0.5,
            )
        else:
            m2, ut2 = [], list(range(len(r_tracked)))
        for it, idet in m2:
            r_tracked[it]._apply_det(dets_low[idet], self._kf, self.frame_id, True)
            activated.append(r_tracked[it])
        for it in ut2:
            if r_tracked[it].state != "LOST":
                r_tracked[it].state = "LOST"
                lost.append(r_tracked[it])
        rem_high = [dets_high[i] for i in ud1]
        if unconfirmed and rem_high:
            ious3 = _bt_iou_matrix(
                np.asarray([t.xyxy for t in unconfirmed], dtype=np.float64),
                np.asarray([d["bbox"] for d in rem_high], dtype=np.float64),
            )
            if self.fuse_score:
                ious3 = ious3 * np.asarray([float(d["confidence"]) for d in rem_high], dtype=np.float64)[None, :]
            m3, uuc, ud3 = _bt_linear_assignment(1.0 - ious3, 0.7)
        else:
            m3, uuc, ud3 = [], list(range(len(unconfirmed))), list(range(len(rem_high)))
        for it, idet in m3:
            unconfirmed[it]._apply_det(rem_high[idet], self._kf, self.frame_id, True)
            activated.append(unconfirmed[it])
        for it in uuc:
            unconfirmed[it].state = "REMOVED"
            removed.append(unconfirmed[it])
        for idet in ud3:
            det = rem_high[idet]
            if float(det["confidence"]) >= self.new_track_thresh:
                nt = _ByteSTrack(det, self._kf)
                nt.activate(self._alloc_id(), self.frame_id)
                activated.append(nt)
        for trk in self.lost_stracks:
            if (self.frame_id - trk.frame_id) > self.max_time_lost:
                trk.state = "REMOVED"
                removed.append(trk)
        active_map = {t.track_id: t for t in [t for t in self.tracked_stracks if t.state == "TRACKED"] + activated + refind}
        self.tracked_stracks = list(active_map.values())
        rem_ids = {t.track_id for t in removed}
        self.lost_stracks = list(
            {t.track_id: t for t in self.lost_stracks + lost if t.track_id not in active_map and t.track_id not in rem_ids}.values()
        )
        return [
            {
                "track_id": int(t.track_id),
                "class": t.class_name,
                "class_id": t.class_id,
                "confidence": float(t.score),
                "bbox": np.rint(t.xyxy).astype(int).tolist(),
                "is_collision_target": True,
            }
            for t in self.tracked_stracks
            if t.is_activated
        ]


_IMAGENET_MEAN_NP = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(1, 3, 1, 1)
_IMAGENET_INV_STD_NP = (1.0 / np.array([0.229, 0.224, 0.225], dtype=np.float32)).reshape(1, 3, 1, 1)


class DepthAnythingV2ORT:
    """Sealed `depth_anything_v2_vits_154x518.onnx` ORT-CUDA Mixed-FP16 runner matching KLTN-ADAS v6.0."""

    def __init__(self, onnx_path: Path = WEIGHT_PATHS["depth_anything_v2_vits_154x518.onnx"]) -> None:
        sess_opts = ort.SessionOptions()
        sess_opts.log_severity_level = 3  # Suppress benign ORT 1.32 plugin-EP discovery warnings on CUDA 13
        sess_opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        providers = [
            ("CUDAExecutionProvider", {"device_id": 0, "cudnn_conv_algo_search": "HEURISTIC"}),
            "CPUExecutionProvider",
        ]
        self.sess = ort.InferenceSession(str(onnx_path), sess_options=sess_opts, providers=providers)
        active_provs = self.sess.get_providers()
        if "CUDAExecutionProvider" not in active_provs:
            raise RuntimeError(
                f"[CELL 5 FAIL-FAST] DepthAnythingV2ORT failed to bind CUDAExecutionProvider! Active={active_provs}"
            )
        inp = self.sess.get_inputs()[0]
        self.in_name = inp.name
        self.in_dtype = np.float16 if "float16" in str(inp.type).lower() else np.float32
        self.out_name = self.sess.get_outputs()[0].name
        self.out_hw = (154, 518)

    def infer_depth(self, bgr_img: np.ndarray) -> np.ndarray:
        resized_bgr = cv2.resize(bgr_img, (self.out_hw[1], self.out_hw[0]), interpolation=cv2.INTER_LINEAR)
        rgb = resized_bgr[:, :, ::-1].transpose(2, 0, 1)
        nchw = np.ascontiguousarray(rgb, dtype=np.float32)[None, ...] * (1.0 / 255.0)
        norm = ((nchw - _IMAGENET_MEAN_NP) * _IMAGENET_INV_STD_NP).astype(self.in_dtype, copy=False)
        out = self.sess.run([self.out_name], {self.in_name: np.ascontiguousarray(norm)})[0]
        d_map = np.asarray(out, dtype=np.float32)
        if d_map.ndim == 4:
            d_map = d_map[0, 0]
        elif d_map.ndim == 3:
            d_map = d_map[0]
        return d_map


class DepthTTCExtractor:
    """Exact `DepthTTCExtractor` (`rx=0.20, rt=0.10, rb=0.25`, `2x2` Adaptive Kalman, Optical Looming TTC) from v6.0."""

    def __init__(self) -> None:
        self.kalman_trackers: Dict[int, Dict[str, Any]] = {}
        self.area_ema: Dict[int, float] = {}
        self.area_history: Dict[int, List[Tuple[float, float]]] = {}

    def reset(self) -> None:
        self.kalman_trackers.clear()
        self.area_ema.clear()
        self.area_history.clear()

    def _update_kalman_cv_2x2(
        self, tid: int, z_meas: float, timestamp_s: float, max_accel_mps2: float = 6.0
    ) -> Tuple[float, float, Optional[float], bool]:
        if tid not in self.kalman_trackers:
            self.kalman_trackers[tid] = {
                "x": np.array([float(z_meas), 0.0], dtype=np.float64),
                "P": np.diag([1.0, 4.0]),
                "last_ts": float(timestamp_s),
                "last_valid_ttc": None,
                "coast_count": 0,
            }
            return round(float(z_meas), 2), 0.0, None, False

        trk = self.kalman_trackers[tid]
        dt = max(0.01, min(0.5, float(timestamp_s) - float(trk["last_ts"])))
        trk["last_ts"] = float(timestamp_s)
        prev_v = float(trk["x"][1])

        F = np.array([[1.0, dt], [0.0, 1.0]], dtype=np.float64)
        G = np.array([0.5 * dt * dt, dt], dtype=np.float64)
        Q = np.outer(G, G) * (1.5 ** 2)

        trk["x"] = F @ trk["x"]
        trk["P"] = F @ trk["P"] @ F.T + Q

        z_prior = max(1.0, float(trk["x"][0]))
        R = 0.053 if z_prior < 15.0 else (0.271 if z_prior <= 40.0 else 3.388)
        H = np.array([1.0, 0.0], dtype=np.float64)
        y_res = float(z_meas) - float(H @ trk["x"])
        S = float(H @ trk["P"] @ H.T) + R
        K = (trk["P"] @ H.T) / max(1e-6, S)

        trk["x"] = trk["x"] + K * y_res
        trk["P"] = (np.eye(2) - np.outer(K, H)) @ trk["P"]

        max_dv = float(max_accel_mps2) * dt
        v_clamped = float(np.clip(trk["x"][1], prev_v - max_dv, prev_v + max_dv))
        trk["x"][1] = v_clamped

        z_est = max(0.5, float(trk["x"][0]))
        v_closing = -v_clamped
        is_coasting = False

        if v_closing > 0.30:
            ttc_val = max(0.1, round(z_est / v_closing, 2))
            trk["last_valid_ttc"] = ttc_val
            trk["coast_count"] = 0
        elif -0.50 <= v_closing <= 0.30:
            if trk["last_valid_ttc"] is not None and trk["coast_count"] < 4:
                ttc_val = trk["last_valid_ttc"]
                trk["coast_count"] += 1
                is_coasting = True
            else:
                ttc_val = None
        else:
            ttc_val = None
            trk["last_valid_ttc"] = None
            trk["coast_count"] = 0

        return round(z_est, 2), round(v_clamped, 2), ttc_val, is_coasting

    def _compute_optical_looming_ttc(self, tid: int, bbox: Sequence[float], timestamp_s: float) -> Optional[float]:
        raw_area = max(1.0, float((bbox[2] - bbox[0]) * (bbox[3] - bbox[1])))
        cur_ema = 0.70 * raw_area + 0.30 * self.area_ema.get(tid, raw_area)
        self.area_ema[tid] = cur_ema
        hist = self.area_history.setdefault(tid, [])
        hist.append((float(timestamp_s), cur_ema))
        if len(hist) > 8:
            hist.pop(0)
        if len(hist) >= 2:
            dt_a = hist[-1][0] - hist[0][0]
            d_a = hist[-1][1] - hist[0][1]
            if dt_a > 1e-4 and d_a > 1.0:
                return round(float((2.0 * cur_ema) / max(1.0, d_a / dt_a)), 1)
        return None

    def extract_objects_3d(
        self,
        d_compact: np.ndarray,
        tracks: Sequence[Dict[str, Any]],
        da_mask: np.ndarray,
        img_w: int,
        img_h: int,
        timestamp_s: float,
        cam_cfg: Dict[str, float],
    ) -> Tuple[List[Dict[str, Any]], str]:
        dh, dw = d_compact.shape[:2]
        sx, sy = dw / float(img_w), dh / float(img_h)
        f_scale = float(cam_cfg["f_u_px"]) / max(1.0, float(cam_cfg.get("depth_focal_ref_px", 721.5377)))
        alpha_cal = LIVE_LIDAR_ALPHA * f_scale
        beta_cal = LIVE_LIDAR_BETA * f_scale
        rx, rt, rb = 0.20, 0.10, 0.25

        if len(self.kalman_trackers) > 24:
            stale = [k for k, v in self.kalman_trackers.items() if (timestamp_s - float(v["last_ts"])) > 3.0]
            for st_id in stale:
                self.kalman_trackers.pop(st_id, None)
                self.area_ema.pop(st_id, None)
                self.area_history.pop(st_id, None)

        objects_3d: List[Dict[str, Any]] = []
        frame_gated_risk = "SAFE"
        for trk in tracks:
            tid = int(trk["track_id"])
            x1, y1, x2, y2 = [max(0, int(v)) for v in trk["bbox"]]
            x2, y2 = min(img_w, x2), min(img_h, y2)
            bw, bh = max(1, x2 - x1), max(1, y2 - y1)

            ix1 = max(0, min(dw - 1, int((x1 + rx * bw) * sx)))
            ix2 = max(ix1 + 1, min(dw, int((x2 - rx * bw) * sx)))
            iy1 = max(0, min(dh - 1, int((y1 + rt * bh) * sy)))
            iy2 = max(iy1 + 1, min(dh, int((y2 - rb * bh) * sy)))
            roi_np = d_compact[iy1:iy2, ix1:ix2]
            raw_z = float(np.median(roi_np)) if roi_np.size > 0 else 25.0
            calib_z = max(1.0, alpha_cal * raw_z + beta_cal)
            lat_x_m = round((((x1 + x2) / 2.0 - float(cam_cfg["c_u_px"])) * calib_z) / max(1.0, float(cam_cfg["f_u_px"])), 2)

            z_est, v_rel, ttc_val, is_coast = self._update_kalman_cv_2x2(tid, calib_z, timestamp_s, 6.0)
            looming_ttc = self._compute_optical_looming_ttc(tid, trk["bbox"], timestamp_s)

            # Ungated kinematic risk (used to compare Distance-Only vs Corridor-Gated on adjacent lanes)
            if (ttc_val is not None and ttc_val <= 1.60 and z_est <= 35.0) or z_est <= 3.5:
                risk = "CRITICAL_BRAKE"
            elif (ttc_val is not None and ttc_val <= 2.70 and z_est <= 40.0) or z_est <= 10.0:
                risk = "CAUTION"
            else:
                risk = "SAFE"

            # 2D Drivable-Area Corridor Gating:
            # In BDD100K, `drivable_area` covers visible asphalt BELOW the vehicle's rear tires/bumper
            # (pixels inside the vehicle body at `y2 - 2` are segmented as background == 0).
            # Probe the road-contact strip directly beneath `y2` across the central 50% of the vehicle width.
            x_l = max(0, min(img_w - 1, int(round(x1 + 0.25 * bw))))
            x_r = max(x_l + 1, min(img_w, int(round(x2 - 0.25 * bw))))
            if y2 < img_h - 4:
                probe_h = max(10, int(round(0.10 * bh)))
                py1 = min(img_h - 1, int(y2) + 1)
                py2 = min(img_h, py1 + probe_h)
                road_strip = da_mask[py1:py2, x_l:x_r]
                in_ego_lane = bool(road_strip.size > 0 and float(np.mean(road_strip > 0)) >= 0.25)
            else:
                # Vehicle clipped at bottom border (very close hazard): check horizontal road span at bottom 15 rows
                bx_mid = max(0, min(img_w - 1, int(round(0.5 * (x1 + x2)))))
                bot_band = da_mask[max(0, img_h - 15) : img_h, :]
                xs_road = np.where(bot_band > 0)[1]
                in_ego_lane = bool(xs_road.size > 0 and int(xs_road.min()) <= bx_mid <= int(xs_road.max()))

            if in_ego_lane:
                if risk == "CRITICAL_BRAKE":
                    frame_gated_risk = "CRITICAL_BRAKE"
                elif risk == "CAUTION" and frame_gated_risk != "CRITICAL_BRAKE":
                    frame_gated_risk = "CAUTION"

            objects_3d.append(
                {
                    **trk,
                    "raw_z_m": round(raw_z, 3),
                    "distance_m": z_est,
                    "lateral_x_m": lat_x_m,
                    "relative_speed_mps": v_rel,
                    "ttc_s": ttc_val,
                    "looming_ttc_s": looming_ttc,
                    "is_coasting": is_coast,
                    "in_ego_lane": in_ego_lane,
                    "risk_level": risk,
                }
            )
        return objects_3d, frame_gated_risk


# Smoke-test DepthAnythingV2ORT on CUDAExecutionProvider
_dep_test = DepthAnythingV2ORT()
_dmap_test = _dep_test.infer_depth(sample_bgr)
if _dmap_test.shape != (154, 518) or not np.isfinite(_dmap_test).all():
    raise RuntimeError(f"[CELL 5 FAIL-FAST] Invalid DepthAnythingV2 output shape={_dmap_test.shape}")
print("=" * 88)
print(
    f"[CELL 5 PASS] DepthAnythingV2ORT (CUDAExecutionProvider, in_dtype={_dep_test.in_dtype.__name__}) | "
    f"DepthMap={_dmap_test.shape} | MedianZ={float(np.median(_dmap_test)):.2f} m"
)
print("=" * 88)
del _dep_test, _dmap_test
gc.collect()
torch.cuda.empty_cache()
```

### 7.8. Cell 6 — Scenario A: Native 2D Standalone Benchmark (`8,008` Frames)

```python
# ==============================================================================
# CELL 6 — SCENARIO A: NATIVE 2D STANDALONE BENCHMARK (8,008 FRAMES, TESLA T4)
# ==============================================================================
BASELINE_FACTORY = [
    ("yolopv2", "YOLOPv2 (FP16)", YOLOPv2Runner),
    ("hybridnets", "HybridNets (FP16)", HybridNetsRunner),
    ("yolopx", "YOLOPX (FP16, Q1 2024)", YOLOPXRunner),
]

SCENARIO_A_SUMMARY: Dict[str, Dict[str, Any]] = {}
PER_FRAME_ROWS: List[Dict[str, Any]] = []

print("=" * 88)
print(f"[CELL 6] RUNNING SCENARIO A — NATIVE 2D STANDALONE ({total_discovered_frames} FRAMES/MODEL)")
print("=" * 88)

warmup_seq_frames = load_sequence_bgr_ram(ACTIVE_SEQS[0])

for m_key, m_label, runner_cls in BASELINE_FACTORY:
    seed_everything(GLOBAL_SEED)
    gc.collect()
    torch.cuda.empty_cache()
    VRAM_MONITOR.reset()

    t_start = time.perf_counter()
    runner = runner_cls()

    # Warmup (excluded from timing statistics)
    for w_i in range(WARMUP_FRAMES):
        _ = runner.infer(warmup_seq_frames[w_i % len(warmup_seq_frames)][1])
    torch.cuda.synchronize(DEVICE)
    VRAM_MONITOR.reset()

    pre_l, fwd_l, post_l, tot_l = [], [], [], []
    det_cnt_total = 0

    for s_idx, seq in enumerate(ACTIVE_SEQS, 1):
        seq_frames = load_sequence_bgr_ram(seq)
        for f_k, (fidx, bgr) in enumerate(seq_frames):
            res = runner.infer(bgr)
            if f_k == 0:
                VRAM_MONITOR.sample()
            tm = res["timing_ms"]
            pre_l.append(tm["preprocess"])
            fwd_l.append(tm["forward"])
            post_l.append(tm["postprocess"])
            tot_l.append(tm["total"])
            n_det = int(len(res["boxes_xyxy"]))
            det_cnt_total += n_det
            PER_FRAME_ROWS.append(
                {
                    "scenario": "A_native_2d",
                    "model": m_key,
                    "sequence": seq,
                    "frame_idx": fidx,
                    "preprocess_ms": round(tm["preprocess"], 4),
                    "forward_ms": round(tm["forward"], 4),
                    "postprocess_ms": round(tm["postprocess"], 4),
                    "depth_ms": 0.0,
                    "track_ttc_ms": 0.0,
                    "total_ms": round(tm["total"], 4),
                    "num_dets": n_det,
                }
            )
        VRAM_MONITOR.sample()
        del seq_frames
        if len(ACTIVE_SEQS) > 3 and (s_idx % 5 == 0 or s_idx == len(ACTIVE_SEQS)):
            print(f"    ... [{m_key} Scenario-A] {s_idx}/{len(ACTIVE_SEQS)} seqs ({len(tot_l)} frames, Mean={np.mean(tot_l):.2f}ms)", flush=True)

    vram_info = VRAM_MONITOR.summary()
    mean_ms = float(np.mean(tot_l))
    p95_ms = float(np.percentile(tot_l, 95))
    fps = 1000.0 / max(1e-6, mean_ms)

    SCENARIO_A_SUMMARY[f"{m_key}_fp16"] = {
        "label": m_label,
        "precision_mode": runner.precision_mode,
        "frames_evaluated": len(tot_l),
        "preprocess_ms": round(float(np.mean(pre_l)), 2),
        "forward_ms": round(float(np.mean(fwd_l)), 2),
        "postprocess_ms": round(float(np.mean(post_l)), 2),
        "mean_ms": round(mean_ms, 2),
        "p95_ms": round(p95_ms, 2),
        "fps": round(fps, 2),
        "peak_vram_mb": vram_info["torch_peak_allocated_mb"],
        "process_peak_vram_mb": vram_info["process_peak_total_mb"],
        "total_detections": det_cnt_total,
    }
    elapsed_s = time.perf_counter() - t_start
    print(
        f"  ✅ {m_label:<24} | Pre={np.mean(pre_l):4.2f}ms Fwd={np.mean(fwd_l):5.2f}ms Post={np.mean(post_l):4.2f}ms | "
        f"Mean={mean_ms:5.2f}ms (P95={p95_ms:5.2f}ms, {fps:5.2f} FPS) | "
        f"TorchVRAM={vram_info['torch_peak_allocated_mb']:6.1f}MB | Wall={elapsed_s:.1f}s",
        flush=True,
    )

    del runner
    gc.collect()
    torch.cuda.empty_cache()

del warmup_seq_frames
gc.collect()
```

### 7.9. Cell 7 — Scenario B: Augmented Fair 3D ADAS Benchmark (`8,008` Frames)

```python
# ==============================================================================
# CELL 7 — SCENARIO B: AUGMENTED FAIR 3D ADAS (`BASELINE + BYTETRACK + DA-V2`)
# ==============================================================================
SCENARIO_B_RECORDS: Dict[str, Dict[str, List[Dict[str, Any]]]] = {}
SCENARIO_B_TIMING: Dict[str, Dict[str, Any]] = {}

print("=" * 88)
print(f"[CELL 7] RUNNING SCENARIO B — AUGMENTED FAIR ADAS ({total_discovered_frames} FRAMES/MODEL)")
print("=" * 88)

warmup_seq_frames = load_sequence_bgr_ram(ACTIVE_SEQS[0])

for m_key, m_label, runner_cls in BASELINE_FACTORY:
    seed_everything(GLOBAL_SEED)
    gc.collect()
    torch.cuda.empty_cache()
    VRAM_MONITOR.reset()

    t_start = time.perf_counter()
    runner = runner_cls()
    dep_ort = DepthAnythingV2ORT()
    tracker = StandaloneByteTracker(
        track_high_thresh=0.50, track_low_thresh=0.30, new_track_thresh=0.60, track_buffer=30, match_thresh=0.80, fuse_score=True
    )
    depth_ttc = DepthTTCExtractor()

    # Full-pipeline 10-frame warmup (Det+Seg + ByteTrack + ORT-CUDA Depth + Kalman TTC)
    cam0 = CALIB_BY_SEQ[ACTIVE_SEQS[0]]
    for w_i in range(WARMUP_FRAMES):
        _, w_bgr = warmup_seq_frames[w_i % len(warmup_seq_frames)]
        w_res = runner.infer(w_bgr)
        w_dets = [
            {"bbox": w_res["boxes_xyxy"][k].tolist(), "confidence": float(w_res["scores"][k]), "class_id": 2, "class": "car"}
            for k in range(len(w_res["boxes_xyxy"]))
        ]
        w_trks = tracker.update(w_dets)
        w_dmap = dep_ort.infer_depth(w_bgr)
        _ = depth_ttc.extract_objects_3d(w_dmap, w_trks, w_res["da_mask"], w_bgr.shape[1], w_bgr.shape[0], w_i * 0.1, cam0)

    tracker.reset()
    depth_ttc.reset()
    torch.cuda.synchronize(DEVICE)
    VRAM_MONITOR.reset()

    det_seg_l, dep_l, trk_ttc_l, tot_ai_l = [], [], [], []
    recs_by_seq: Dict[str, List[Dict[str, Any]]] = {}

    for s_idx, seq in enumerate(ACTIVE_SEQS, 1):
        tracker.reset()
        depth_ttc.reset()
        cam_seq = CALIB_BY_SEQ[seq]
        seq_frames = load_sequence_bgr_ram(seq)
        seq_recs: List[Dict[str, Any]] = []

        for f_k, (fidx, bgr) in enumerate(seq_frames):
            h_im, w_im = bgr.shape[:2]
            ts_s = float(fidx) * 0.10

            # 1) Multi-task 2D Baseline (Det + Drivable + Lane)
            res = runner.infer(bgr)
            t_det_seg = res["timing_ms"]["total"]

            # 2) ByteTrack 8D Kalman Box Association
            t_bt0 = time.perf_counter()
            raw_dets = [
                {
                    "bbox": res["boxes_xyxy"][k].tolist(),
                    "confidence": float(res["scores"][k]),
                    "class_id": 2,
                    "class": "car",
                }
                for k in range(len(res["boxes_xyxy"]))
            ]
            tracks = tracker.update(raw_dets)
            t_bt1 = time.perf_counter()

            # 3) Depth Anything V2 ViT-S (ORT-CUDA Mixed-FP16, 154x518)
            torch.cuda.synchronize(DEVICE)
            t_dp0 = time.perf_counter()
            d_map = dep_ort.infer_depth(bgr)
            torch.cuda.synchronize(DEVICE)
            t_dp1 = time.perf_counter()
            if f_k == 0:
                VRAM_MONITOR.sample()

            # 4) ROI 20% Depth + 2x2 Adaptive Kalman TTC + 2D Drivable-Area Corridor Gating
            t_fus0 = time.perf_counter()
            objs_3d, frame_fcw_risk = depth_ttc.extract_objects_3d(
                d_map, tracks, res["da_mask"], w_im, h_im, ts_s, cam_seq
            )
            t_fus1 = time.perf_counter()

            dep_ms = (t_dp1 - t_dp0) * 1000.0
            trk_ttc_ms = ((t_bt1 - t_bt0) + (t_fus1 - t_fus0)) * 1000.0
            tot_ms = t_det_seg + dep_ms + trk_ttc_ms

            det_seg_l.append(t_det_seg)
            dep_l.append(dep_ms)
            trk_ttc_l.append(trk_ttc_ms)
            tot_ai_l.append(tot_ms)

            seq_recs.append(
                {
                    "sequence": seq,
                    "frame_idx": fidx,
                    "timestamp_s": ts_s,
                    "objects_3d": objs_3d,
                    "fcw_risk_level": frame_fcw_risk,
                }
            )
            PER_FRAME_ROWS.append(
                {
                    "scenario": "B_augmented_adas",
                    "model": f"{m_key}_plus_dav2",
                    "sequence": seq,
                    "frame_idx": fidx,
                    "preprocess_ms": round(res["timing_ms"]["preprocess"], 4),
                    "forward_ms": round(res["timing_ms"]["forward"], 4),
                    "postprocess_ms": round(res["timing_ms"]["postprocess"], 4),
                    "depth_ms": round(dep_ms, 4),
                    "track_ttc_ms": round(trk_ttc_ms, 4),
                    "total_ms": round(tot_ms, 4),
                    "num_dets": len(objs_3d),
                }
            )

        recs_by_seq[seq] = seq_recs
        VRAM_MONITOR.sample()
        del seq_frames
        if len(ACTIVE_SEQS) > 3 and (s_idx % 5 == 0 or s_idx == len(ACTIVE_SEQS)):
            print(f"    ... [{m_key} Scenario-B] {s_idx}/{len(ACTIVE_SEQS)} seqs ({len(tot_ai_l)} frames, Mean={np.mean(tot_ai_l):.2f}ms)", flush=True)

    vram_info = VRAM_MONITOR.summary()
    mean_ai_ms = float(np.mean(tot_ai_l))
    p95_ai_ms = float(np.percentile(tot_ai_l, 95))
    fps = 1000.0 / max(1e-6, mean_ai_ms)

    SCENARIO_B_RECORDS[m_key] = recs_by_seq
    SCENARIO_B_TIMING[m_key] = {
        "det_seg_ms": round(float(np.mean(det_seg_l)), 2),
        "depth_ort_ms": round(float(np.mean(dep_l)), 2),
        "track_ttc_gate_ms": round(float(np.mean(trk_ttc_l)), 2),
        "mean_ai_ms": round(mean_ai_ms, 2),
        "p95_ai_ms": round(p95_ai_ms, 2),
        "fps": round(fps, 2),
        "torch_peak_vram_mb": vram_info["torch_peak_allocated_mb"],
        "peak_vram_mb": vram_info["process_peak_total_mb"],
    }

    elapsed_s = time.perf_counter() - t_start
    print(
        f"  ✅ {m_key + ' + ByteTrack + DA-V2':<28} | DetSeg={np.mean(det_seg_l):5.2f}ms Depth={np.mean(dep_l):4.2f}ms "
        f"TrkTTC={np.mean(trk_ttc_l):4.2f}ms | Mean={mean_ai_ms:5.2f}ms (P95={p95_ai_ms:5.2f}ms, {fps:5.2f} FPS) | "
        f"ProcVRAM={vram_info['process_peak_total_mb']:6.1f}MB | Wall={elapsed_s:.1f}s",
        flush=True,
    )

    del runner, dep_ort, tracker, depth_ttc
    gc.collect()
    torch.cuda.empty_cache()

del warmup_seq_frames
gc.collect()
```

### 7.10. Cell 8 — Quantitative Evaluation (`Car Only` MOT, VRU Recall, 3D FCW & Adjacent-Lane Suppression)

```python
# ==============================================================================
# CELL 8 — QUANTITATIVE EVALUATION: `Car Only` MOT, VRU RECALL, 3D FCW & ADJ-LANE
# ==============================================================================
def bbox_iou_xyxy(a: Sequence[float], b: Sequence[float]) -> float:
    iw = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    ih = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = iw * ih
    if inter <= 0.0:
        return 0.0
    ua = max(1e-6, (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter)
    return inter / ua


def finalize_mot_bucket(st: Dict[str, Any]) -> Dict[str, Any]:
    gt_tot = max(1, int(st["gt_total"]))
    tp, fp, fn, idsw = int(st["tp"]), int(st["fp"]), int(st["fn"]), int(st["id_sw"])
    mota = 100.0 * (1.0 - (fp + fn + idsw) / float(gt_tot))
    motp = 100.0 * (float(st["iou_sum"]) / max(1, tp))
    prec = 100.0 * tp / max(1, tp + fp)
    rec = 100.0 * tp / float(gt_tot)
    deta = tp / max(1.0, float(tp + fp + fn))
    assa = float(st["idtp"]) / max(1.0, float(tp + fp + fn))
    hota = 100.0 * math.sqrt(max(0.0, deta * assa))
    idf1 = 100.0 * (2.0 * float(st["idtp"])) / max(1.0, float(2 * tp + fp + fn))
    return {
        "GT": int(st["gt_total"]),
        "TP": tp,
        "FP": fp,
        "FN": fn,
        "ID_Sw": idsw,
        "MOTA_pct": round(mota, 2),
        "MOTP_IoU_pct": round(motp, 2),
        "IDF1_pct": round(idf1, 2),
        "HOTA_pct": round(hota, 2),
        "DetA_pct": round(100.0 * deta, 2),
        "AssA_pct": round(100.0 * assa, 2),
        "Precision_pct": round(prec, 2),
        "Recall_pct": round(rec, 2),
    }


def fmt_fcw_metrics(st: Dict[str, int], total_frames: int) -> Dict[str, Any]:
    tp, fp, fn = int(st["tp"]), int(st["fp"]), int(st["fn"])
    tn = max(0, int(total_frames) - tp - fp - fn)
    pr = 100.0 * tp / max(1, tp + fp)
    rc = 100.0 * tp / max(1, tp + fn)
    f1 = (2.0 * pr * rc / (pr + rc)) if (pr + rc) > 0.0 else 0.0
    sp = 100.0 * tn / max(1, tn + fp)
    return {
        "TP": tp,
        "FP": fp,
        "FN": fn,
        "TN": tn,
        "Precision_pct": round(pr, 2),
        "Recall_pct": round(rc, 2),
        "F1_pct": round(f1, 2),
        "Specificity_pct": round(sp, 2),
    }


def evaluate_augmented_baseline(recs_by_seq: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
    """100% identical evaluation oracle to KLTN-ADAS v6.0 (`exp_2a` + `exp_2d`)."""
    buckets = ("Car", "Pedestrian", "Official_2Class_CarPed")
    mot_stats = {k: {"tp": 0, "fp": 0, "fn": 0, "id_sw": 0, "gt_total": 0, "idtp": 0, "iou_sum": 0.0} for k in buckets}

    fcw_live = {"caution": {"tp": 0, "fp": 0, "fn": 0}, "critical": {"tp": 0, "fp": 0, "fn": 0}}
    fcw_huber = {"caution": {"tp": 0, "fp": 0, "fn": 0}, "critical": {"tp": 0, "fp": 0, "fn": 0}}
    adj_lane = {
        "gt_total_adjacent_vehicles": 0,
        "matched_close_adjacent_targets": 0,
        "dist_only_false_alerts": 0,
        "drivable_2d_gated_false_alerts": 0,
    }
    n_eval_frames = 0

    for seq in ACTIVE_SEQS:
        gt_by_f, dc_by_f = GT_BY_SEQ[seq]
        prev_gt_to_pred: Dict[int, int] = {}
        cooccur: Dict[Tuple[str, int], Dict[int, int]] = defaultdict(lambda: defaultdict(int))
        prev_gt_z: Dict[int, float] = {}

        for rec in recs_by_seq[seq]:
            n_eval_frames += 1
            fidx = int(rec["frame_idx"])
            gts = gt_by_f.get(fidx, [])
            dcs = dc_by_f.get(fidx, [])

            for g_all in gts:
                if 1.40 <= abs(g_all["x_cam_m"]) <= 4.00 and 1.5 <= g_all["z_surface_m"] <= 25.0:
                    adj_lane["gt_total_adjacent_vehicles"] += 1

            preds = [
                {
                    "track_id": int(o["track_id"]),
                    "kitti_class": "Car",  # All 3 panoptic baselines output single-class Vehicle/Car
                    "bbox": [float(v) for v in o["bbox"]],
                    "raw_z_m": float(o["raw_z_m"]),
                    "distance_m": float(o["distance_m"]),
                    "relative_speed_mps": float(o["relative_speed_mps"]),
                    "in_ego_lane": bool(o["in_ego_lane"]),
                    "risk_level": str(o["risk_level"]).upper(),
                }
                for o in rec["objects_3d"]
            ]

            cand_pairs = []
            for gi, g in enumerate(gts):
                if g["kitti_class"] not in ("Car", "Pedestrian"):
                    continue
                for pi, p in enumerate(preds):
                    if g["kitti_class"] == p["kitti_class"]:
                        iv = bbox_iou_xyxy(g["bbox"], p["bbox"])
                        if iv >= 0.50:
                            cand_pairs.append((iv, gi, pi))
            cand_pairs.sort(reverse=True)
            used_g, used_p = set(), set()
            matched = []
            for iv, gi, pi in cand_pairs:
                if gi not in used_g and pi not in used_p:
                    used_g.add(gi)
                    used_p.add(pi)
                    matched.append((iv, gts[gi], preds[pi]))

            for iv, g, p in matched:
                kc = g["kitti_class"]
                gid, pid = g["track_id"], p["track_id"]
                is_sw = gid in prev_gt_to_pred and prev_gt_to_pred[gid] != pid
                prev_gt_to_pred[gid] = pid
                cooccur[(kc, gid)][pid] += 1
                for bk in (kc, "Official_2Class_CarPed"):
                    mot_stats[bk]["tp"] += 1
                    mot_stats[bk]["gt_total"] += 1
                    mot_stats[bk]["iou_sum"] += iv
                    if is_sw:
                        mot_stats[bk]["id_sw"] += 1

                # Adjacent-lane false alarm test (1.40m <= |X_cam| <= 4.00m, 1.5m <= Z_surf <= 25.0m)
                if 1.40 <= abs(g["x_cam_m"]) <= 4.00 and 1.5 <= g["z_surface_m"] <= 25.0:
                    adj_lane["matched_close_adjacent_targets"] += 1
                    if p["risk_level"] in ("CAUTION", "CRITICAL_BRAKE"):
                        adj_lane["dist_only_false_alerts"] += 1
                        if p["in_ego_lane"]:
                            adj_lane["drivable_2d_gated_false_alerts"] += 1

            for gi, g in enumerate(gts):
                if g["kitti_class"] in ("Car", "Pedestrian") and gi not in used_g:
                    kc = g["kitti_class"]
                    for bk in (kc, "Official_2Class_CarPed"):
                        mot_stats[bk]["fn"] += 1
                        mot_stats[bk]["gt_total"] += 1

            for pi, p in enumerate(preds):
                if pi not in used_p:
                    if not any(bbox_iou_xyxy(p["bbox"], db) >= 0.50 for db in dcs):
                        for bk in ("Car", "Official_2Class_CarPed"):
                            mot_stats[bk]["fp"] += 1

            # 3D Ground-Truth FCW Oracle (|X_cam| <= 1.25m, 1.0 <= Z_surf <= 35.0m, occ <= 1)
            gt_caut, gt_crit = False, False
            cur_gt_z: Dict[int, float] = {}
            for g in gts:
                gid, z_s, x_g = g["track_id"], g["z_surface_m"], g["x_cam_m"]
                cur_gt_z[gid] = z_s
                if g["occluded"] <= 1 and abs(x_g) <= 1.25 and 1.0 <= z_s <= 35.0:
                    ttc_g = None
                    if gid in prev_gt_z:
                        v_cl = (prev_gt_z[gid] - z_s) / 0.10
                        if v_cl > 0.30:
                            ttc_g = z_s / v_cl
                    if (ttc_g is not None and ttc_g <= 1.60) or z_s <= 3.5:
                        gt_crit = True
                        gt_caut = True
                    elif (ttc_g is not None and ttc_g <= 2.70) or z_s <= 10.0:
                        gt_caut = True
            prev_gt_z = cur_gt_z

            # (1) Live High-Precision Operating Point
            p_risk_live = str(rec["fcw_risk_level"]).upper()
            pr_crit_live = (p_risk_live == "CRITICAL_BRAKE")
            pr_caut_live = p_risk_live in ("CAUTION", "CRITICAL_BRAKE")
            for mk, gf, pf in (("caution", gt_caut, pr_caut_live), ("critical", gt_crit, pr_crit_live)):
                if gf and pf:
                    fcw_live[mk]["tp"] += 1
                elif (not gf) and pf:
                    fcw_live[mk]["fp"] += 1
                elif gf and (not pf):
                    fcw_live[mk]["fn"] += 1

            # (2) Zero-Leakage VKITTI-Calibrated Balanced Operating Point (exact v6.0 formula)
            pr_caut_bal, pr_crit_bal = False, False
            for p in preds:
                if not p["in_ego_lane"]:
                    continue
                z_raw_o = max(0.5, (p["distance_m"] - LIVE_LIDAR_BETA) / max(1e-6, LIVE_LIDAR_ALPHA))
                z_cal_o = max(0.5, VKITTI_HUBER_ALPHA * z_raw_o + VKITTI_HUBER_BETA)
                v_cl_o = -p["relative_speed_mps"] * VKITTI_HUBER_ALPHA
                ttc_o = (z_cal_o / v_cl_o) if v_cl_o > 0.40 else None
                if (ttc_o is not None and ttc_o <= 1.60 and z_cal_o <= 35.0) or z_cal_o <= 3.5:
                    pr_crit_bal = True
                    pr_caut_bal = True
                elif (ttc_o is not None and ttc_o <= 2.70 and z_cal_o <= 40.0) or z_cal_o <= 10.0:
                    pr_caut_bal = True
            for mk, gf, pf in (("caution", gt_caut, pr_caut_bal), ("critical", gt_crit, pr_crit_bal)):
                if gf and pf:
                    fcw_huber[mk]["tp"] += 1
                elif (not gf) and pf:
                    fcw_huber[mk]["fp"] += 1
                elif gf and (not pf):
                    fcw_huber[mk]["fn"] += 1

        for (kc, _), p_counts in cooccur.items():
            best_hit = max(p_counts.values())
            for bk in (kc, "Official_2Class_CarPed"):
                mot_stats[bk]["idtp"] += best_hit

    mot_out = {bk: finalize_mot_bucket(st) for bk, st in mot_stats.items()}
    sup_pct = 100.0 * (
        1.0 - adj_lane["drivable_2d_gated_false_alerts"] / max(1, adj_lane["dist_only_false_alerts"])
    )
    adj_lane["suppression_rate_pct"] = round(sup_pct, 2)

    return {
        "car_only_mot": mot_out["Car"],
        "pedestrian_mot": mot_out["Pedestrian"],
        "official_2class_mot": mot_out["Official_2Class_CarPed"],
        "pedestrian_recall_pct": mot_out["Pedestrian"]["Recall_pct"],
        "fcw_3d_gt": {
            "live_high_precision": {mk: fmt_fcw_metrics(st, n_eval_frames) for mk, st in fcw_live.items()},
            "vkitti_calibrated_balanced": {mk: fmt_fcw_metrics(st, n_eval_frames) for mk, st in fcw_huber.items()},
        },
        "adj_lane_suppression": adj_lane,
    }


SCENARIO_B_SUMMARY: Dict[str, Dict[str, Any]] = {}
print("=" * 88)
print("[CELL 8] QUANTITATIVE EVALUATION RESULTS ON KITTI TRACKING")
print("=" * 88)

for m_key, m_label, _ in BASELINE_FACTORY:
    ev = evaluate_augmented_baseline(SCENARIO_B_RECORDS[m_key])
    tm = SCENARIO_B_TIMING[m_key]
    SCENARIO_B_SUMMARY[f"{m_key}_plus_dav2"] = {**tm, **ev}

    cm = ev["car_only_mot"]
    fb = ev["fcw_3d_gt"]["vkitti_calibrated_balanced"]["caution"]
    aj = ev["adj_lane_suppression"]
    print(
        f"  ★ {m_key + ' + DA-V2':<18} | Car MOTA={cm['MOTA_pct']:5.2f}% IDF1={cm['IDF1_pct']:5.2f}% HOTA={cm['HOTA_pct']:5.2f}% "
        f"| PedRec={ev['pedestrian_recall_pct']:4.2f}% | FCW-Bal F1={fb['F1_pct']:5.2f}% (P={fb['Precision_pct']:5.1f}%/R={fb['Recall_pct']:5.1f}%) "
        f"| Adj-Lane False FCW: {aj['dist_only_false_alerts']} -> {aj['drivable_2d_gated_false_alerts']} (Sup={aj['suppression_rate_pct']:5.2f}%)"
    )
```

### 7.11. Cell 9 — Unified 7-Row Comparison Table vs. Sealed `v6.0` & Artifact Sealing

```python
# ==============================================================================
# CELL 9 — 7-ROW COMPARISON VS. SEALED `v6.0` & ARTIFACT SEALING (`SHA256SUMS`)
# ==============================================================================
# Dynamically extract sealed KLTN-ADAS v6.0 metrics from `q2_scientific_benchmark_report.json`
# (and optional `summary_metrics_case_4.json` if mounted) — 100% Zero Hardcoding
v6_seq_rows = V6_REF_REPORT["exp_2f_per_sequence_breakdown"]
v6_total_f = sum(int(r["frames"]) for r in v6_seq_rows)
if V6_SUMMARY_CASE4 is not None:
    v6_mean_ai_ms = round(float(V6_SUMMARY_CASE4["mean_ai_latency_ms"]), 2)
    v6_p95_ai_ms: Optional[float] = round(float(V6_SUMMARY_CASE4["p95_ai_latency_ms"]), 2)
    v6_fps = round(float(V6_SUMMARY_CASE4["mean_ai_fps"]), 2)
    v6_vram_mb: Optional[float] = round(float(V6_SUMMARY_CASE4["peak_vram_mb"]), 2)
else:
    v6_mean_ai_ms = round(sum(float(r["mean_ai_ms"]) * int(r["frames"]) for r in v6_seq_rows) / max(1, v6_total_f), 2)
    v6_p95_ai_ms = round(sum(float(r["p95_ai_ms"]) * int(r["frames"]) for r in v6_seq_rows) / max(1, v6_total_f), 2)
    v6_fps = round(1000.0 / max(1e-6, v6_mean_ai_ms), 2)
    v6_vram_mb = None

v6_car = V6_REF_REPORT["exp_2a_class_filtered_mot"]["Car"]
v6_ped = V6_REF_REPORT["exp_2a_class_filtered_mot"]["Pedestrian"]
v6_2c = V6_REF_REPORT["exp_2a_class_filtered_mot"]["Official_2Class_CarPed"]
v6_fcw_bal = V6_REF_REPORT["exp_2d_fcw_3d_gt"]["vkitti_calibrated_balanced_operating_point"]["caution"]
v6_fcw_hp = V6_REF_REPORT["exp_2d_fcw_3d_gt"]["live_high_precision_operating_point"]["caution"]
v6_adj = V6_REF_REPORT["exp_2d_fcw_3d_gt"]["adjacent_lane_false_alarm_suppression"]

PROPOSED_V6_REFERENCE = {
    "system": "Proposed KLTN-ADAS v6.0 (Clothoid 3D)",
    "hardware_device": V6_REF_REPORT["hardware_device"],
    "total_frames": int(V6_REF_REPORT["total_frames"]),
    "mean_ai_ms": v6_mean_ai_ms,
    "p95_ai_ms": v6_p95_ai_ms,
    "fps": v6_fps,
    "peak_vram_mb": v6_vram_mb,
    "car_only_mot": v6_car,
    "pedestrian_recall_pct": v6_ped["Recall_pct"],
    "official_2class_mota_pct": v6_2c["MOTA_pct"],
    "fcw_balanced": v6_fcw_bal,
    "fcw_high_precision": v6_fcw_hp,
    "adj_lane_suppression": v6_adj,
}

print("=" * 124)
print("★ SAME-GPU TESLA T4 SYSTEM-LEVEL COMPARISON TABLE (7 ROWS: SCENARIO A + SCENARIO B + PROPOSED v6.0)")
print("=" * 124)
header = (
    f"{'System Configuration':<38} | {'Mean ms':>7} | {'P95 ms':>6} | {'FPS':>6} | {'VRAM MB':>8} | "
    f"{'Car MOTA':>8} | {'Car HOTA':>8} | {'Ped Rec':>7} | {'FCW F1':>6} | {'Adj-FCW (Sup%)':>18}"
)
print(header)
print("-" * 124)

for m_key in ("yolopv2", "hybridnets", "yolopx"):
    sa = SCENARIO_A_SUMMARY[f"{m_key}_fp16"]
    print(
        f"{sa['label'] + ' [2D Only]':<38} | {sa['mean_ms']:7.2f} | {sa['p95_ms']:6.2f} | {sa['fps']:6.2f} | "
        f"{sa['process_peak_vram_mb']:8.1f} | {'N/A':>8} | {'N/A':>8} | {'0.00%':>7} | {'N/A':>6} | {'N/A (No 3D/TTC)':>18}"
    )

print("-" * 124)
for m_key, disp in (("yolopv2", "YOLOPv2 + ByteTrack + DA-V2"), ("hybridnets", "HybridNets + ByteTrack + DA-V2"), ("yolopx", "YOLOPX + ByteTrack + DA-V2")):
    sb = SCENARIO_B_SUMMARY[f"{m_key}_plus_dav2"]
    cm = sb["car_only_mot"]
    fb = sb["fcw_3d_gt"]["vkitti_calibrated_balanced"]["caution"]
    aj = sb["adj_lane_suppression"]
    adj_str = f"{aj['drivable_2d_gated_false_alerts']:4d} ({aj['suppression_rate_pct']:5.2f}%)"
    print(
        f"{disp:<38} | {sb['mean_ai_ms']:7.2f} | {sb['p95_ai_ms']:6.2f} | {sb['fps']:6.2f} | "
        f"{sb['peak_vram_mb']:8.1f} | {cm['MOTA_pct']:7.2f}% | {cm['HOTA_pct']:7.2f}% | "
        f"{sb['pedestrian_recall_pct']:6.2f}% | {fb['F1_pct']:5.2f}% | {adj_str:>18}"
    )

print("-" * 124)
v6_adj_str = f"{v6_adj['clothoid_gated_false_alerts']:4d} ({v6_adj['suppression_rate_pct']:5.2f}%)"
v6_p95_str = f"{v6_p95_ai_ms:6.2f}" if v6_p95_ai_ms is not None else "   N/A"
v6_vram_str = f"{v6_vram_mb:8.1f}" if v6_vram_mb is not None else "see v6.0"
print(
    f"{'Proposed KLTN-ADAS v6.0 [Clothoid 3D]':<38} | {v6_mean_ai_ms:7.2f} | {v6_p95_str:>6} | {v6_fps:6.2f} | "
    f"{v6_vram_str:>8} | {v6_car['MOTA_pct']:7.2f}% | {v6_car['HOTA_pct']:7.2f}% | "
    f"{v6_ped['Recall_pct']:6.2f}% | {v6_fcw_bal['F1_pct']:5.2f}% | {v6_adj_str:>18}"
)
print("=" * 124)

# 1. Write `baseline_comparison_t4_report.json`
report_payload = {
    "schema_version": "1.0.0",
    "generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "hardware": {
        "gpu_name": GPU_NAME,
        "gpu_total_vram_mb": GPU_TOTAL_VRAM_MB,
        "pytorch": torch.__version__,
        "cuda": torch.version.cuda,
        "onnxruntime": ort.__version__,
    },
    "dataset_scope": {
        "eval_scope": EVAL_SCOPE,
        "sequences": len(ACTIVE_SEQS),
        "sequence_ids": ACTIVE_SEQS,
        "total_frames": total_discovered_frames,
        "dry_run": DRY_RUN,
        "seed": GLOBAL_SEED,
        "warmup_frames": WARMUP_FRAMES,
        "input_hw": list(INPUT_HW),
    },
    "weights_sha256": WEIGHTS_SHA256,
    "scenario_a_native_2d": SCENARIO_A_SUMMARY,
    "scenario_b_augmented_adas": SCENARIO_B_SUMMARY,
    "proposed_v6_reference": PROPOSED_V6_REFERENCE,
}
report_json_path = OUT_DIR / "baseline_comparison_t4_report.json"
report_json_path.write_text(json.dumps(report_payload, indent=2, ensure_ascii=False), encoding="utf-8")

# 2. Write `baseline_comparison_per_frame.csv`
csv_path = OUT_DIR / "baseline_comparison_per_frame.csv"
csv_cols = [
    "scenario", "model", "sequence", "frame_idx",
    "preprocess_ms", "forward_ms", "postprocess_ms", "depth_ms", "track_ttc_ms", "total_ms", "num_dets",
]
with open(csv_path, "w", newline="", encoding="utf-8") as cf:
    writer = csv.DictWriter(cf, fieldnames=csv_cols)
    writer.writeheader()
    writer.writerows(PER_FRAME_ROWS)

# 3. Write `run_manifest_baselines_t4.json`
manifest_out = {
    "schema_version": "1.0.0",
    "benchmark_id": "kltn_adas_same_gpu_baselines_t4",
    "generated_at_utc": report_payload["generated_at_utc"],
    "dry_run": DRY_RUN,
    "hardware": report_payload["hardware"],
    "dataset_scope": report_payload["dataset_scope"],
    "input_weights_sha256": WEIGHTS_SHA256,
}
manifest_path = OUT_DIR / "run_manifest_baselines_t4.json"
manifest_path.write_text(json.dumps(manifest_out, indent=2, ensure_ascii=False), encoding="utf-8")

# 4. Seal `SHA256SUMS.txt` over all output files
artifact_files = [report_json_path, csv_path, manifest_path]
sha_out_lines = [f"{compute_sha256(p)}  {p.name}" for p in artifact_files]
sha_out_path = OUT_DIR / "SHA256SUMS.txt"
sha_out_path.write_text("\n".join(sha_out_lines) + "\n", encoding="utf-8")
artifact_files.append(sha_out_path)

# 5. Bundle `baseline_t4_artifacts.zip` in `/kaggle/working/` for 1-click download
zip_root = Path("/kaggle/working") if Path("/kaggle/working").is_dir() else OUT_DIR.parent
zip_path = zip_root / "baseline_t4_artifacts.zip"
with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for af in artifact_files:
        zf.write(af, arcname=af.name)

print("\n" + "=" * 88)
print(f"🎉 [CELL 9 PASS] ALL ARTIFACTS SEALED -> {zip_path.resolve()} ({zip_path.stat().st_size / 1024:.1f} KB)")
print("=" * 88)
for ln in sha_out_lines:
    print(f"  • {ln}")
```

