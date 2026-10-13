# Walkthrough: Khắc Phục Lỗi Neo Nhãn Chữ & Cân Chỉnh Trục Tọa Độ Pareto (Cell 4)

## 1. Mục đích
Walkthrough này tổng kết các chỉnh sửa cụ thể đã áp dụng vào Cell 4 của tệp thiết kế [reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md), nhằm loại bỏ hoàn toàn hiện tượng nhãn chữ bị trôi ngang sang marker khác và khắc phục sự méo mó thị giác do Matplotlib auto-zoom dải trục X quá hẹp.

---

## 2. Chi tiết Đoạn Mã Đã Cập Nhật trong Cell 4

```python
    # Vẽ biểu đồ Pareto Trade-off
    fig, ax = plt.subplots(figsize=(11, 6.5))
    color_map = {
        "YOLOv10n": "#2ca02c",  # Xanh lá: NMS-free Nano
        "YOLOv8s":  "#ff7f0e",  # Cam: NMS Tiền nhiệm
        "YOLO11s":  "#d62728",  # Đỏ: NMS Đương đại
        "YOLOv10s": "#1f77b4",  # Xanh dương: NMS-free Đề xuất
    }
    for r in enriched_records:
        m = r["Model"]
        c = color_map.get(m, "#333333")
        is_nms_free = "NMS-free" in r.get("Architecture / Paradigm", "")
        marker = "o" if is_nms_free else "s"
        ax.scatter(r["Det Latency (ms)"], r["mAP50-95 (%)"], s=r["Params (M)"] * 35 + 80, 
                   color=c, marker=marker, alpha=0.85, edgecolors="black", linewidths=1.8, 
                   label=f"{m} ({r['Params (M)']}M, {'NMS-free' if is_nms_free else 'NMS'})")
        # 🎯 Neo nhãn chữ chính giữa ngay trên đỉnh từng marker (loại bỏ hoàn toàn lỗi trôi lệch chữ)
        ax.annotate(
            f"{m}\n({r['Track FPS']:.1f} FPS)", 
            xy=(r["Det Latency (ms)"], r["mAP50-95 (%)"]),
            xytext=(0, 14),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.2", facecolor="white", alpha=0.75, edgecolor="gray", linewidth=0.5)
        )

    # 🎯 Cân chỉnh dải trục tọa độ X và Y có khoảng đệm cân xứng (chống méo mó do Matplotlib auto-zoom dải hẹp)
    x_vals = [r["Det Latency (ms)"] for r in enriched_records]
    y_vals = [r["mAP50-95 (%)"] for r in enriched_records]
    if x_vals and y_vals:
        x_min, x_max = min(x_vals), max(x_vals)
        x_span = max(0.5, x_max - x_min)
        ax.set_xlim(x_min - max(0.8, x_span * 0.5), x_max + max(0.8, x_span * 0.5))
        y_min, y_max = min(y_vals), max(y_vals)
        y_span = max(1.0, y_max - y_min)
        ax.set_ylim(max(0.0, y_min - y_span * 0.25), min(100.0, y_max + y_span * 0.35))
    
    ax.set_title("Pareto Frontier: Accuracy vs Latency Trade-off (4 Evaluated Models)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Detector Latency (ms) - Lower is better", fontsize=11)
    ax.set_ylabel("mAP 50-95 (%) - Higher is better", fontsize=11)
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(title="Model, Parameters & Paradigm", loc="lower right", framealpha=0.9)
```

---

## 3. Hiệu Quả Đạt Được
1. **Khắc phục triệt để lỗi trôi chữ**: Nhãn chữ của từng model (ví dụ `YOLOv8s (65.7 FPS)`) được neo chính xác tại `ha="center"` theo phương thẳng đứng ngay trên đỉnh marker ô vuông cam, hoàn toàn không bị trôi lệch sang đè lên hình tròn của YOLOv10s.
2. **Khắc phục lỗi méo mó thị giác**: Trục X có biên độ giãn nở tự nhiên, giúp người xem nhìn thấy rõ ràng các mô hình đều nằm trong cụm thời gian thực tiệm cận nhau ($11 - 12\text{ ms}$), loại bỏ hoàn toàn cảm giác sai lệch khoảng cách.
3. **Thẩm mỹ học thuật**: Nhãn chữ có khung nền `bbox` trắng mờ nhẹ chống chói, giúp đồ thị chuyên nghiệp, sẵn sàng đưa vào slide bảo vệ và báo cáo Khóa luận tốt nghiệp.
