# KẾ HOẠCH THI CÔNG: KHẮC PHỤC TRIỆT ĐỂ LỖI VẠCH CHĨA LÊN TRỜI VÀ BỀ RỘNG LÀN 731 PX TRÊN KITTI (CELL 6 & CELL 7)

## 1. Bối Cảnh & Cơ Sở Thực Nghiệm
- **Tài liệu căn cứ**: [TRICH_XUAT_MA_TRAN_NEO_THUC_NGHIEM_KITTI_UFLDV2.md](file:///e:/KLTN-ADAS/reference_quan/TRICH_XUAT_MA_TRAN_NEO_THUC_NGHIEM_KITTI_UFLDV2.md)
- **Dữ liệu thực nghiệm GPU**:
  + [kitti_canonical_anchor_matrix.json](file:///e:/KLTN_ADAS_ARTIFACT/kitti_canonical_anchor_matrix.json) (KITTI Seq 0001 Frame 27).
  + [canonical_lane_anchors_matrix.json](file:///e:/KLTN_ADAS_ARTIFACT/canonical_lane_anchors_matrix.json) (CULane Benchmark).
  + [kitti_ufldv2_verification.jpg](file:///e:/KLTN_ADAS_ARTIFACT/kitti_ufldv2_verification.jpg).
- **Quy tắc bắt buộc**:
  + **Rule 5.14**: Quy ước thứ tự điểm neo thống nhất theo chuẩn CULane: `Idx = 0` tại đường chân trời (`y_norm = 0.42`), `Idx = 71` tại nắp ca-pô (`y_norm = 1.0`). Sắp xếp điểm vạch theo chiều `y` tăng dần từ trên xuống dưới (`lane_pts.sort(key=lambda p: p[1], reverse=False)`).
  + **Rule 7**: Phạm vi can thiệp tối thiểu. Tuyệt đối không can thiệp vào Cell 2.5; chỉ cập nhật định vị chính xác tại Cell 6 và Cell 7 trong [THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md](file:///e:/KLTN-ADAS/reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md).

---

## 2. Chi Tiết Hai Lỗi Cần Khắc Phục

### Lỗi 1: Vạch làn chĩa lên trời (Skyward Projection Bug)
- **Nguyên nhân gốc rễ**: 
  + Thuật toán hậu xử lý cũ quét toàn bộ 72 hàng neo hoặc dùng phép ngoại suy Parabol bậc 2 (`np.polyfit`) ngược lên trên Vùng chết chân trời (Horizon Deadzone: Row 0..11 trên KITTI có giá trị `null` hoặc `p < 0.38`), khiến đường cong bị vểnh ngược lên vùng trời phía trên `cv = 172.85 px`.
- **Giải pháp triệt để**:
  + Cơ chế **Hàng neo hợp lệ đầu tiên thích ứng (Adaptive First Valid Anchor)**:
    - Duyệt hàng neo xuôi từ `Idx = 0` xuống `Idx = 71`.
    - Xác định `first_valid_idx`: Hàng đầu tiên có đủ 2 vạch chủ (`x1 is not None`, `x2 is not None`), xác suất `p1 > 0.40, p2 > 0.40` và khoảng cách hai vạch `w_ego >= 60 px` (tránh các điểm nhiễu tại điểm tụ).
    - Cắt bỏ 100% các hàng neo từ `0` đến `first_valid_idx - 1`. Tuyệt đối không vẽ hoặc ngoại suy đa thức vượt lên trên `first_valid_idx`.
    - Dải vẽ vạch hợp lệ chỉ đi từ `first_valid_idx` (ví dụ Row 12 trên KITTI, Row 8 trên CULane) xuôi xuống nắp ca-pô (`Idx = 71`).

### Lỗi 2: Bề rộng làn 731 px trên đường 2 chiều không có vạch tim (731 px Road Width Bug)
- **Nguyên nhân gốc rễ**:
  + Chuỗi KITTI 0001 là đường đô thị không có vạch sơn trắng phân làn ở giữa. Mạng UFLDv2 bắt 2 mép bó vỉa hai bên lề đường làm `Lane 1` (`x1 = 109 px`) và `Lane 2` (`x2 = 840 px`), tạo ra khoảng cách `W_road = 731 px`.
  + Xe chủ di chuyển ở phần đường bên phải (`cu = 609.6 px > xc = 474.5 px`). Việc coi 731 px là một làn xe chủ khiến độ lệch tâm bị tính sai lệch thành `+135.1 px`, kích hoạt cảnh báo sai LDW liên tục.
- **Giải pháp triệt để**:
  + Cơ chế **Tổng hợp hành lang làn xe chủ nửa phải (Right-half Ego Corridor Synthesis)**:
    - Điều kiện kích hoạt: Khi phát hiện lòng đường quá rộng `W_road > 550 px` và tâm xe nằm ở nửa phải `cu > xc`:
      * `x2_ego(y) = x2(y)` (Giữ nguyên mép bó vỉa bên phải thực tế của mô hình).
      * `x1_ego(y) = xc(y) = (x1(y) + x2(y)) / 2` (Tổng hợp mép trái ảo chính là tim đường phân làn).
    - Kết quả:
      * Bề rộng làn xe chủ chuẩn: `W_ego = x2 - x1_ego = 840 - 474.5 = 365.5 px` (tương đương 3.3m thực tế, đúng tiêu chuẩn thiết kế đường đô thị).
      * Tâm làn xe chủ: `xc_ego = (474.5 + 840) / 2 = 657.25 px`.
      * Độ lệch tâm xe chủ: `d_offset = cu - xc_ego = 609.6 - 657.25 = -47.65 px` (tương đương lệch trái nhẹ ~0.43m, an toàn tuyệt đối theo ISO 17361 `<= 0.45m`, triệt tiêu hoàn toàn báo động sai LDW).

---

## 3. Các Bước Triển Khai Kỹ Thuật Cụ Thể

### Bước 1: Cập nhật Cell 6 trong `THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md`
- **Vị trí**: Khối định nghĩa giải mã `decode_ufld_predictions` và bộ xử lý hành lang `extract_ego_corridor`.
- **Nội dung sửa đổi**:
  1. Thống nhất thứ tự ma trận neo từ trên xuống dưới (`Idx = 0` đến `71`), danh sách điểm sắp xếp `y` tăng dần (`reverse=False`).
  2. Bổ sung thuật toán quét động `first_valid_idx`: Chỉ lấy các điểm từ `first_valid_idx` trở xuống nắp ca-pô.
  3. Bổ sung bộ lọc tách làn 2 chiều: Khi `x2 - x1 > 550 px` và `cu > xc`, tự động chia đôi làn và gán `x1_ego = xc`.

### Bước 2: Cập nhật Cell 7 trong `THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md`
- **Vị trí**: Vòng lặp suy luận Replay GPU trên 834 frames KITTI và hàm vẽ HUD demo.
- **Nội dung sửa đổi**:
  1. Bảo đảm đa giác hành lang xe chủ (`corridor_polygon`) chỉ nối các điểm từ `first_valid_idx` xuống `bottom_idx`, không vẽ nhọn lên trời.
  2. Hiển thị thông số LDW và chỉ số an toàn ISO 17361 chuẩn xác dựa trên `xc_ego` đã hiệu chỉnh.

### Bước 3: Đồng bộ hóa Tài Liệu HTML
- Chạy script `sync_html_docs.py` để cập nhật đồng bộ các file `.html` tương ứng.

### Bước 4: Kiểm Chứng Thực Nghiệm Cục Bộ (Sanity Check)
- Chạy script kiểm thử độc lập trên frame 27 KITTI để xác nhận:
  1. 100% điểm vạch không vượt quá `first_valid_idx` (y >= 194 px).
  2. Làn xe chủ có bề rộng ~366 px và độ lệch an toàn trong chuẩn ISO 17361.
