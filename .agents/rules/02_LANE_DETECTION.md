# RULE 02: LANE DETECTION & LANE DEPARTURE WARNING (LDW)

> **Phân hệ**: Phân hệ 2 — Phát hiện Vạch kẻ Làn đường & Cảnh báo Chệch làn Thời gian thực.  
> **Kiến trúc cốt lõi**: Ultra-Fast-Lane-Detection-v2 (UFLDv2 Hybrid Anchor ResNet-18, TPAMI 2022).  
> **Bộ dữ liệu chuẩn**: CULane (9 kịch bản đánh giá) & KITTI Urban (Replay & Hành lang xe chủ).

---

## 1. Quy Chuẩn Thứ Tự Điểm Neo Thống Nhất (Canonical Anchor Order)

- **Quy Ước Chuẩn Bắt Buộc**:
  + Mọi điểm neo vạch làn đường `lane_pts` BẮT BỘC phải được sắp xếp theo đúng quy chuẩn CULane / UFLDv2: **TỪ ĐƯỜNG CHÂN TRỜI XUỐNG NẮP CAPO**.
  + Tung độ `y` tăng dần từ `y_norm = 0.42` lên `1.0` (tương ứng `Index = 0` tại chân trời và `Index = 71` tại đáy ảnh).
  + Khi chuẩn hóa tọa độ điểm vạch: bắt buộc `lane_pts.sort(key=lambda p: p[1], reverse=False)`.
  + Tuyệt đối CẤM đảo ngược thứ tự trục y làm gãy thuật toán làm mượt thời gian EMA và tính toán độ cong Parabol.

---

## 2. Quy Chuẩn Khóa Chặt Danh Tính Làn (Strict Dictionary Return Rule)

- **Cấm Nhầm Lẫn Danh Tính Làn**:
  + Hàm giải mã `decode_ufld_predictions` BẮT BỘC phải trả về Từ điển Python (`dict`) với khóa là chính xác ID làn gốc của mạng: `{lane_idx: pts}` với `lane_idx in {0, 1, 2, 3}`:
    * `Làn 0`: Làn ngoài cùng bên trái (Left-outer) -> Cột neo dọc `loc_col[:, :, 0]`
    * `Làn 1`: Làn chủ bên trái xe (Left-ego) -> Hàng neo ngang `loc_row[:, :, 1]`
    * `Làn 2`: Làn chủ bên phải xe (Right-ego) -> Hàng neo ngang `loc_row[:, :, 2]`
    * `Làn 3`: Làn ngoài cùng bên phải (Right-outer) -> Cột neo dọc `loc_col[:, :, 3]`
  + Tuyệt đối CẤM gom thành danh sách `list` rồi gọi `enumerate()` bên ngoài để đánh lại ID làn, vì sẽ làm tráo đổi làn chủ và làn phụ, phá hỏng thuật toán phân loại và cảnh báo LDW.

---

## 3. Chuỗi Thứ Tự Xử Lý 5 Bước Bắt Buộc (Canonical Lane Pipeline Execution)

Mọi module tạo hành lang xe chủ và cảnh báo lệch làn BẮT BỘC tuân thủ chuỗi 5 bước tuần tự:
```text
[Bước 1: FIFO Tâm Xe Nắp Ca-pô] 
   -> [Bước 2: Đối Chuẩn Nhận Diện UFLD-R18] 
   -> [Bước 3: Thích Nghi Bề Rộng Làn Thực Tế] 
   -> [Bước 4: Xác Định Điểm Neo Vạch Ảo] 
   -> [Bước 5: Làm Mịn Đường Cong Parabol Sau Cùng]
```
- Giữ các bước thành các hàm chức năng độc lập.
- Tuyệt đối CẤM làm mịn đường cong trước khi neo giữ tâm xe và bề rộng làn.

---

## 4. Xử Lý Tình Huống Đô Thị Thiếu Vạch Sơn (Ego-path Corridor Fallback)

- Khi xe chạy trong đô thị không có vạch sơn hoặc vạch bị che khuất:
  + Kích hoạt cơ chế **Hành lang phối cảnh xe chủ (Ego-path Corridor Fallback)** dựa trên tâm xe và bề rộng làn trung bình trong bộ đệm lịch sử.
  + Tuyệt đối CẤM dùng các thuật toán xử lý ảnh thô sơ (Canny Edge + HoughLines) để bắt nhầm vỉa hè, quầy báo, bóng cây hoặc cản xe trước.
