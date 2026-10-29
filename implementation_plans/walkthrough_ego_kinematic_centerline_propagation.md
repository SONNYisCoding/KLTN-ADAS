# WALKTHROUGH: KHÓA CỨNG ĐIỂM NEO NẮP CA-PÔ TRÊN TRỤC CAMERA (PHÂN HỆ 2)

> **Mục tiêu**: Báo cáo nghiệm thu việc khóa cứng 10 điểm neo nắp ca-pô trên đường trục camera (`CU_CAM`), triệt tiêu hoàn toàn sai lệch tọa độ nắp ca-pô so với trục camera.

---

## I. NGUYÊN NHÂN LỖI TRONG PHIÊN BẢN TRƯỚC (CULane_Test_2)

* Trong phiên bản `CULane_Test_2`, công thức cũ đã nhân hệ số độ lệch `d_stable` với `dy_px = y * img_h - cv`:
  * Tại chân trời (`dy_px = 0`), độ lệch bằng 0 (điểm neo nằm đúng `cu`).
  * Tại nắp ca-pô (`dy_px = 202 px`), độ lệch đạt cực đại (`offset_px = 84 - 90 px`), kéo vạch tim xe lệch sang `525 px` (thay vì `609.6 px` của trục camera).
* **Sai lệch bản chất**: Camera được gắn cứng vào xe, do đó tại nắp ca-pô (ngay trước camera), tâm xe bắt buộc phải trùng với trục camera `CU_CAM`. Việc dịch chuyển điểm neo nắp ca-pô theo độ lệch làn đường là hoàn toàn nghịch đảo với thực tế vật lý.

---

## II. GIẢI PHÁP ĐÃ THỰC HIỆN

1. **Khóa cứng 10 điểm neo cận nắp ca-pô trên trục camera**:
   * Điểm neo đáy sát nắp ca-pô (Index -1, `y = 1.0`): Hoành độ cố định tuyệt đối tại `cu_norm = CU_CAM / W` (`609.5593 / 1242 = 0.490788`).
   * Toàn bộ 10 điểm neo cận nắp ca-pô (từ Index -10 đến -1): Cố định tại `cu_norm`.
   * Độ lệch giữa tim xe nắp ca-pô và trục camera: **0.00000 pixels**.

2. **Uốn cong chuyển tiếp mượt mà cho các điểm viễn cảnh (từ điểm 11 đến chân trời)**:
   * Điểm neo thứ 11 tiếp giáp hoàn hảo với trục camera (`cu_norm`) với đạo hàm tiếp tuyến bằng 0.
   * Càng tiến về phía chân trời (vùng nhìn xa 5 - 30m), tim xe uốn cong dần về phía vạch chỉ dẫn làn đường theo hàm chuyển tiếp Cosine mượt mà ($R \ge 50\text{m}$).

3. **Ràng buộc đối xứng 2 vạch biên**:
   * Tại 10 điểm neo nắp ca-pô:
     * Vạch trái: `x_left = cu_norm - (w_lane_px / 2) / W`
     * Vạch phải: `x_right = cu_norm + (w_lane_px / 2) / W`
   * Đảm bảo xe luôn nằm chính xác ở vị trí trung tâm giữa 2 vạch, vạch tim xe Lane C xuất phát thẳng từ tâm nắp ca-pô trên trục camera.

---

## III. KẾT QUẢ KIỂM THỬ THỰC TẾ

1. **Kiểm tra tọa độ 10 điểm nắp ca-pô**:
   * Index -1 (nắp ca-pô): `609.5593 px` (Sai lệch so với `CU_CAM`: `0.0 px`).
   * Index -10 (điểm thứ 10): `609.5593 px` (Sai lệch so với `CU_CAM`: `0.0 px`).
   * Chuyển tiếp êm dịu từ điểm thứ 11 ra xa.
2. **Cú pháp AST Notebook**: Toàn bộ 12/12 cells trong [reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md](file:///e:/KLTN-ADAS/reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md) đạt trạng thái `[PASS]`.
3. **Đồng bộ preview**: Đã đồng bộ sang [reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.html](file:///e:/KLTN-ADAS/reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.html).
