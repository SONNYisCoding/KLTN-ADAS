import sys
import re

sys.stdout.reconfigure(encoding='utf-8')

filepath = r'e:\KLTN-ADAS\reference\adas_baseline_verification.html'

with open(filepath, 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Update Header Quick Filter
old_filter_pattern = r'<div class="filter-bar">.*?</div>\s*<!-- Main Table -->'
new_filter = '''<div class="filter-bar">
      <span style="font-size: 12px; color: var(--text-dim); align-self: center; font-weight: 600;">Quick Filter:</span>
      <a href="#quan-baseline" class="anchor-chip quan">🛣️ Quan: UFLDv2 (Selected) • CLRNet &amp; LaneATT (Ref) • Canny &amp; SCNN &amp; RESA (Reject)</a>
      <a href="#triet-baseline" class="anchor-chip triet">🚗 Triet: YOLOv10s (Selected) • YOLOv8s &amp; YOLOv10n (Ref) • YOLO11s (Reject)</a>
      <a href="#khang-baseline" class="anchor-chip khang">📏 Khang: Depth Anything V2 (Selected) • Metric3D v2 &amp; UniDepth (Ref) • Stereo Geo &amp; Matching (Reject)</a>
    </div>

    <!-- Main Table -->'''

html = re.sub(old_filter_pattern, new_filter, html, flags=re.DOTALL)

# 2. Construct New Table Body
new_tbody = '''<tbody>
          <!-- ================= QUAN (LANE BOUNDARY) ================= -->
          <tr id="quan-baseline">
            <td rowspan="6" style="background: rgba(56, 189, 248, 0.03); border-right: 1px solid var(--border-color); vertical-align: top; padding-top: 20px;">
              <span class="member-badge quan">Quan (Lane Detection)</span>
              <div class="role-desc">Team Leader • Lane Boundary Subsystem</div>
              <div style="margin-top: 15px; font-size: 11px; color: var(--text-dim); line-height: 1.5;">
                <div><span style="color: var(--cyan-neon); font-weight: bold;">✓ 1 Selected</span> (Pipeline Master)</div>
                <div><span style="color: #f59e0b; font-weight: bold;">※ 2 Reference</span> Baselines</div>
                <div><span style="color: #ef4444; font-weight: bold;">✕ 3 Rejected</span> Alternatives</div>
              </div>
            </td>
            <td style="background: rgba(0, 229, 255, 0.03);">
              <div class="obj-title">
                <span class="obj-tag" style="background: rgba(16, 185, 129, 0.2); color: #10b981; border: 1px solid rgba(16, 185, 129, 0.4);">✓ SELECTED (MASTER)</span>
                <strong style="color: var(--cyan-neon);">UFLDv2 (ResNet-18)</strong>
              </div>
              <div style="font-size: 12px; color: var(--text-dim); margin-top: 2px;">Dataset: CULane (133k frames, 9 scenarios)</div>
            </td>
            <td style="background: rgba(0, 229, 255, 0.03);">
              <div class="paper-name" style="color: var(--cyan-neon);">Z. Qin et al. (IEEE TPAMI 2022)</div>
              <div class="paper-venue">Ultra Fast Structure-aware Deep Lane Detection V2</div>
              <a href="https://doi.org/10.1109/TPAMI.2022.3155799" target="_blank" class="link-academic" style="border-color: rgba(0, 229, 255, 0.4); color: var(--cyan-neon);">🏛️ IEEE TPAMI 2022 ↗</a>
            </td>
            <td style="background: rgba(0, 229, 255, 0.03);">
              <div class="benchmark-card quan" style="border-left-color: var(--cyan-neon); background: rgba(0, 229, 255, 0.05);">
                <div class="benchmark-header">
                  <span class="benchmark-role selected" style="color: var(--cyan-neon);">🚀 Selected Pipeline Master</span>
                  <span>CULane Official</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">🎯 Accuracy (F1 CULane):</span>
                  <span class="metric-badge pass">76.60% (High)</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">⏱️ Speed / Latency:</span>
                  <span class="metric-badge pass">&gt; 120 FPS (~4.0 ms)</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">💾 Peak VRAM:</span>
                  <span class="metric-badge pass">&lt; 350 MB (Ultra-light)</span>
                </div>
              </div>
            </td>
            <td style="background: rgba(0, 229, 255, 0.03);">
              <div class="bottleneck-box">
                <span class="bottleneck-tag" style="background: rgba(16, 185, 129, 0.15); color: #10b981; border-color: rgba(16, 185, 129, 0.4);">✓ Master Selection Rationale</span>
                <div>Sử dụng cơ chế phân loại theo 72 dòng quét ngang (Row-wise Classification) thay vì segmentation dày đặc, kết hợp B-Spline chống giật frame. Tốc độ cực nhanh 4.0ms, mở khóa 70% ngân sách tính toán cho phân hệ Detection và Monocular Depth.</div>
                <div class="rationale-text" style="color: var(--cyan-neon);">➔ <strong>Đạt chuẩn:</strong> Cân bằng tối ưu giữa độ chính xác (F1 76.6%) và thời gian thực trên Jetson Orin Nano.</div>
              </div>
            </td>
          </tr>

          <tr>
            <td>
              <div class="obj-title">
                <span class="obj-tag" style="background: rgba(245, 158, 11, 0.15); color: #f59e0b; border: 1px solid rgba(245, 158, 11, 0.4);">※ REFERENCE BASELINE</span>
                <strong style="color: #cbd5e1;">CLRNet (DLA-34)</strong>
              </div>
              <div style="font-size: 12px; color: var(--text-dim); margin-top: 2px;">Dataset: CULane (High-Accuracy SOTA)</div>
            </td>
            <td>
              <div class="paper-name">T. Zheng et al. (IEEE/CVF CVPR 2022)</div>
              <div class="paper-venue">Cross Layer Refinement Network for Lane Detection</div>
              <a href="https://arxiv.org/abs/2203.10350" target="_blank" class="link-academic">📄 CVPR 2022 ↗</a>
            </td>
            <td>
              <div class="benchmark-card quan">
                <div class="benchmark-header">
                  <span class="benchmark-role accuracy">🎯 Accuracy Benchmark SOTA</span>
                  <span>CULane Official</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">🎯 Accuracy (F1 CULane):</span>
                  <span class="metric-badge pass">79.58% (Top SOTA)</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">⏱️ Speed / Latency:</span>
                  <span class="metric-badge fail">~40 FPS (~24.5 ms)</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">💾 Peak VRAM:</span>
                  <span class="metric-badge fail">&gt; 1.1 GB (Nặng)</span>
                </div>
              </div>
            </td>
            <td>
              <div class="bottleneck-box">
                <span class="bottleneck-tag" style="background: rgba(245, 158, 11, 0.15); color: #f59e0b; border-color: rgba(245, 158, 11, 0.4);">※ Reference Rationale</span>
                <div>Dùng làm đối ứng cận trên về độ chính xác (SOTA F1 79.58%). Tuy nhiên module Cross-Layer ROISum tinh chế đặc trưng đa tầng gây trễ 24.5ms và VRAM &gt; 1.1GB, chiếm quá 65% ngân sách trễ toàn pipeline ADAS.</div>
                <div class="rationale-text">➔ <strong>Đối ứng:</strong> Khẳng định UFLDv2 chấp nhận hạ 3% F1 nhưng chạy nhanh hơn gấp 6 lần.</div>
              </div>
            </td>
          </tr>

          <tr>
            <td>
              <div class="obj-title">
                <span class="obj-tag" style="background: rgba(245, 158, 11, 0.15); color: #f59e0b; border: 1px solid rgba(245, 158, 11, 0.4);">※ REFERENCE BASELINE</span>
                <strong style="color: #cbd5e1;">LaneATT (ResNet-18)</strong>
              </div>
              <div style="font-size: 12px; color: var(--text-dim); margin-top: 2px;">Dataset: CULane (Anchor-based Attention)</div>
            </td>
            <td>
              <div class="paper-name">L. Tabelini et al. (IEEE/CVF CVPR 2021)</div>
              <div class="paper-venue">Keep Your Eyes on the Lane: Real-time Attention Anchor</div>
              <a href="https://arxiv.org/abs/2010.12035" target="_blank" class="link-academic">📄 CVPR 2021 ↗</a>
            </td>
            <td>
              <div class="benchmark-card quan">
                <div class="benchmark-header">
                  <span class="benchmark-role speed">⚡ Anchor-based Baseline</span>
                  <span>CULane Official</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">🎯 Accuracy (F1 CULane):</span>
                  <span class="metric-badge pass">75.13% (Good)</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">⏱️ Speed / Latency:</span>
                  <span class="metric-badge pass">~140 FPS (~7.0 ms)</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">💾 Peak VRAM:</span>
                  <span class="metric-badge pass">~480 MB</span>
                </div>
              </div>
            </td>
            <td>
              <div class="bottleneck-box">
                <span class="bottleneck-tag" style="background: rgba(245, 158, 11, 0.15); color: #f59e0b; border-color: rgba(245, 158, 11, 0.4);">※ Reference Rationale</span>
                <div>Dùng làm đối ứng trường phái Attention Anchors 2D. Tốc độ tốt (7.0ms), nhưng gặp hạn chế lớn khi rẽ cua gắt do mật độ anchor góc nghiêng bị phân tán, F1 thấp hơn UFLDv2 1.47%.</div>
                <div class="rationale-text">➔ <strong>Đối ứng:</strong> Làm rõ ưu thế của row-wise anchors trên các khúc cua và vạch mờ.</div>
              </div>
            </td>
          </tr>

          <tr>
            <td>
              <div class="obj-title">
                <span class="obj-tag" style="background: rgba(239, 68, 68, 0.15); color: #ef4444; border: 1px solid rgba(239, 68, 68, 0.4);">✕ REJECTED</span>
                <strong>RESA (ResNet-18)</strong>
              </div>
              <div style="font-size: 12px; color: var(--text-dim); margin-top: 2px;">Dataset: CULane (Recurrent Feature Shift)</div>
            </td>
            <td>
              <div class="paper-name">T. Zheng et al. (AAAI 2021)</div>
              <div class="paper-venue">Recurrent Feature-Shift Aggregator for Lane Detection</div>
              <a href="https://arxiv.org/abs/2008.13501" target="_blank" class="link-academic">📄 AAAI 2021 ↗</a>
            </td>
            <td>
              <div class="benchmark-card quan">
                <div class="benchmark-header">
                  <span class="benchmark-role fail">❌ Compute Inefficient</span>
                  <span>CULane Official</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">🎯 Accuracy (F1 CULane):</span>
                  <span class="metric-badge pass">74.50%</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">⏱️ Speed / Latency:</span>
                  <span class="metric-badge fail">~28 FPS (~35.0 ms)</span>
                </div>
              </div>
            </td>
            <td>
              <div class="bottleneck-box">
                <span class="bottleneck-tag">Compute Bottleneck</span>
                <div>Cơ chế dịch chuyển đặc trưng đệ quy (Recurrent Shift) tiêu tốn 35ms trên GPU, trễ quá lớn khiến hệ thống không thể đáp ứng tiêu chuẩn an toàn cảnh báo lệch làn LDW.</div>
                <div class="rationale-text">➔ <strong>Loại bỏ:</strong> Trễ cao, không khả thi khi kết hợp tracking và depth.</div>
              </div>
            </td>
          </tr>

          <tr>
            <td>
              <div class="obj-title">
                <span class="obj-tag" style="background: rgba(239, 68, 68, 0.15); color: #ef4444; border: 1px solid rgba(239, 68, 68, 0.4);">✕ REJECTED</span>
                <strong>SCNN (Spatial CNN)</strong>
              </div>
              <div style="font-size: 12px; color: var(--text-dim); margin-top: 2px;">Dataset: CULane (133k frames, 9 scenarios)</div>
            </td>
            <td>
              <div class="paper-name">X. Pan et al. (IEEE/CVF CVPR 2018)</div>
              <div class="paper-venue">Original Paper publishing CULane Dataset (CUHK / SenseTime)</div>
              <a href="https://arxiv.org/abs/1712.06080" target="_blank" class="link-academic">📄 arXiv:1712.06080 ↗</a>
            </td>
            <td>
              <div class="benchmark-card quan">
                <div class="benchmark-header">
                  <span class="benchmark-role fail">❌ Sequential Latency Barrier</span>
                  <span>CULane Official</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">🎯 Accuracy (F1 CULane):</span>
                  <span class="metric-badge pass">71.60%</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">⏱️ Speed / Latency:</span>
                  <span class="metric-badge fail">~7.5 FPS (~133.0 ms)</span>
                </div>
              </div>
            </td>
            <td>
              <div class="bottleneck-box">
                <span class="bottleneck-tag">Sequential Convolution Barrier</span>
                <div>Cơ chế truyền thông tin không gian dạng lát cắt (slice-by-slice spatial convolution) áp đặt ràng buộc tuần tự nghiêm ngặt, chặn đứng khả năng tính toán song song của GPU CUDA.</div>
                <div class="rationale-text">➔ <strong>Loại bỏ:</strong> Trễ 133ms vi phạm hoàn toàn thời gian thực.</div>
              </div>
            </td>
          </tr>

          <tr>
            <td>
              <div class="obj-title">
                <span class="obj-tag" style="background: rgba(239, 68, 68, 0.15); color: #ef4444; border: 1px solid rgba(239, 68, 68, 0.4);">✕ REJECTED</span>
                <strong>Canny-Hough</strong>
              </div>
              <div style="font-size: 12px; color: var(--text-dim); margin-top: 2px;">Dataset: CULane (Trapezoidal ROI)</div>
            </td>
            <td>
              <div class="paper-name">J. Canny (IEEE TPAMI 1986)</div>
              <div class="paper-venue">Duda &amp; Hart (CACM 1972) • Handcrafted Edge &amp; Line Detection</div>
              <a href="https://doi.org/10.1109/TPAMI.1986.4767851" target="_blank" class="link-academic">🏛️ IEEE TPAMI 1986 ↗</a>
            </td>
            <td>
              <div class="benchmark-card quan">
                <div class="benchmark-header">
                  <span class="benchmark-role speed">⚡ Handcrafted CPU Baseline</span>
                  <span>Classical Baseline</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">🎯 Accuracy (F1 CULane):</span>
                  <span class="metric-badge fail">&lt; 40.0% (Poor)</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">⏱️ Speed / Latency:</span>
                  <span class="metric-badge pass">&gt; 100 FPS (~10.0 ms)</span>
                </div>
              </div>
            </td>
            <td>
              <div class="bottleneck-box">
                <span class="bottleneck-tag">Critical Failure</span>
                <div>Ngưỡng gradient thủ công sụp đổ hoàn toàn dưới bóng cây, vết nứt mặt đường, chói đèn pha ban đêm và vạch kẻ mờ, tạo ra tỷ lệ báo động giả (False Alarms) nguy hiểm.</div>
                <div class="rationale-text">➔ <strong>Loại bỏ:</strong> Thiết lập chặn dưới của các phương pháp xử lý ảnh cổ điển.</div>
              </div>
            </td>
          </tr>

          <!-- ================= TRIET (DETECTION & TRACKING) ================= -->
          <tr id="triet-baseline">
            <td rowspan="4" style="background: rgba(16, 185, 129, 0.03); border-right: 1px solid var(--border-color); vertical-align: top; padding-top: 20px;">
              <span class="member-badge triet">Triet (Detection & Tracking)</span>
              <div class="role-desc">Member • Object Detection &amp; Multi-Object Tracking</div>
              <div style="margin-top: 15px; font-size: 11px; color: var(--text-dim); line-height: 1.5;">
                <div><span style="color: #10b981; font-weight: bold;">✓ 1 Selected</span> (Pipeline Master)</div>
                <div><span style="color: #f59e0b; font-weight: bold;">※ 2 Reference</span> Baselines</div>
                <div><span style="color: #ef4444; font-weight: bold;">✕ 1 Rejected</span> Architecture</div>
              </div>
            </td>
            <td style="background: rgba(16, 185, 129, 0.04);">
              <div class="obj-title">
                <span class="obj-tag" style="background: rgba(16, 185, 129, 0.2); color: #10b981; border: 1px solid rgba(16, 185, 129, 0.4);">✓ SELECTED (MASTER)</span>
                <strong style="color: #10b981;">YOLOv10s (+ ByteTrack)</strong>
              </div>
              <div style="font-size: 12px; color: var(--text-dim); margin-top: 2px;">Dataset: BDD100K 10-Class Benchmark &amp; KITTI Track</div>
            </td>
            <td style="background: rgba(16, 185, 129, 0.04);">
              <div class="paper-name" style="color: #10b981;">A. Wang et al. (Tsinghua University 2024)</div>
              <div class="paper-venue">YOLOv10: Real-Time End-to-End Object Detection</div>
              <a href="https://arxiv.org/abs/2405.14458" target="_blank" class="link-academic" style="border-color: rgba(16, 185, 129, 0.4); color: #10b981;">📄 arXiv:2405.14458 ↗</a>
            </td>
            <td style="background: rgba(16, 185, 129, 0.04);">
              <div class="benchmark-card triet" style="border-left-color: #10b981; background: rgba(16, 185, 129, 0.05);">
                <div class="benchmark-header">
                  <span class="benchmark-role selected" style="color: #10b981;">🚀 Master NMS-Free Detector</span>
                  <span>BDD100K 10 Classes</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">🎯 Accuracy (mAP₅₀):</span>
                  <span class="metric-badge pass">52.87% (10 Lớp)</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">⏱️ Detector Trễ:</span>
                  <span class="metric-badge pass">7.15 ms (~140 FPS)</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">⚡ Full Track Trễ (p95):</span>
                  <span class="metric-badge pass">15.38 ms (72.2 FPS)</span>
                </div>
              </div>
            </td>
            <td style="background: rgba(16, 185, 129, 0.04);">
              <div class="bottleneck-box">
                <span class="bottleneck-tag" style="background: rgba(16, 185, 129, 0.15); color: #10b981; border-color: rgba(16, 185, 129, 0.4);">✓ Master Selection Rationale</span>
                <div>Cơ chế phân bổ nhãn kép Consistent Dual Assignments triệt tiêu hoàn toàn thuật toán NMS truyền thống, loại bỏ jitter độ trễ đuôi p95. Kết hợp thuật toán ByteTrack 2 tầng duy trì ID ổn định ngay cả khi xe bị che khuất tạm thời.</div>
                <div class="rationale-text" style="color: #10b981;">➔ <strong>Đạt chuẩn:</strong> Đảm bảo thời gian đáp ứng cận trên tiền định, đạt chuẩn an toàn ISO 26262 ASIL-D.</div>
              </div>
            </td>
          </tr>

          <tr>
            <td>
              <div class="obj-title">
                <span class="obj-tag" style="background: rgba(245, 158, 11, 0.15); color: #f59e0b; border: 1px solid rgba(245, 158, 11, 0.4);">※ REFERENCE BASELINE</span>
                <strong style="color: #cbd5e1;">YOLOv8s</strong>
              </div>
              <div style="font-size: 12px; color: var(--text-dim); margin-top: 2px;">Dataset: MS COCO &amp; BDD100K 10-Class</div>
            </td>
            <td>
              <div class="paper-name">G. Jocher et al. (Ultralytics 2023)</div>
              <div class="paper-venue">State-of-the-Art Real-Time Vision Framework</div>
              <a href="https://github.com/ultralytics/ultralytics" target="_blank" class="link-academic">🐙 Ultralytics YOLOv8 ↗</a>
            </td>
            <td>
              <div class="benchmark-card triet">
                <div class="benchmark-header">
                  <span class="benchmark-role accuracy">🎯 High Capacity / One-to-Many</span>
                  <span>BDD100K Val</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">🎯 Accuracy (mAP₅₀):</span>
                  <span class="metric-badge pass">~52.50% (Tương đương)</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">⏱️ Detector Trễ:</span>
                  <span class="metric-badge pass">6.85 ms</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">⚠️ Full Track Trễ (p95):</span>
                  <span class="metric-badge fail">24.80 ms (+ NMS Jitter)</span>
                </div>
              </div>
            </td>
            <td>
              <div class="bottleneck-box">
                <span class="bottleneck-tag" style="background: rgba(245, 158, 11, 0.15); color: #f59e0b; border-color: rgba(245, 158, 11, 0.4);">※ Reference Rationale</span>
                <div>Đại diện tiêu biểu nhất cho kiến trúc One-to-Many truyền thống. Dù trễ danh định thấp (6.85ms), bước NMS hậu xử lý làm phát sinh thêm 2.5–4.0ms trễ ngẫu nhiên khi vào nút giao đông đúc, khiến p95 vọt lên 24.8ms.</div>
                <div class="rationale-text">➔ <strong>Đối ứng:</strong> Minh chứng bằng thực nghiệm sự cần thiết của giải pháp NMS-Free trong môi trường giao thông phức tạp.</div>
              </div>
            </td>
          </tr>

          <tr>
            <td>
              <div class="obj-title">
                <span class="obj-tag" style="background: rgba(245, 158, 11, 0.15); color: #f59e0b; border: 1px solid rgba(245, 158, 11, 0.4);">※ REFERENCE BASELINE</span>
                <strong style="color: #cbd5e1;">YOLOv10n</strong>
              </div>
              <div style="font-size: 12px; color: var(--text-dim); margin-top: 2px;">Dataset: BDD100K 10-Class Benchmark</div>
            </td>
            <td>
              <div class="paper-name">A. Wang et al. (Tsinghua University 2024)</div>
              <div class="paper-venue">YOLOv10 Nano Variant (2.27M Parameters)</div>
              <a href="https://arxiv.org/abs/2405.14458" target="_blank" class="link-academic">📄 arXiv:2405.14458 ↗</a>
            </td>
            <td>
              <div class="benchmark-card triet">
                <div class="benchmark-header">
                  <span class="benchmark-role speed">⚡ Ultra-lightweight Nano</span>
                  <span>BDD100K Val</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">🎯 Accuracy (mAP₅₀):</span>
                  <span class="metric-badge fail">48.20% (Hụt 4.67%)</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">⏱️ Detector Trễ:</span>
                  <span class="metric-badge pass">4.20 ms (~238 FPS)</span>
                </div>
              </div>
            </td>
            <td>
              <div class="bottleneck-box">
                <span class="bottleneck-tag" style="background: rgba(245, 158, 11, 0.15); color: #f59e0b; border-color: rgba(245, 158, 11, 0.4);">※ Reference Rationale</span>
                <div>Dùng làm đối ứng cận dưới siêu nhẹ. Dù tốc độ rất nhanh (4.2ms), số tham số quá nhỏ (2.27M) khiến mô hình bị thiếu dung lượng học (Under-capacity), bỏ sót người đi bộ và xe đạp ở xa (Pedestrian Recall tụt &gt; 12%).</div>
                <div class="rationale-text">➔ <strong>Đối ứng:</strong> Luận chứng rằng bản Small (8.03M params) là điểm cân bằng Pareto hoàn hảo cho bài toán an toàn xe tự hành.</div>
              </div>
            </td>
          </tr>

          <tr>
            <td>
              <div class="obj-title">
                <span class="obj-tag" style="background: rgba(239, 68, 68, 0.15); color: #ef4444; border: 1px solid rgba(239, 68, 68, 0.4);">✕ REJECTED</span>
                <strong>YOLO11s</strong>
              </div>
              <div style="font-size: 12px; color: var(--text-dim); margin-top: 2px;">Dataset: MS COCO Pretrain &amp; BDD100K</div>
            </td>
            <td>
              <div class="paper-name">Ultralytics Team (09/2024)</div>
              <div class="paper-venue">Ultralytics Latest YOLO Architecture</div>
              <a href="https://github.com/ultralytics/ultralytics" target="_blank" class="link-academic">🐙 Ultralytics YOLO11 ↗</a>
            </td>
            <td>
              <div class="benchmark-card triet">
                <div class="benchmark-header">
                  <span class="benchmark-role fail">❌ Non-deterministic NMS Tail</span>
                  <span>BDD100K Val</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">🎯 Accuracy (mAP₅₀):</span>
                  <span class="metric-badge pass">~53.00%</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">⏱️ Detector Trễ:</span>
                  <span class="metric-badge pass">7.40 ms</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">⚠️ Tail Latency p95:</span>
                  <span class="metric-badge fail">&gt; 25.0 ms (Biến thiên)</span>
                </div>
              </div>
            </td>
            <td>
              <div class="bottleneck-box">
                <span class="bottleneck-tag">ISO 26262 Violation</span>
                <div>Quay trở lại kiến trúc One-to-Many truyền thống với khâu NMS O(N²), gây hiện tượng biến thiên độ trễ đuôi p95 không thể kiểm soát khi mật độ vật thể tăng cao, vi phạm yêu cầu thời gian thực tiền định của hệ thống an toàn xe hơi.</div>
                <div class="rationale-text">➔ <strong>Loại bỏ:</strong> Không đáp ứng tiêu chuẩn an toàn nhúng thời gian thực ASIL-D.</div>
              </div>
            </td>
          </tr>

          <!-- ================= KHANG (DEPTH & COLLISION) ================= -->
          <tr id="khang-baseline">
            <td rowspan="5" style="background: rgba(245, 158, 11, 0.03); border-right: 1px solid var(--border-color); vertical-align: top; padding-top: 20px;">
              <span class="member-badge khang">Khang (Depth & Collision)</span>
              <div class="role-desc">Member • Monocular Depth &amp; FCW Subsystem</div>
              <div style="margin-top: 15px; font-size: 11px; color: var(--text-dim); line-height: 1.5;">
                <div><span style="color: #f59e0b; font-weight: bold;">✓ 1 Selected</span> (Pipeline Master)</div>
                <div><span style="color: #f59e0b; font-weight: bold;">※ 2 Reference</span> Baselines</div>
                <div><span style="color: #ef4444; font-weight: bold;">✕ 2 Rejected</span> Classical Stereos</div>
              </div>
            </td>
            <td style="background: rgba(245, 158, 11, 0.04);">
              <div class="obj-title">
                <span class="obj-tag" style="background: rgba(16, 185, 129, 0.2); color: #10b981; border: 1px solid rgba(16, 185, 129, 0.4);">✓ SELECTED (MASTER)</span>
                <strong style="color: #f59e0b;">Depth Anything V2 (ViT-S Metric)</strong>
              </div>
              <div style="font-size: 12px; color: var(--text-dim); margin-top: 2px;">Dataset: KITTI Metric Depth &amp; In-the-wild Benchmark</div>
            </td>
            <td style="background: rgba(245, 158, 11, 0.04);">
              <div class="paper-name" style="color: #f59e0b;">L. Yang et al. (TikTok / HKU 2024)</div>
              <div class="paper-venue">Depth Anything V2: A Foundation Monocular Metric Model</div>
              <a href="https://arxiv.org/abs/2406.09414" target="_blank" class="link-academic" style="border-color: rgba(245, 158, 11, 0.4); color: #f59e0b;">📄 arXiv:2406.09414 ↗</a>
            </td>
            <td style="background: rgba(245, 158, 11, 0.04);">
              <div class="benchmark-card khang" style="border-left-color: #f59e0b; background: rgba(245, 158, 11, 0.05);">
                <div class="benchmark-header">
                  <span class="benchmark-role selected" style="color: #f59e0b;">🚀 Master Metric Monocular Model</span>
                  <span>KITTI Official</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">🎯 Sai số KITTI AbsRel:</span>
                  <span class="metric-badge pass">&lt; 0.095 (Metric Chuẩn)</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">🎯 Sai số Vật thể RMSE:</span>
                  <span class="metric-badge pass">3.88 m (&lt; 4.0 m)</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">⏱️ Tốc độ / Trễ:</span>
                  <span class="metric-badge pass">~83 FPS (~12.0 ms)</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">💾 Peak VRAM:</span>
                  <span class="metric-badge pass">&lt; 500 MB (Siêu nhẹ)</span>
                </div>
              </div>
            </td>
            <td style="background: rgba(245, 158, 11, 0.04);">
              <div class="bottleneck-box">
                <span class="bottleneck-tag" style="background: rgba(16, 185, 129, 0.15); color: #10b981; border-color: rgba(16, 185, 129, 0.4);">✓ Master Selection Rationale</span>
                <div>Tận dụng sức mạnh biểu diễn không gian của Foundation Model ViT-S được huấn luyện tự giám sát trên 62M ảnh, ánh xạ trực tiếp cự ly vật lý mét thực Z [m]. VRAM siêu nhẹ (&lt; 500MB) và trễ chỉ 12ms mở đường tích hợp hoàn hảo vào ngân sách 37ms của Master Pipeline.</div>
                <div class="rationale-text" style="color: #f59e0b;">➔ <strong>Đạt chuẩn:</strong> Đủ độ chính xác tính TTC theo tiêu chuẩn an toàn ISO 15623 trên camera đơn giá rẻ.</div>
              </div>
            </td>
          </tr>

          <tr>
            <td>
              <div class="obj-title">
                <span class="obj-tag" style="background: rgba(245, 158, 11, 0.15); color: #f59e0b; border: 1px solid rgba(245, 158, 11, 0.4);">※ REFERENCE BASELINE</span>
                <strong style="color: #cbd5e1;">Metric3D v2</strong>
              </div>
              <div style="font-size: 12px; color: var(--text-dim); margin-top: 2px;">Dataset: KITTI Depth Benchmark</div>
            </td>
            <td>
              <div class="paper-name">H. Yin et al. (2024)</div>
              <div class="paper-venue">Metric3D v2: Canonical Metric Camera Space Model</div>
              <a href="https://arxiv.org/abs/2404.15506" target="_blank" class="link-academic">📄 arXiv:2404.15506 ↗</a>
            </td>
            <td>
              <div class="benchmark-card khang">
                <div class="benchmark-header">
                  <span class="benchmark-role accuracy">🎯 Monocular SOTA Benchmark</span>
                  <span>KITTI Official</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">🎯 Sai số KITTI AbsRel:</span>
                  <span class="metric-badge pass">0.071 (SOTA Đỉnh Cao)</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">🎯 Sai số Vật thể RMSE:</span>
                  <span class="metric-badge pass">3.12 m</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">⏱️ Tốc độ / Trễ:</span>
                  <span class="metric-badge fail">15–22 FPS (~45.0–65.0 ms)</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">💾 Peak VRAM:</span>
                  <span class="metric-badge fail">&gt; 3.2 GB (Quá Tải)</span>
                </div>
              </div>
            </td>
            <td>
              <div class="bottleneck-box">
                <span class="bottleneck-tag" style="background: rgba(245, 158, 11, 0.15); color: #f59e0b; border-color: rgba(245, 158, 11, 0.4);">※ Reference Rationale</span>
                <div>Dùng làm đối ứng cận trên tuyệt đối về độ chính xác metric (AbsRel 0.071). Tuy nhiên, khối biến đổi Canonical Camera Transform quá nặng nề, ngốn &gt; 3.2GB VRAM và trễ tới 65ms, làm sập ngân sách phần cứng nhúng biên Jetson.</div>
                <div class="rationale-text">➔ <strong>Đối ứng:</strong> Minh chứng Depth Anything V2 bám sát độ chính xác SOTA nhưng nhẹ hơn 6 lần về bộ nhớ và nhanh hơn 4 lần.</div>
              </div>
            </td>
          </tr>

          <tr>
            <td>
              <div class="obj-title">
                <span class="obj-tag" style="background: rgba(245, 158, 11, 0.15); color: #f59e0b; border: 1px solid rgba(245, 158, 11, 0.4);">※ REFERENCE BASELINE</span>
                <strong style="color: #cbd5e1;">UniDepth</strong>
              </div>
              <div style="font-size: 12px; color: var(--text-dim); margin-top: 2px;">Dataset: KITTI &amp; NYUv2 Benchmark</div>
            </td>
            <td>
              <div class="paper-name">L. Piccinelli et al. (IEEE/CVF CVPR 2024)</div>
              <div class="paper-venue">Universal Monocular Metric Depth Estimation</div>
              <a href="https://arxiv.org/abs/2403.18915" target="_blank" class="link-academic">📄 CVPR 2024 ↗</a>
            </td>
            <td>
              <div class="benchmark-card khang">
                <div class="benchmark-header">
                  <span class="benchmark-role accuracy">🎯 Zero-Shot ViT Baseline</span>
                  <span>CVPR 2024</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">🎯 Sai số KITTI AbsRel:</span>
                  <span class="metric-badge pass">0.078 (Rất Tốt)</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">🎯 Sai số Vật thể RMSE:</span>
                  <span class="metric-badge pass">3.45 m</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">⏱️ Tốc độ / Trễ:</span>
                  <span class="metric-badge fail">18–28 FPS (~35.0–55.0 ms)</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">💾 Peak VRAM:</span>
                  <span class="metric-badge fail">2.8 GB (35% GPU)</span>
                </div>
              </div>
            </td>
            <td>
              <div class="bottleneck-box">
                <span class="bottleneck-tag" style="background: rgba(245, 158, 11, 0.15); color: #f59e0b; border-color: rgba(245, 158, 11, 0.4);">※ Reference Rationale</span>
                <div>Dùng làm đối ứng trường phái ước lượng camera nội suy tự động không cần calib (Zero-shot Camera Calibration). Dù đa năng nhưng kiến trúc ViT khổng lồ chiếm tới 2.8GB VRAM (35% tổng GPU), nếu ghép vào pipeline sẽ kéo toàn bộ hệ thống tụt xuống &lt; 10 FPS.</div>
                <div class="rationale-text">➔ <strong>Đối ứng:</strong> Làm rõ sự đánh đổi giữa tính tổng quát hóa không gian đa camera và tính khả thi trong xe thương mại.</div>
              </div>
            </td>
          </tr>

          <tr>
            <td>
              <div class="obj-title">
                <span class="obj-tag" style="background: rgba(239, 68, 68, 0.15); color: #ef4444; border: 1px solid rgba(239, 68, 68, 0.4);">✕ REJECTED</span>
                <strong>Stereo Geometry</strong>
              </div>
              <div style="font-size: 12px; color: var(--text-dim); margin-top: 2px;">Dataset: KITTI Stereo / 3D Triangulation</div>
            </td>
            <td>
              <div class="paper-name">H. C. Longuet-Higgins (Nature 1981)</div>
              <div class="paper-venue">A Computer Algorithm for Reconstructing a Scene from Two Projections</div>
              <a href="https://www.nature.com/articles/293133a0" target="_blank" class="link-academic">🏛️ Nature 1981 ↗</a>
            </td>
            <td>
              <div class="benchmark-card khang">
                <div class="benchmark-header">
                  <span class="benchmark-role stereo">📷 Hardware Rig / Geometric</span>
                  <span>Stereo Rig</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">📷 Cảm biến Yêu cầu:</span>
                  <span class="metric-badge fail">Hệ thống Camera Kép Calib</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">🎯 Sai số KITTI AbsRel:</span>
                  <span class="metric-badge pass">0.085</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">⏱️ Tốc độ Tính toán:</span>
                  <span class="metric-badge pass">~10.0 ms</span>
                </div>
              </div>
            </td>
            <td>
              <div class="bottleneck-box">
                <span class="bottleneck-tag">Calibration Drift Vulnerability</span>
                <div>Phương pháp tam giác lượng hình học Epipolar đòi hỏi khoảng cách cơ sở baseline B cố định tuyệt đối. Khi xe di chuyển dằn xóc, rung lắc cơ học làm lệch trục camera (Calibration Drift), khiến sai số tính khoảng cách bùng nổ theo cấp số nhân.</div>
                <div class="rationale-text">➔ <strong>Loại bỏ:</strong> Đòi hỏi 2 camera tốn kém, không đáp ứng mục tiêu chi phí thấp (&lt; $800) của đề tài.</div>
              </div>
            </td>
          </tr>

          <tr>
            <td>
              <div class="obj-title">
                <span class="obj-tag" style="background: rgba(239, 68, 68, 0.15); color: #ef4444; border: 1px solid rgba(239, 68, 68, 0.4);">✕ REJECTED</span>
                <strong>Stereo Matching (SGBM)</strong>
              </div>
              <div style="font-size: 12px; color: var(--text-dim); margin-top: 2px;">Dataset: KITTI Stereo 2015 Benchmark</div>
            </td>
            <td>
              <div class="paper-name">H. Hirschmüller (IEEE TPAMI 2008)</div>
              <div class="paper-venue">Stereo Processing by Semi-Global Matching and Mutual Info</div>
              <a href="https://doi.org/10.1109/TPAMI.2007.1166" target="_blank" class="link-academic">🏛️ IEEE TPAMI 2008 ↗</a>
            </td>
            <td>
              <div class="benchmark-card khang">
                <div class="benchmark-header">
                  <span class="benchmark-role fail">❌ Disparity Matching Failure</span>
                  <span>KITTI Stereo</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">🎯 Sai số KITTI AbsRel:</span>
                  <span class="metric-badge pass">0.082</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">🎯 Sai số Vật thể RMSE:</span>
                  <span class="metric-badge pass">3.85 m</span>
                </div>
                <div class="benchmark-row">
                  <span class="metric-key">⏱️ Tốc độ / Trễ:</span>
                  <span class="metric-badge fail">~18.0 ms (Khá nặng)</span>
                </div>
              </div>
            </td>
            <td>
              <div class="bottleneck-box">
                <span class="bottleneck-tag">Textureless Region Failure</span>
                <div>Thuật toán khớp khối bán toàn cục (Semi-Global Block Matching) phụ thuộc vào kết cấu bề mặt. Sụp đổ hoàn toàn tại các vùng đồng màu thiếu vân đặc trưng như mặt đường nhựa đen, kính chắn gió hoặc bề mặt phản chiếu.</div>
                <div class="rationale-text">➔ <strong>Loại bỏ:</strong> Khuyết tật vùng ảnh đồng màu, chi phí phần cứng stereo kép vượt ngưỡng đề tài.</div>
              </div>
            </td>
          </tr>
        </tbody>'''

# Replace the tbody
html = re.sub(r'<tbody>.*?</tbody>', new_tbody, html, flags=re.DOTALL)

with open(filepath, 'w', encoding='utf-8') as f:
    f.write(html)

print("adas_baseline_verification.html updated successfully!")
