# Implementation Plan: Khắc Phục Lỗi Neo Nhãn Chữ & Cân Chỉnh Trục Tọa Độ Pareto (Cell 4)

## 1. Bối cảnh & Hiện tượng Bất hợp lý
Sau khi chạy phiên thực nghiệm "Run All", hình ảnh biểu đồ `pareto_tradeoff.png` gặp hiện tượng bất hợp lý nghiêm trọng:
1. **Lỗi trôi dạt nhãn chữ (Text Misplacement)**: Nhãn chữ của `YOLOv8s (65.7 FPS)` (ô vuông cam ở góc trái) bị dịch ngang sang phải $+0.15\text{ ms}$, nằm đè ngay sát cạnh điểm của `YOLOv10s` (hình tròn xanh). Tương tự, nhãn của `YOLOv10s` bị đẩy văng sang phải gần `YOLO11s`.
2. **Hiện tượng méo mó thị giác do Auto-zoom (Visual Zoom Distortion)**: Toàn bộ chênh lệch giữa 4 mô hình chỉ nằm trong dải siêu hẹp $0.86\text{ ms}$ (từ $11.15\text{ ms}$ đến $12.02\text{ ms}$). Matplotlib tự động co trục X vào dải này khiến sai lệch tí hon $0.36\text{ ms}$ giữa v8s và v10s bị kéo giãn thành gần một nửa bề ngang màn hình.

## 2. Giải pháp Điều chỉnh Kỹ thuật trong Cell 4
1. **Neo nhãn chữ chính xác trên đỉnh Marker (Offset Points Anchoring)**:
   - Sử dụng `xy=(x, y)`, `xytext=(0, 14)`, `textcoords="offset points"`, `ha="center"`, `va="bottom"`.
   - Bổ sung khung viền nền bán trong suốt `bbox` để nhãn chữ nổi bật, không bị lẫn vào gridline hoặc marker khác.
   - Nhãn của model nào luôn nằm chính xác ở vị trí trung tâm ngay trên đỉnh marker của model đó.
2. **Cân chỉnh dải trục tọa độ X và Y (Margin Scaling)**:
   - Tính toán biên độ giãn nở trục tự động:
     ```python
     x_span = max(0.5, x_max - x_min)
     ax.set_xlim(x_min - max(0.8, x_span * 0.5), x_max + max(0.8, x_span * 0.5))
     y_span = max(1.0, y_max - y_min)
     ax.set_ylim(max(0.0, y_min - y_span * 0.25), min(100.0, y_max + y_span * 0.35))
     ```
   - Tránh hiện tượng phóng đại dải micro-giây, đồng thời tạo đủ khoảng trống phía trên (headroom) để nhãn chữ trên đỉnh không bị cắt phạm viền hình.

## 3. Tiêu chí Nghiệm thu (DoD)
- Mã nguồn Cell 4 trong [reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md) được cập nhật hoàn tất.
- Khi render `pareto_tradeoff.png`, nhãn chữ nằm ngay trên đầu marker tương ứng, biểu đồ cân đối, trực quan và khoa học.
