# Đánh giá Thực chứng & Tính Khả thi của Bản Thiết kế Mạng Đa nhiệm Hợp nhất (NEXT-GEN MULTITASK BLUEPRINT)

> **Phạm vi**: Đánh giá đối chứng chuyên sâu giữa **Kiến trúc Baseline Modular rời rạc (`Phân chia/`)** và **Kiến trúc Cải tiến Đa nhiệm Hợp nhất (`Unified-ADAS-Net` trong `NEXT_GEN_MULTITASK_ADAS_BLUEPRINT.md`)**.  
> **Cơ sở thực chứng**: Khảo cứu các công trình SOTA thế giới (YOLOP, YOLOPv2, HybridNets, QuadroNet, RepVF, ICRA 2024 Task-Adaptive Attention), phân tích đặc tính dữ liệu (BDD100K, CULane, KITTI) và ràng buộc hạ tầng tính toán thực tế (Kaggle T4/P100 & Laptop RTX 4060).

---

## 1. TỔNG QUAN VỀ BẢN THIẾT KẾ CẢI TIẾN (`NEXT_GEN_MULTITASK_ADAS_BLUEPRINT.md`)

Bản thiết kế đề xuất thay thế 3 Backbone độc lập (ResNet-18 cho UFLD, CSPDarknet cho YOLOv10s, DINOv2 cho Depth Anything V2) bằng một **Mạng Đa nhiệm Hợp nhất End-to-End (`Unified-ADAS-Net`)**:
- **Shared Backbone & Neck**: Dùng chung một trích xuất đặc trưng `ConvNeXt-Tiny` / `CSPDarknet-S` + `PANet`.
- **3 Task Heads**: Lane Classification Head (UFLD Grid), Decoupled Detection Head (YOLOv10), và Dense Metric Depth Head.
- **Cơ chế Cân bằng Loss**: `Uncertainty-Weighted Loss Balancing` ($\sigma_1, \sigma_2, \sigma_3$).
- **Hậu xử lý**: Bộ lọc `Spatial-Temporal 3D EKF` và biên dịch `TensorRT INT8/FP16`.

---

## 2. BỨC TRANH SOTA THẾ GIỚI & BA RÀO CẢN KỸ THUẬT CỐT LÕI (TECHNICAL BOTTLENECK)

Khi khảo cứu các mô hình mạng đa nhiệm (Multi-Task Learning - MTL) trong lĩnh vực xe tự hành hiện nay:
1. **Các mô hình SOTA thành công nhất (YOLOP, YOLOPv2, HybridNets)**:
   - Chỉ tích hợp 3 bài toán: **Traffic Object Detection + Drivable Area Segmentation + Lane Line Segmentation**.
   - **Lý do thành công**: Cả 3 nhiệm vụ này đều nằm chung trong **một tập dữ liệu duy nhất là BDD100K** (cùng chung ảnh, cùng chung nhãn annotation).
   - **Điểm khuyết mấu chốt**: **Tuyệt đối KHÔNG có nhánh Monocular Depth Estimation**.
2. **Các công trình hiếm hoi tích hợp cả Depth vào Multi-Task (QuadroNet, RepVF)**: Đều đòi hỏi các bộ dữ liệu chuyên dụng rất hẹp hoặc hệ thống phân bổ trọng số gradient cực kỳ phức tạp.

Nếu nhóm sinh viên quyết định tự thiết kế và huấn luyện một **Multi-Task Backbone duy nhất gánh cả 3 nhiệm vụ (Object + Lane + Depth)**, nhóm sẽ đối mặt với **3 rào cản kỹ thuật khổng lồ**:

### 2.1. Rào cản 1: Dữ liệu Bất đối xứng (Heterogeneous / Disjoint Datasets)
- **Thực tế dữ liệu lái xe**: Không có bất kỳ bộ dữ liệu nào trên thế giới cung cấp đồng thời nhãn chất lượng cao cho cả 3 bài toán của nhóm:
  - **BDD100K (100K ảnh)**: Có nhãn BBox và vạch làn, nhưng **hoàn toàn KHÔNG có nhãn Metric Depth thực tế** (không có cảm biến LiDAR đo khoảng cách mét).
  - **CULane (100K frames)**: Chỉ chuyên về vạch làn đường phức tạp, **không có nhãn BBox xe và không có Depth**.
  - **KITTI (7.4K ảnh)**: Có LiDAR Depth và BBox 3D, nhưng lại **quá nhỏ** và vạch kẻ làn rất nghèo nàn so với đường phố đô thị.
