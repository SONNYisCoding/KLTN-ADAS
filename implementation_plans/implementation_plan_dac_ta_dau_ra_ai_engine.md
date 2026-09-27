# KẾ HOẠCH TRIỂN KHAI: ĐẶC TẢ KẾT QUẢ ĐẦU RA VÀ QUY CHUẨN LƯU TRỮ ARTIFACTS CỦA INTEGRATED AI ENGINE (3 LUỒNG THỊ GIÁC)

## 1. Mục tiêu
* Soạn thảo tài liệu kỹ thuật chuyên đề: `QUY_CHUAN_LUU_TRU_KET_QUA_DAU_RA_AI_ENGINE.md` tại `reference/`.
* Hệ thống hóa, phân tích chi tiết:
  1. Đặc tả kết quả đầu ra cụ thể của 3 luồng nhận thức thị giác trong khối `⚡ INTEGRATED AI ENGINE`:
     - **Luồng 1 (Lane Perception)**: UFLDv2 ResNet-18 (Row Anchor, B-Spline, Ego-path corridor, Lateral offset).
     - **Luồng 2 (Detection & Tracking)**: YOLOv10s + ByteTrack (NMS-free, 10 Classes BDD100K, Invariant Track ID, State vector).
     - **Luồng 3 (Monocular Depth & TTC)**: Depth Anything V2 (Dense metric map, Object distance Z, Relative speed vz, ISO 15623 TTC).
  2. Quy chuẩn bộ tệp tin lưu trữ dữ liệu (Artifacts Suite) tương ứng:
     - `frames.jsonl`: Tệp tích hợp trung tâm lưu FrameRecord cho từng khung hình.
     - `depth/*.npy` hoặc `.png` 16-bit: Thư mục nhị phân lưu ma trận độ sâu hệ mét dày đặc.
     - `frames.csv`: Bảng thống kê số liệu phẳng phục vụ phân tích Pandas/Excel.
     - `summary.json`: Báo cáo KPI nghiệm thu (FPS, p95 Latency, Peak VRAM, thống kê cảnh báo).
     - `run_manifest.json`: Kê khai chứng thực tính tái lặp khoa học (SHA-256).
     - `demo_hud_annotated.mp4`: Video minh chứng trực quan tích hợp cả 3 luồng.
  3. Bảng ánh xạ 1-1 giữa Nội dung Đầu ra và Tệp tin/Định dạng Lưu trữ tương ứng.
## 2. Cấu trúc Tài liệu Đã Hoàn Thiện
1. **Tổng quan Kiến trúc `⚡ INTEGRATED AI ENGINE` (3 Luồng Nhận thức)**.
2. **Liệt kê Chi tiết Kết quả Đầu ra của 3 Luồng** (Lane, Detection & Tracking, Monocular Depth & TTC).
3. **Quy chuẩn Bộ Tệp tin Lưu trữ Artifacts** (`frames.jsonl`, `depth/*.npy`, `frames.csv`, `summary.json`, `run_manifest.json`, `demo_hud_annotated.mp4`).
4. **Bảng Ánh xạ Toàn diện: Nội dung Đầu ra ➔ Cấu trúc Tệp Lưu trữ**.
5. **Phân tích Chuyên sâu: Kiến trúc Luồng Dữ liệu (Dataflow) vs Lập lịch Thực thi Phần cứng (Execution Scheduling)**:
   - Dataflow topology: Bắt buộc là nhánh song song (Fork/Broadcast $I_t$), không thể nối tiếp cascade $A \rightarrow B \rightarrow C$.
   - Hardware execution: Đang chạy tuần tự theo thời gian (Time-Multiplexed / Serial) trên GPU.
   - Bảng so sánh định lượng: Tuần tự thời gian (40.8 ms, 25 FPS, VRAM 1.8GB, 0% temporal mismatch) vs Song song (24-28 ms, 35-42 FPS, VRAM 2.8GB).
   - Lý do chọn tuần tự thời gian cho giai đoạn Baseline.

## 3. Các bước thực hiện
- [x] Soạn thảo và lưu trữ tài liệu `reference/QUY_CHUAN_LUU_TRU_KET_QUA_DAU_RA_AI_ENGINE.md`.
- [x] Cập nhật Mục 5 phân tích chuyên sâu Dataflow vs Execution Scheduling.
- [x] Cập nhật walkthrough `implementation_plans/walkthrough_dac_ta_dau_ra_ai_engine.md`.
- [ ] Báo cáo kết quả và tóm tắt với người dùng.

