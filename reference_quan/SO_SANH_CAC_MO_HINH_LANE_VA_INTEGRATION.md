# So sánh Các Mô hình Lane Detection & Protocol Tích hợp Hệ thống (Integration Protocol)

> **Phạm vi**: Nhánh nghiên cứu của **Quân (Track 2: Lane Detection & Master Pipeline Integration Architecture)**.

---

## 1. Bảng So sánh Chuyên sâu 5 Mô hình Lane Detection Baseline

Dựa trên mã nguồn tại [`Phân chia/Quân/src/adas_baselines/lane/`](file:///j:/Capstone/KLTN-ADAS/Phân%20chia/Quân/src/adas_baselines/lane) và các cấu hình tại [`Phân chia/Quân/configs/lane/`](file:///j:/Capstone/KLTN-ADAS/Phân%20chia/Quân/configs/lane):

| Tiêu chí So sánh | Canny-ROI-Hough | UFLD-R18 | LaneATT | RESA | CLRNet |
|---|---|---|---|---|---|
| **Phương pháp cốt lõi** | Heuristic thị giác cổ điển (Edge + ROI + Hough Transform) | Grid-based row-wise classification | Anchor-based attention mechanism | Recurrent spatial feature aggregation | Multi-scale cross-layer feature refinement |
| **Kiến trúc Backbone** | Không có (CPU Rule-based) | ResNet-18 | ResNet-18 / ResNet-34 | ResNet-18 / ResNet-50 | ResNet-18 / DLA-34 |
| **Số lượng tham số** | 0 (Rule-based) | ~12M | ~12M – 35M | ~15M | ~15M – 24M |
| **Độ phân giải đầu vào** | $1640 \times 590$ | $288 \times 800$ | $288 \times 800$ | $288 \times 800$ | $320 \times 800$ |
| **Official CULane F1 (%)** | ~30.0% – 35.0% (Chỉ làm sanity baseline) | ~72.3% – 73.1% | ~75.6% – 76.8% | ~75.3% – 76.3% | **~79.6% – 80.5% (SOTA Baseline)** |
| **Tốc độ xử lý (FPS trên RTX 4060)** | > 200 FPS (CPU) | **> 170 FPS (Rất nhanh)** | ~140 FPS | ~50 – 70 FPS | ~90 – 110 FPS |
| **Khả năng xử lý đường cong (`Curve`)** | Rất kém (Hough thẳng) | Trung bình | Tốt (Anchor-based) | Khá (Feature propagation) | **Xuất sắc (Line IoU Loss)** |
| **Khả năng xử lý bóng đổ (`Shadow`) / Đêm (`Night`)** | Phá sản hoàn toàn | Khá | Tốt | **Xuất sắc (Nhờ RESA module)** | **Xuất sắc** |
| **Repo Commit Pinned** | Internal code | `353df107756b8c03c22c` | `2f8583ba14eccba05e6779` | `2d4e6312673eedd41ace54` | `7269e9d1c1c650343b6c7` |

---

## 2. Quy chuẩn Đánh giá Official CULane Evaluator Protocol

Theo bài báo gốc CULane (Pan et al., SCNN, AAAI 2018):

1. **Bán kính IoU vạch kẻ đường (Line IoU)**: Mỗi vạch kẻ đường được vẽ với độ rộng **30 pixels**. Chỉ số IoU giữa vạch dự đoán và ground truth được tính trên mặt phẳng ảnh gốc $1640 \times 590$.
2. **Ngưỡng chấp nhận (IoU Threshold)**: Điểm dự đoán được tính là **True Positive (TP)** nếu $IoU \ge 0.5$.
3. **Quy tắc tính Scenario F1-measure**:
   $$\text{Precision} = \frac{TP}{TP + FP}, \quad \text{Recall} = \frac{TP}{TP + FN}, \quad F_1 = \frac{2 \cdot \text{Precision} \cdot \text{Recall}}{\text{Precision} + \text{Recall}}$$
4. **Quy tắc đặc thù kịch bản `Crossroad`**: Kịch bản `Crossroad` không có nhãn vạch kẻ đường cố định. Evaluator chỉ đếm số lượng vạch giả **False Positives (FP)** sinh ra (không tính TP hay FN vào công thức F1 chung).

---

## 3. Quy chuẩn Output Contract v1 (`adas_baselines.contracts`)

Mọi mô hình Lane Detection khi xuất kết quả phải đóng gói đúng cấu trúc `LanePolyline` và `FrameRecord` để chuyển tiếp đổi giao cho downstream ego-path:

```json
{
  "frame_id": "00001",
  "timestamp_seconds": 0.033,
  "lanes": [
    {
      "role": "left",
      "points": [[0.35, 0.90], [0.42, 0.70], [0.47, 0.60]],
      "confidence": 0.94
    },
    {
      "role": "right",
      "points": [[0.65, 0.90], [0.58, 0.70], [0.53, 0.60]],
      "confidence": 0.92
    }
  ]
}
```

- **Tọa độ chuẩn hóa (Normalized Coordinates)**: Tất cả điểm `points` nằm trong khoảng $[0.0, 1.0]$.
- **Role semantics**: Phân định `left` (vạch trái làn ego), `right` (vạch phải làn ego), `other` (các vạch làn lân cận).

---

## 4. Protocol Lựa chọn Pipeline Tích hợp Cuối cùng (Pareto Frontier Integration)

Nhóm không giả định rằng việc ghép các mô hình có metric độc lập tốt nhất (ví dụ: `CLRNet` + `YOLOv10m` + `Depth Anything V2`) sẽ tự động tạo ra hệ thống cảnh báo tốt nhất.

### Ma trận 45 Tổ hợp Đánh giá (45 Candidates Matrix)

$$5 \text{ Lane Models} \times 3 \text{ Detectors} \times 3 \text{ Depth Models} = 45 \text{ tổ hợp pipeline}$$

### Tiêu chí Ưu tiên Downstream (Collision Warning Optimization)

Hệ thống tích hợp cuối cùng được chọn dựa trên bài toán tối ưu có điều kiện:

$$\begin{aligned}
\text{maximize} \quad & \text{Dangerous-Event Recall} \\
\text{subject to} \quad & \text{False Alarms per minute} \le \text{Ngưỡng cho phép} \\
& p_{95} \text{ End-to-End Latency} \le 33.3 \text{ ms (hoặc 66.6 ms)} \\
& \text{Peak VRAM} \le 8.0 \text{ GB (trên laptop RTX 4060)}
\end{aligned}$$

### Bốn Cấu hình Tích hợp Bắt buộc Báo cáo

1. `Fast Stack`: Ưu tiên tốc độ tối đa (ví dụ: `UFLD-R18` + `YOLOv10n` + `DAV2 Metric Small`).
2. `Accurate Stack`: Ghép các mô hình thắng cuộc độc lập (ví dụ: `CLRNet` + `YOLOv10m` + `Metric3D`).
3. `Balanced Stack`: Nằm trên đường cong tối ưu Pareto (Pareto Frontier) giữa Accuracy và Latency.
4. `Proposed Integration Stack`: Cấu hình được chọn thực tế sau khi tuning ngưỡng rủi ro trên tập `Integration val`.