- **Hậu quả khi huấn luyện**: Cứ mỗi batch dữ liệu nạp vào, mạng sẽ bị **khuyết mất 1 đến 2 nhãn** (Missing Labels). Nhóm bắt buộc phải lập trình kỹ thuật *Gradient Masking* (chỉ tính loss cho nhánh có nhãn) hoặc phải dùng kỹ thuật **Pseudo-labeling** (dùng Depth Anything V2 sinh nhãn độ sâu giả cho 70,000 ảnh BDD100K). Đây là một khối lượng công việc tiền xử lý dữ liệu và lưu trữ khổng lồ, vượt xa khuôn khổ một đồ án tốt nghiệp.

### 2.2. Rào cản 2: Xung đột Gradient & Hiện tượng "Negative Transfer" (Triệt tiêu Độ chính xác)
- Trong học đa nhiệm, 3 bài toán đòi hỏi không gian đặc trưng biểu diễn trái ngược nhau:
  - **Detection**: Cần đặc trưng ngữ nghĩa mức cao (high-level semantic), bất biến với chi tiết texture nhỏ.
  - **Lane**: Cần đặc trưng hình học mảnh, liên tục ở mức điểm ảnh (thin boundary spatial lines).
  - **Depth**: Cần cấu trúc không gian dày đặc (dense pixel-level geometry) và tương quan mặt phẳng mặt đường (ground-plane context).
- **Hiện tượng giằng co (Gradient Conflict)**: Khi lan truyền ngược (Backward pass) qua 1 Backbone chung, các vector Gradient của 3 hàm Loss sẽ kéo về các hướng đối nghịch nhau.
- **Hậu quả**: Nếu không áp dụng các thuật toán cân bằng gradient tối tân như **PCGrad (Projected Conflicting Gradients)**, **CAGrad** hay **Uncertainty-Weighted Loss**:
  - Độ chính xác Detection ($mAP$) sẽ bị tụt khoảng **$3\text{ – }5\%$** so với YOLOv10 chuyên biệt.
  - Độ chính xác Lane ($F1$) sẽ bị tụt so với UFLDv2.
  - Sai số khoảng cách Depth ($AbsRel$) sẽ kém xa mô hình nền tảng Depth Anything V2 (vốn được train trên hàng triệu ảnh bằng DINOv2).

### 2.3. Rào cản 3: Giới hạn Hạ tầng GPU & Thời gian Huấn luyện (Compute Barrier)
- **Pretrained SOTA có sẵn**: Depth Anything V2 được các phòng lab lớn huấn luyện trên hàng triệu ảnh bằng cụm GPU doanh nghiệp H100/A100 với hàng nghìn giờ tính toán.
- **Năng lực phần cứng thực tế của nhóm**:
  - **Tài khoản Kaggle miễn phí**: Giới hạn **12 giờ/phiên**, quota **30 giờ/tuần**, GPU T4/P100 (16GB VRAM).
  - **Laptop cá nhân (Khang & Quân)**: RTX 4060 (8GB VRAM).
- **Thực tế quá tải**:
  - Quá trình Backward pass của một mạng Multi-Task tích tụ gradient của cả 3 heads cùng lúc sẽ lập tức gây lỗi **CUDA Out-of-Memory (OOM)** trên VRAM 8GB–16GB nếu không hạ batch size xuống mức cực nhỏ ($2\text{ – }4$). Batch size quá nhỏ lại làm sụp đổ lớp Batch Normalization, khiến mạng không thể hội tụ.
  - Để mạng hội tụ trên 100,000 ảnh cần ít nhất **80 – 120 giờ GPU liên tục**, nguy cơ bị văng phiên (Session Timeout) và mất checkpoint trên Kaggle là gần như chắc chắn xảy ra.

