# WALKTHROUGH: BIÊN SOẠN TÀI LIỆU CHUYÊN ĐỀ KIẾN TRÚC HỆ THỐNG LÀN ĐA TẦNG V2.0

> **Mã công việc**: `DOC-QU-LANE-0123-CLR-V2`  
> **Tài liệu tạo mới**: [reference_quan/KIEN_TRUC_HE_THONG_LAN_0123_CLR_VA_PHAN_QUYET_LDW_V2.md](file:///e:/KLTN-ADAS/reference_quan/KIEN_TRUC_HE_THONG_LAN_0123_CLR_VA_PHAN_QUYET_LDW_V2.md)  
> **Quy chuẩn tuân thủ**: Rule 2 (Individual Plans & Walkthroughs trong `AGENTS.md`), ISO 17361:2019.

---

## 1. TỔNG QUAN KẾT QUẢ THỰC HIỆN
Đã biên soạn hoàn chỉnh tài liệu chuyên đề chuyên sâu bằng định dạng Markdown thuần (không tạo bản `.html` theo đúng yêu cầu của người dùng):

- **Đường dẫn tệp**: `e:\KLTN-ADAS\reference_quan\KIEN_TRUC_HE_THONG_LAN_0123_CLR_VA_PHAN_QUYET_LDW_V2.md`
- **Dung lượng**: ~17 KB (7 Mục lớn toàn diện).

---

## 2. NỘI DUNG KỸ THUẬT ĐƯỢC HỆ THỐNG HÓA
1. **Phân định 2 tầng dữ liệu**:
   - Tầng 1: Hạ tầng vật lý (`0, 1, 2, 3`) từ UFLDv2 Hybrid Anchor ($91.224$ tham số, khóa 53 hàng neo mặt đất $y \ge 215\text{ px}$). Tuân thủ quy tắc Zero Virtual Markings (không sinh vạch ảo khi thiếu vạch).
   - Tầng 2: Hành lang an toàn động học (`C, L, R`) theo Pinhole Camera.
2. **Quy trình hình thành chi tiết**:
   - `Lane C`: Khóa 26 hàng nắp ca-pô trên $c_u$; nối 27 hàng viễn cảnh theo Best Reference Lane và hàm Smoothstep S-curve ($3\alpha^2 - 2\alpha^3$).
   - `Lane L & Lane R`: Khổ an toàn $2.20\text{m}$, tịnh tiến song song hai bên Lane C; tích hợp cơ chế co ngót khi gặp xe đỗ lấn đường mà không bẻ cong vạch sơn Làn 1, 2.
3. **Phán quyết LDW Gated Near-Zone**:
   - Khóa vùng kiểm tra chỉ trong 26 hàng cận ca-pô ($Z \le 9.5\text{m}$), loại bỏ hoàn toàn vùng nhìn xa, triệt tiêu 100% cảnh báo giả khi vào cua theo đúng ISO 17361.
4. **Hợp đồng dữ liệu `ExtendedLaneEstimate`**.
