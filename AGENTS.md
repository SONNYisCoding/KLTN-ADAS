# AGENTS.md — KLTN-ADAS Master Control Plane

> **Dự án**: Nghiên cứu & Xây dựng Hệ thống ADAS Cảnh báo Va chạm Thời gian thực Dựa trên Thị giác Máy tính (Only-Vision Real-time ADAS)  
> **Kiến trúc**: 3 Phân hệ Độc lập + Master Integrated Fusion Pipeline  
> **Mục tiêu**: Liêm chính khoa học 100%, Thời gian thực (FPS >= 30, Latency <= 35ms), Không Token rác, Không Hardcode.

---

## 1. Bảng Điều Hướng Ngữ Cảnh (Scoped Context Routing)

Agent CHỈ ĐƯỢC nạp tệp luật chuyên biệt tương ứng với nhiệm vụ được giao để bảo toàn Context Window:

| Miền Nhiệm Vụ | Tệp Luật Bắt Buộc | Nội Dung Trọng Tâm |
| :--- | :--- | :--- |
| **Full Pipeline / Fusion / Replay / Deliverables** | `.agents/rules/00_MASTER_PIPELINE_CONTRACTS.md` | Data contracts, Latency budget (<=35ms), Lateral in-lane gating, Decoupled HUD, Run manifest v1.0.0 |
| **Phát hiện & Bám vết (Detection & Tracking)** | `.agents/rules/01_DETECTION_TRACKING.md` | YOLOv10s, ByteTrack, BDD100K 10 lớp, KITTI 834 frames, Ablation track_low_thresh, Pareto HOTA/MOTA |
| **Phát hiện Vạch làn & Cảnh báo Chệch làn (LDW)** | `.agents/rules/02_LANE_DETECTION.md` | UFLDv2 Hybrid Anchor ResNet-18, CULane 9 scenarios, Neo từ Chân trời -> Capo, Dict return {0,1,2,3} |
| **Độ sâu Đơn mục & Tính toán Va chạm (Depth & TTC)** | `.agents/rules/03_DEPTH_TTC_ENGINE.md` | Metric Depth Anything V2 (max edge 518px), ROI 20% inset, LiDAR 64-beam calib, 1D Adaptive Kalman, ISO 15623 |
| **Báo cáo Khoa học, Trình bày & Quản lý Task** | `.agents/rules/04_ACADEMIC_REPORTING.md` | Giấu tên riêng, Văn phong trung lập, Không KaTeX vỡ trong chat, Portable paths, Plans & Walkthroughs |

---

## 2. 6 Nguyên Tắc Tối Thượng (Non-Negotiable Invariants)

1. **Liêm Chính Khoa Học Tuyệt Đối (Zero Mock / Zero Hardcoded Metrics):**
   - Tuyệt đối CẤM gán cứng (hardcode) từ điển hoặc mảng số liệu hiệu năng (F1, mAP, Latency, FPS, VRAM, TTC, RMSE) mà không chạy qua mô hình và dữ liệu thật.
   - CẤM in log ngụy tạo thành công khi không có đối tượng hoặc kết quả giải mã rỗng; phải kích hoạt Fail-Fast (`RuntimeError`).
   - Phân định minh bạch: "Số liệu tự chạy thực nghiệm" vs "Số liệu tham chiếu bài báo gốc".

2. **Bảo Toàn Phạm Vi Dữ Liệu Thực Nghiệm (Zero Heuristic Slicing):**
   - Tuyệt đối CẤM chèn lệnh cắt xén frame heuristic (`[:100]`, `[:50]`) trong pha đánh giá hoặc replay.
   - Chạy 100% dữ liệu thực tế (KITTI 834 frames, CULane 9 kịch bản). Cơ chế `DRY_RUN = True` chỉ dùng 3-5 frames giả lập cú pháp.

3. **Giao Tiếp An Toàn Tuyệt Đối (Zero-Dollar Chat Rule):**
   - Tuyệt đối CẤM sử dụng dấu đô-la trong tin nhắn chat với Người dùng để tránh làm vỡ parser KaTeX của IDE.
   - Biểu diễn công thức toán học và đơn vị bằng văn bản thường hoặc ký tự Unicode trực quan.

4. **Đường Dẫn Khả Chuyển & Giấu Tên Riêng (Portable Paths & Anonymization):**
   - Tuyệt đối KHÔNG gắn cứng đường dẫn ổ đĩa cá nhân (`e:/`, `c:/`). Dùng `/KLTN-ADAS/...` hoặc đường dẫn tương đối.
   - Tuyệt đối KHÔNG ghi tên riêng thành viên (`Triết`, `Khang`, `Quân`) trong tài liệu học thuật (`reference/`, slide).

5. **Can Thiệp Tối Thiểu & Tập Trung Cục Bộ (Minimal Invasive Editing):**
   - Chỉ chỉnh sửa đúng cell/hàm/file có vấn đề; tuyệt đối không tự ý sửa lan man sang các cell/file ổn định khác.

6. **Kiểm Chứng Liên Khung, Kịch Bản Biên & Chống Hồi Quy (Temporal, Edge-Case & Anti-Regression Gate):**
   - **Chống mù dấu & mù thời gian**: Mọi thuật toán theo chuỗi khung hình (VO, Clothoid, Tracking, LDW, TTC) BẮT BỘC phải đo cả tính liên tục theo thời gian (độ giật liên khung `|ΔX|/frame`, sai số có dấu, số lần đảo dấu/vẫy đuôi, tính đơn điệu vật lý) — tuyệt đối KHÔNG chỉ dựa vào trung bình trị tuyệt đối (`ADE`, `MAE`) trên từng khung độc lập.
   - **Kiểm tra trực quan theo chuỗi chuyển tiếp & đủ kịch bản biên**: Phải soi ảnh theo trình tự thời gian liên tiếp (ví dụ: vào cua → đỉnh cua → trả lái → đi thẳng, đường chữ S, cua nhẹ, đường thẳng, dừng đỗ, che khuất) thay vì xem rời rạc từng khung; chủ động phá bỏ thiên kiến chỉ kiểm tra lỗi vòng trước.
   - **Tái kiểm tra chống hồi quy sau mỗi lần sửa/gỡ cơ chế**: Bất cứ khi nào gỡ bỏ hoặc thay đổi một thành phần/ràng buộc cũ, BẮT BỘC liệt kê và chạy lại kiểm chứng toàn bộ chức năng, bất biến và trường hợp biên phụ thuộc vào nó trước khi kết luận đạt.

---

## 3. Quy Trình Nghiệm Thu & Kiểm Toán (Definition of Done)

Trước khi báo cáo hoàn thành nhiệm vụ, Agent BẮT BỘC phải thực thi lệnh kiểm toán tĩnh:
```powershell
python scripts/audit_adas_rules.py
```
Điều kiện hoàn thành: Script thoát với mã `0` (`PASS`).