---

## 3. PHÂN TÍCH THỰC CHỨNG THEO TỪNG CỘT MỐC

### 3.1. Đánh giá Mốc Bảo vệ 10/10/2026 (Chỉ còn khoảng 3 tuần)
- **Rủi ro vỡ tiến độ**: Cực kỳ cao nếu chuyển sang Multi-Task.
- **Mã nguồn hiện tại**: Nhánh Baseline trong `Phân chia/` đã có sẵn **100% mã nguồn (72–76 tệp)**, bộ test tự động, các pretrained checkpoints SOTA chính thức (DAV2 Metric Small, YOLOv10s, CLRNet), và Shared Output Contract v1 (`FrameRecord`).
- **Kết luận mốc 10/10**: **Bắt buộc khóa cứng 100% phương án Modular Baseline**.

### 3.2. Đánh giá Đợt Mở rộng Dài hạn (Mốc Tháng 12/2026)
Trong các bản thảo trước đây, từng có nhận định rất lạc quan rằng: *"Chỉ cần có thêm 2.5 tháng là nhóm HOÀN TOÀN KHẢ THI KHỦNG để train xong Unified-ADAS-Net..."*.  
Tuy nhiên, khi đối chiếu với 3 rào cản kỹ thuật cốt lõi ở trên, nhóm cần có cái nhìn **tỉnh táo, thực tế và khoa học hơn**:
- Việc tự xây dựng từ đầu một mạng 3-task có cả Depth trên hạ tầng GPU hạn chế có **tỷ lệ thất bại $>80\%$**.
- Nhóm cần các kịch bản hành động khả thi và an toàn hơn thay vì chỉ đâm đầu vào một hướng đi rủi ro cao.

---

## 4. MA TRẬN ĐÁNH GIÁ 3 PHƯƠNG ÁN TRIỂN KHAI CHO GIAI ĐOẠN 2 (POST-10/10)

| Tiêu chí | Phương án A: Tự Train 3-Task từ đầu (`Unified-ADAS-Net`) | Phương án B: Dual-Core Hybrid (YOLOPv2 + Depth Anything V2) | Phương án C: Modular Baseline + TensorRT FP16 Engine |
| :--- | :---: | :---: | :---: |
| **Kiến trúc mô hình** | 1 Backbone chung cho Object + Lane + Depth | **2 Backbone**: 1 Backbone chung cho (Object + Lane) + 1 Backbone riêng cho Depth | **3 Backbone riêng biệt**: YOLOv10s + UFLDv2 + Depth Anything V2 |
| **Giải quyết bài toán Dữ liệu** | 🔴 Cực khó (BDD100K thiếu Depth, CULane thiếu BBox) | 🟢 **Dễ dàng** (Object + Lane train trên BDD100K; Depth dùng pretrained KITTI/NYUv2) | 🟢 **Không rủi ro** (Mỗi nhánh dùng tập dữ liệu chuẩn riêng) |
| **Rủi ro Negative Transfer** | 🔴 Rất cao (Gradient giằng co giữa 3 task) | 🟡 Thấp (YOLOPv2 đã tối ưu sẵn gradient giữa Det và Lane) | 🟢 **Hoàn toàn bằng 0** (3 mô hình độc lập) |
| **Yêu cầu GPU Huấn luyện** | 🔴 80–120h A100/V100 (Bất khả thi trên Kaggle/4060) | 🟢 Vừa phải (Có thể fine-tune YOLOPv2 trên Kaggle) | 🟢 **Rất thấp** (Đã có sẵn pretrained weights chính thức) |
| **Tốc độ suy luận (FPS)** | ~50–80 FPS (nếu train thành công) | **~40–60 FPS** (Đạt chuẩn Real-Time mượt mà) | **~30–45 FPS** (Đủ chuẩn Real-Time) |
| **Tính Khả thi Thực tế** | 🔴 **< 20% (Rất rủi ro vỡ đồ án)** | 🟢 **~85 – 90% (Khuyến nghị cao nhất cho R&D)** | 🟢 **100% (An toàn tuyệt đối)** |

