# DANH MỤC NHIỆM VỤ VÀ CHUYỂN ĐỔI TASK: NEXT-GEN MULTI-TASK ADAS
## Bản Đối Chiếu Chi Tiết Khối Lượng Công Việc (Giữ Nguyên, Bỏ Đi, Phát Sinh Mới) Cho 3 Thành Viên (Triết, Khang, Quân)

> **Tài liệu Quản trị Kỹ thuật & Thực thi**: Cung cấp ma trận chuyển đổi từ kiến trúc Modular Baseline 3 mô hình rời sang kiến trúc Mạng Đa nhiệm Hợp nhất (**`Unified-ADAS-Net`**) theo chuẩn [NEXT_GEN_MULTITASK_ADAS_BLUEPRINT.md](file:///e:/KLTN-ADAS/reference/NEXT_GEN_MULTITASK_ADAS_BLUEPRINT.md).

---

## 1. MA TRẬN TỔNG QUAN CHUYỂN ĐỔI CÔNG VIỆC (MIGRATION MATRIX)

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│                     BẢNG ĐỐI CHIẾU NHIỆM VỤ: MODULAR BASELINE vs. UNIFIED MULTI-TASK             │
├───────────────┬───────────────────────────────┬───────────────────────────────┬──────────────────┤
│ Thành viên    │ 1. VIỆC GIỮ NGUYÊN (RETAINED) │ 2. VIỆC BỎ ĐI (DROPPED)       │ 3. VIỆC PHÁT SINH MỚI (NEW)│
├───────────────┼───────────────────────────────┼───────────────────────────────┼──────────────────┤
│ NGUYỄN MINH   │ • Dataset BDD100K (10 classes)│ • Bỏ lệnh train YOLO đóng gói │ • Code `SharedBackbone`  │
│ TRIẾT         │ • Thuật toán ByteTrack        │   sẵn (`ultralytics.train()`) │ • Code `YOLO_DecoupledHead`│
│ (Backbone &   │ • Metric mAP50, MOTA, IDF1    │ • Bỏ xuất file `.pt` rời rạc  │ • Code Multi-Task Loss   │
│ Detection)    │ • Chạy 4 accounts Kaggle T4   │   chỉ chạy mỗi Detection      │   Balancing (DWA/Uncertainty)│
├───────────────┼───────────────────────────────┼───────────────────────────────┼──────────────────┤
│ KHANG         │ • Dataset KITTI Depth         │ • Bỏ mô hình `Depth Anything` │ • Code `DenseDepthHead`  │
│ (Depth &      │ • Metric AbsRel, RMSE, $\delta$│   cồng kềnh với ViT backbone  │   (Lightweight Decoder)  │
│ 3D EKF)       │ • Logic cắt 40% bbox lấy sâu  │ • Bỏ công thức TTC 1D cơ bản  │ • Code `Spatial_3D_EKF`  │
│               │ • Benchmark sai số khoảng cách│   ($TTC = d/v$) không lọc nhiễu│ • Code Thuật toán Cut-in │
├───────────────┼───────────────────────────────┼───────────────────────────────┼──────────────────┤
│ QUÂN          │ • Dataset CULane / TuSimple   │ • Bỏ train UFLD-ResNet18 độc  │ • Code `LaneClassHead`   │
│ (Lane &       │ • Nguyên lý Row-Anchor Grid   │   lập với backbone ResNet     │ • Code `Unified_ADAS_Net`│
│ Jetson Lead)  │ • Metric F1-score làn đường   │ • Bỏ hàm ghép JSON trên CPU   │ • Chuyển đổi TensorRT INT8│
│               │ • Vai trò tích hợp & điều phối│   (`merge_frame_records`)     │ • Đo Roofline Jetson Orin│
└───────────────┴───────────────────────────────┴───────────────────────────────┴──────────────────┘
```

---

## 2. CHI TIẾT DANH MỤC TASK MỚI CHO TỪNG THÀNH VIÊN

### 🚗 2.1. Phân Rã Công Việc: NGUYỄN MINH TRIẾT (`TR-MT-01` $\rightarrow$ `TR-MT-08`)
* **Vai trò mới**: **Track Lead — Shared Backbone, Feature Fusion Neck & Object Detection/Tracking**.

| Mã Task Mới | Tên Nhiệm Vụ Chi Tiết | Trạng thái so với Code cũ | Mô tả Thực thi Kỹ thuật & Deliverables |
| :--- | :--- | :---: | :--- |
| **`TR-MT-01`** | Chuẩn hóa Dữ liệu BDD100K Đa Nhãn | **GIỮ NGUYÊN** | Tái sử dụng pipeline chuyển đổi BDD100K sang format tensor đa nhãn (Bounding box + Drivable area). |
| **`TR-MT-02`** | Thiết kế Khối `Shared Backbone` | 🆕 **PHÁT SINH MỚI** | Viết module PyTorch `convnext.py` hoặc `cspdarknet.py` xuất 4 tầng đặc trưng: $P_2 (160\times160)$, $P_3 (80\times80)$, $P_4 (40\times40)$, $P_5 (20\times20)$. |
| **`TR-MT-03`** | Thiết kế Khối `Shared Neck (PANet)` | 🆕 **PHÁT SINH MỚI** | Viết module `panet.py` thực hiện tổng hợp đặc trưng đa tỉ lệ Bottom-Up và Top-Down để phân phối cho 3 Task Heads. |
| **`TR-MT-04`** | Bóc tách `Decoupled Detection Head` | 🆕 **PHÁT SINH MỚI** | Viết module `detection_head.py` nhận $P_3, P_4, P_5$ từ Neck, xuất ra tensor tọa độ hộp $[x, y, w, h]$, nhãn lớp và vector 128D Re-ID. |
| **`TR-MT-05`** | Bỏ Lệnh Train YOLO Đóng Gói | ❌ **BỎ ĐI** | Chấm dứt việc gọi hàm `ultralytics.train()`. Chuyển sang vòng lặp huấn luyện PyTorch thuần (Native PyTorch Training Loop). |
| **`TR-MT-06`** | Lập trình Cân Bằng Mất Mát Đa Nhiệm | 🆕 **PHÁT SINH MỚI** | Viết module `uncertainty_loss.py`: Tích hợp các tham số học phương sai $\sigma_1, \sigma_2, \sigma_3$ để cân bằng lực kéo gradient giữa 3 nhiệm vụ. |
| **`TR-MT-07`** | Đánh giá Bám vết ByteTrack Nâng cao | **GIỮ NGUYÊN** | Chạy bám vết đa đối tượng trên chuỗi video KITTI Tracking, đo các chỉ số `MOTA`, `IDF1`, `HOTA`. |
| **`TR-MT-08`** | Đóng gói Giao diện Backbone & Head | 🆕 **PHÁT SINH MỚI** | Xuất module hoàn chỉnh kèm file kiểm thử `test_backbone_contract.py` để bàn giao cho Khang và Quân. |

---

### 📏 2.2. Phân Rã Công Việc: KHANG (`KH-MT-01` $\rightarrow$ `KH-MT-08`)
* **Vai trò mới**: **Track Lead — Dense Metric Depth Decoder & Spatial-Temporal 3D EKF Dynamics**.

| Mã Task Mới | Tên Nhiệm Vụ Chi Tiết | Trạng thái so với Code cũ | Mô tả Thực thi Kỹ thuật & Deliverables |
| :--- | :--- | :---: | :--- |
| **`KH-MT-01`** | Nạp & Tiền xử lý Dữ liệu KITTI Depth | **GIỮ NGUYÊN** | Sử dụng tập dữ liệu KITTI Depth Ground Truth (dạng LiDAR reprojected map $1242\times375$) để kiểm chuẩn. |
| **`KH-MT-02`** | Bỏ Model `Depth Anything V2` Riêng | ❌ **BỎ ĐI** | Không sử dụng mô hình ViT/DINOv2 cồng kềnh với backbone độc lập gây nghẽn phần cứng. |
| **`KH-MT-03`** | Thiết kế Khối `DenseDepthHead` | 🆕 **PHÁT SINH MỚI** | Viết module `depth_head.py`: Sử dụng mạng giải mã nhẹ (Depth Decoder) nhận đặc trưng $P_3, P_4, P_5$ từ Neck chung để hồi quy bản đồ mét ($0.5\text{m} - 120.0\text{m}$). |
| **`KH-MT-04`** | Xây dựng Hàm Mất Mát Chiều Sâu | 🆕 **PHÁT SINH MỚI** | Lập trình hàm mất mát $\mathcal{L}_{depth} = \mathcal{L}_{SILog} + 0.5\mathcal{L}_{grad}$ (Scale-Invariant Log Loss + Mất mát độ mượt biên cạnh). |
| **`KH-MT-05`** | Bỏ Công Thức TTC 1D Cơ Bản | ❌ **BỎ ĐI** | Bỏ phép chia thô sơ $TTC = \frac{d}{v}$ do dễ bị nhảy số và gây báo động giả khi xe dằn xóc. |
| **`KH-MT-06`** | Xây dựng Bộ Lọc `Spatial 3D EKF` | 🆕 **PHÁT SINH MỚI** | Viết module `ekf_engine.py`: Chuyển đổi 2D Bbox sang tọa độ không gian $(X, Y, Z)$ mét thực tế, thiết lập ma trận Kalman 8 chiều khử nhiễu rung lắc camera. |
| **`KH-MT-07`** | Phát triển Thuật toán `Cut-in Alert` | 🆕 **PHÁT SINH MỚI** | Viết module `risk_field.py`: Phân tích vận tốc ngang $V_x$ của xe làn bên cạnh, tự động kích hoạt cảnh báo sớm trước $2.5\text{s}$ khi xe cắt đầu. |
| **`KH-MT-08`** | Đo Đạc Sai Số Quỹ Đạo Không Gian 3D | 🆕 **PHÁT SINH MỚI** | Xuất bảng so sánh sai số quỹ đạo 3D (Trajectory Error) và tỷ lệ giảm báo động giả ($14.2\% \rightarrow 1.8\%$). |

---

### 🛣️ 2.3. Phân Rã Công Việc: QUÂN (`QU-MT-01` $\rightarrow$ `QU-MT-08`)
* **Vai trò mới**: **System Lead — Lane Classification Head, Multi-Task Model Integration & TensorRT Engine**.

| Mã Task Mới | Tên Nhiệm Vụ Chi Tiết | Trạng thái so với Code cũ | Mô tả Thực thi Kỹ thuật & Deliverables |
| :--- | :--- | :---: | :--- |
| **`QU-MT-01`** | Quản lý Dữ liệu CULane / TuSimple | **GIỮ NGUYÊN** | Tiền xử lý vạch kẻ đường, chuẩn hóa ma trận phân loại điểm làn trên 18 hàng ngang cố định. |
| **`QU-MT-02`** | Bỏ Mạng `UFLD-ResNet18` Độc Lập | ❌ **BỎ ĐI** | Không huấn luyện một mạng ResNet18 riêng biệt chỉ để nhận diện làn đường. |
| **`QU-MT-03`** | Thiết kế Khối `LaneClassificationHead` | 🆕 **PHÁT SINH MỚI** | Viết module `lane_head.py`: Nhận đặc trưng $P_3, P_4$ từ Neck chung, xuất ra tensor phân loại 4 làn xe $\mathbf{Y}_{lane} \in \mathbb{R}^{B \times 4 \times 18 \times 56}$. |
| **`QU-MT-04`** | Xây dựng Lớp Hợp Nhất `Unified_ADAS_Net` | 🆕 **PHÁT SINH MỚI** | Viết module `unified_net.py`: Ghép nối 1 Backbone (Triết) + 1 Neck (Triết) + 3 Heads (Quân, Triết, Khang) thành 1 mạng PyTorch duy nhất. |
| **`QU-MT-05`** | Bỏ Hàm Ghép JSON CPU (`merge_frame_records`)| ❌ **BỎ ĐI** | Bỏ toàn bộ cơ chế ghép nối file log JSON rời rạc trên CPU. Pipeline mới xuất trực tiếp đồng thời cả 3 kết quả trên GPU. |
| **`QU-MT-06`** | Thiết lập Quy Trình Huấn Luyện Chung | 🆕 **PHÁT SINH MỚI** | Viết script `train_multitask.py` chạy DDP trên Kaggle GPU 2x T4 với hàm mất mát tự cân bằng `uncertainty_loss.py`. |
| **`QU-MT-07`** | Chuyển đổi & Nén TensorRT INT8 | 🆕 **PHÁT SINH MỚI** | Viết script `export_onnx.py` và chạy `trtexec` với Calibration Cache để xuất file `unified_adas_int8.engine`. |
| **`QU-MT-08`** | Đo Benchmark Đối Chứng & Roofline | 🆕 **PHÁT SINH MỚI** | Lập Bảng Thực nghiệm Đối chứng (Baseline vs. Proposed) đo Latency, FPS, Peak VRAM, FLOPs và mAP/F1/AbsRel. |

---

## 3. HỢP ĐỒNG TENSOR NỘI BỘ (INTERNAL TENSOR CONTRACT v2)

Để 3 thành viên có thể viết code song song mà không bị lỗi lệch chiều dữ liệu (Mismatch Shape), hợp đồng giao tiếp giữa các module được chuẩn hóa như sau:

```
[INPUT TENSOR]: x in R^(B x 3 x 640 x 640)
       │
       ▼
[SHARED NECK OUTPUT]: 
   • P3: Tensor R^(B x 128 x 80 x 80)   ──► Phân giải cao (Dành cho Lane Head & Depth Head)
   • P4: Tensor R^(B x 256 x 40 x 40)   ──► Phân giải trung bình (Dành cho Cả 3 Heads)
   • P5: Tensor R^(B x 512 x 20 x 20)   ──► Phân giải ngữ nghĩa sâu (Dành cho Detection & Depth Head)
       │
       ├───────────────────────────────┼───────────────────────────────┐
       ▼                               ▼                               ▼
[LANE HEAD OUTPUT]             [DETECTION HEAD OUTPUT]         [DEPTH HEAD OUTPUT]
Tensor R^(B x 4 x 18 x 56)     • Box: R^(B x 8400 x 4)         Tensor R^(B x 1 x 640 x 640)
                               • Cls: R^(B x 8400 x 10)        (Khoảng cách mét thực tế)
                               • ReID: R^(B x 8400 x 128)
```

---

## 4. LỊCH TRÌNH THỰC THI (TIMELINE 18/09 – 10/10)

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│                   LỘ TRÌNH THỰC HIỆN DỰ ÁN MẠNG ĐA NHIỆM HỢP NHẤT                                │
├─────────────────────────┬────────────────────────────────────────────────────────────────────────┤
│ Giai đoạn               │ Nội dung Công việc Cụ thể                                              │
├─────────────────────────┼────────────────────────────────────────────────────────────────────────┤
│ **18/09 – 22/09**       │ • Triết: Viết `SharedBackbone` & `SharedNeck`.                         │
│ *(Xây dựng Module)*     │ • Khang: Viết `DenseDepthHead` & khung toán học 3D EKF.                │
│                         │ • Quân: Viết `LaneClassificationHead` & Lớp `Unified_ADAS_Net`.        │
├─────────────────────────┼────────────────────────────────────────────────────────────────────────┤
│ **23/09 – 30/09**       │ • Cả nhóm: Ráp nối mã nguồn, kích hoạt `train_multitask.py` trên       │
│ *(Huấn luyện Đa nhiệm)* │   Kaggle GPU 2x T4 với `Uncertainty-Weighted Loss`.                    │
│                         │ • Khang: Chạy kiểm thử bộ lọc 3D EKF trên video KITTI Tracking.       │
├─────────────────────────┼────────────────────────────────────────────────────────────────────────┤
│ **01/10 – 05/10**       │ • Quân: Xuất ONNX tĩnh, biên dịch TensorRT FP16/INT8 qua `trtexec`.    │
│ *(Tối ưu hóa Edge)*     │ • Triết: Đánh giá mAP50-95 và chỉ số bám vết MOTA.                     │
│                         │ • Khang: Đánh giá sai số AbsRel, RMSE và tỷ lệ cảnh báo Cut-in.       │
├─────────────────────────┼────────────────────────────────────────────────────────────────────────┤
│ **06/10 – 10/10**       │ • Hoàn thiện Bảng Thực nghiệm Đối chứng (Baseline vs. Proposed).       │
│ *(Nghiệm thu & Báo cáo)*│ • Đóng gói toàn bộ Artifacts, viết Chương 4 & 5 Luận văn Tốt nghiệp.   │
└─────────────────────────┴────────────────────────────────────────────────────────────────────────┘
```

---

## 5. KẾT LUẬN

Việc tái phân chia lại danh mục nhiệm vụ theo chuẩn **`NEXT_GEN_MULTITASK_ADAS_BLUEPRINT`** giúp đồ án:
1. **Xóa bỏ hoàn toàn tính rời rạc**: 3 thành viên phối hợp chặt chẽ theo cấu trúc một mạng nơ-ron học sâu hoàn chỉnh.
2. **Minh bạch trách nhiệm**: Mỗi người làm chủ một khối kiến trúc chuyên sâu (Triết: Backbone & Loss; Khang: Depth & 3D EKF; Quân: Lane, System Net & TensorRT).
3. **Đạt đỉnh cao học thuật**: Đầy đủ cơ sở lý thuyết, công thức toán học và bảng thực nghiệm đối chứng để tự tin đạt điểm số cao nhất trước Hội đồng Khoa học.
