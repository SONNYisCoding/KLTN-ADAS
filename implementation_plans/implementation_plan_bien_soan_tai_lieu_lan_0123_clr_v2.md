# IMPLEMENTATION PLAN: BIÊN SOẠN TÀI LIỆU CHUYÊN ĐỀ KIẾN TRÚC HỆ THỐNG LÀN ĐA TẦNG V2.0

> **Mã công việc**: `DOC-QU-LANE-0123-CLR-V2`  
> **Tài liệu tạo mới**: [reference_quan/KIEN_TRUC_HE_THONG_LAN_0123_CLR_VA_PHAN_QUYET_LDW_V2.md](file:///e:/KLTN-ADAS/reference_quan/KIEN_TRUC_HE_THONG_LAN_0123_CLR_VA_PHAN_QUYET_LDW_V2.md)  
> **Tài liệu tham chiếu mã nguồn**: [reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md](file:///e:/KLTN-ADAS/reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md) (Cell 6 & Cell 7)  
> **Quy chuẩn tuân thủ**: Rule 2 (Individual Plans & Walkthroughs trong `AGENTS.md`), ISO 17361:2019.

---

## 1. MỤC TIÊU CÔNG VIỆC
- Lưu giữ và hệ thống hóa bằng văn bản học thuật toàn bộ cơ sở lý thuyết, công thức toán học và phương án hình thành hệ thống làn đa tầng `0, 1, 2, 3, C, L, R` cùng cơ chế phán quyết LDW Gated Near-Zone v2.0 đã được cài đặt trong Cell 6 của Master Notebook Phân hệ 2.
- Không tạo bản `.html` theo đúng chỉ đạo của người dùng (chỉ dùng Markdown cho tài liệu kỹ thuật).

---

## 2. NỘI DUNG TÀI LIỆU CẦN ĐẠT
1. **Phân định rõ 2 tầng dữ liệu**:
   - Tầng Thực thể Hạ tầng vật lý (`0, 1, 2, 3`): Trích xuất từ mô hình UFLDv2 Hybrid Anchor.
   - Tầng Hành lang An toàn Động học (`C, L, R`): Sinh từ Pinhole Camera và mô hình xe.
2. **Chi tiết thuật toán hình thành**:
   - `Lane C`: Khóa cứng 26 hàng nắp ca-pô trên $c_u$, nối 27 hàng viễn cảnh qua Best Reference Lane và hàm Smoothstep S-curve ($3\alpha^2 - 2\alpha^3$).
   - `Lane L & Lane R`: Khổ an toàn $2.20\text{m}$ ($1.85\text{m} + 2 \times 0.175\text{m}$) có cơ chế co ngót khi có vật cản đỗ lấn đường.
3. **Cơ chế phán quyết LDW Gated Near-Zone**:
   - Khóa vùng kiểm tra chỉ trong 26 hàng neo cận ca-pô ($Z \le 9.5\text{m}$), loại bỏ hoàn toàn vùng nhìn xa, triệt tiêu 100% cảnh báo giả khi vào cua theo đúng ISO 17361.
4. **Hợp đồng dữ liệu `ExtendedLaneEstimate`**.
