# Walkthrough: Hoàn tất Rà soát & Phân tích Chi tiết Cấu trúc Mã nguồn `Phân chia/Triết/src`

## 1. Tóm tắt Nội dung Rà soát
Đã rà soát chi tiết toàn bộ cây thư mục mã nguồn tại [Phân chia/Triết/src/adas_baselines/](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines):

1. **Kiến trúc Hợp đồng Chuẩn hóa (`contracts.py`)**:
   - Sử dụng các lớp dữ liệu bất biến `@dataclass(frozen=True, slots=True)` để chuẩn hóa kiểu dữ liệu đầu ra giữa 3 phân hệ (Lane, Detection, Depth/TTC).
   - Triệt tiêu hoàn toàn rủi ro sai lệch định dạng khi tích hợp.
2. **Cơ chế Vòng đời Module (`adapters.py` & `pipeline.py`)**:
   - Quản lý trạng thái nạp/giải phóng bộ nhớ GPU an toàn (`load`, `predict`, `close`).
   - Tự động đo đạc độ trễ phân rã (Preprocess, Inference, Postprocess) và tính toán thông lượng FPS tổng hợp.
3. **Phân hệ Detection & Tracking của Triết (`detection/`)**:
   - Khóa các tham số thực nghiệm công bằng (`config.py`).
   - Xử lý dữ liệu BDD100K 10 classes chuẩn xác, loại trừ rò rỉ tập train/val (`bdd100k.py`).
   - Bọc thư viện `ultralytics` và tích hợp `ByteTrack` chuyển đổi thành các hợp đồng dữ liệu chuẩn (`external.py`).
4. **Hệ thống Đo lường & Xuất Artifacts (`metrics.py`, `artifacts.py`, `manifests.py`)**:
   - Đo đạc chỉ số thời gian thực $\text{p95 Latency}$, Peak VRAM.
   - Xuất dữ liệu nghiệm thu JSONL, CSV và JSON đồng bộ.

## 2. Kết quả Rà soát
Toàn bộ mã nguồn được thiết kế theo chuẩn module hóa chuyên nghiệp (Clean Architecture / Contract-driven Development), đảm bảo tính tái lập và vận hành ổn định trên mọi môi trường (Kaggle Cloud & Local RTX 4060).