---

## 5. KẾT LUẬN & ĐỀ XUẤT HƯỚNG ĐI CHIẾN LƯỢC TOÀN DIỆN

Để đảm bảo vừa an toàn tuyệt đối cho đồ án, vừa có giá trị đóng góp học thuật đột phá, nhóm áp dụng **Chiến lược 2 Giai đoạn (Two-Milestone Strategy)**:

```text
Giai đoạn 1: Mốc 10/10/2026 (Khóa Chặt Baseline Modular Rời rạc)
├── Hoàn thành 100% nhiệm vụ cá nhân theo Đề cương (Quân - Lane, Triết - Detect, Khang - Depth)
├── Sử dụng các pretrained weights SOTA chính thức (YOLOv10s, UFLDv2, DAv2 Metric)
├── Đồng bộ hóa qua bộ đệm FrameRecord contract v1.0 (Không bị race condition)
└── ĐẢM BẢO AN TOÀN TUYỆT ĐỐI 100% CHO ĐIỂM SỐ REVIEW 1 & REVIEW 2

Giai đoạn 2: Post-10/10 đến 15/12/2026 (Nâng cấp Hướng tiếp cận Khả thi)
├── Ưu tiên số 1: Tối ưu hóa TensorRT FP16 / INT8 cho 3 Baseline (Phương án C - An toàn 100%)
├── Hướng nghiên cứu mở rộng: Thử nghiệm mô hình Dual-Core Hybrid (Phương án B - YOLOPv2 + Depth)
│   ├── Kế thừa mạng YOLOPv2 giải quyết chung Det + Lane trên BDD100K
│   └── Tách luồng Depth riêng để tránh xung đột gradient và bảo toàn độ chính xác mét
└── Báo cáo kết quả so sánh đối chứng toàn diện trước Hội đồng Bảo vệ Luận văn Cuối kỳ!
```

---

## 6. CƠ SỞ KHOA HỌC ĐỂ NHÓM TRÌNH BÀY TRƯỚC HỘI ĐỒNG THẨM ĐỊNH

Khi Hội đồng chất vấn: *"Tại sao nhóm không dùng luôn một mạng Multi-Task End-to-End ngay từ đầu mà lại đi ghép 3 mô hình rời rạc?"*

> **Câu trả lời chuẩn mực của nhóm:**  
> *"Thưa Thầy/Cô, việc chuyển đổi sang Multi-Task Backbone là xu thế tối ưu phần cứng của xe tự hành. Tuy nhiên, dưới góc độ khoa học dữ liệu và kỹ thuật AI, bài toán của nhóm có một điểm đặc thù lớn: **Không tồn tại bộ dữ liệu lái xe nào có đồng thời nhãn chất lượng cao cho cả 3 bài toán (BDD100K thiếu Metric Depth, CULane thiếu BBox, KITTI thiếu Lane)**.  
> Việc ép 3 bài toán vào 1 Backbone khi dữ liệu khuyết sẽ dẫn đến hiện tượng **Negative Transfer và xung đột Gradient (Gradient Conflict)** làm suy giảm độ chính xác của từng phân hệ so với các mô hình chuyên biệt SOTA.  
> Do đó, chiến lược tối ưu và có trách nhiệm nhất của nhóm là:
> 1. **Giai đoạn Review 1 & 2**: Khóa cứng kiến trúc **Modular Baseline** với hợp đồng dữ liệu chuẩn `FrameRecord v1.0` để tối ưu hóa độ chính xác độc lập của từng phân hệ (tận dụng trọn vẹn sức mạnh của YOLOv10s, UFLDv2 và Depth Anything V2).
> 2. **Giai đoạn Mở rộng (Review 3)**: Nhóm sẽ tiến hành thử nghiệm phương án **Dual-Core Hybrid** (kết hợp Detection và Lane qua backbone chung dạng YOLOPv2, kết hợp Depth qua luồng TensorRT độc lập) nhằm giảm tải tài nguyên mà vẫn bảo toàn độ chính xác cảnh báo an toàn."*
