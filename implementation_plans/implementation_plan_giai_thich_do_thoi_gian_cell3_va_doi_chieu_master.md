# Implementation Plan: Bổ Sung Chú Thích Kỹ Thuật Đo Thời Gian Cell 3 & Đối Chiếu Master Pipeline 4 Cases

## 1. Mục tiêu
1. Bổ sung các chú thích kỹ thuật chuyên sâu vào Cell 3 của [reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md) để làm rõ:
   - Bản chất sai số đo đạc do cơ chế thực thi bất đồng bộ trên GPU (CUDA Asynchronous Execution) và vai trò bắt buộc của `torch.cuda.synchronize()`.
   - Cơ chế bóc tách rạch ròi giữa thời gian suy luận mạng nơ-ron phát hiện (`Det Latency`) qua `speed` dict của Ultralytics Engine và thời gian thuật toán bám vết ByteTrack (`ByT Latency`) trên CPU.
2. Rà soát toàn diện kiến trúc [reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md](file:///e:/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md):
   - Phân tích sự khác biệt bản chất giữa "Pipeline kiểm thử độc lập" (sử dụng Frozen Reference Mock với giá trị cố định) và "Master Integrated Pipeline" (thực thi đồng thời cả 3 mạng Deep Learning thật trên GPU cho 4 kịch bản đối chứng CASE 1 - 4).
   - Đánh giá các rủi ro, điểm tương thích và giải pháp đồng bộ kỹ thuật khi áp dụng logic đo đạc từ pipeline độc lập sang Master Pipeline.

## 2. Lộ Trình Triển Khai Tuần Tự Nâng Cấp Master Pipeline 4 Cases
- [x] **Bước 1**: Tinh chỉnh ghi chú đo thời gian trong Cell 3 của `THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md` đưa lên phần mô tả markdown đầu Cell 3.
- [ ] **Bước 2**: Nâng cấp Cell 3 trong `THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`:
  + Cập nhật `DetectionTrackingAdapter`: Thêm `torch.cuda.synchronize()`, bóc tách `dt_det` & `dt_byt`, thêm `reset_tracker()`.
  + Cập nhật `DepthTTCAdapter`: Thêm `torch.cuda.synchronize()`, bóc tách `dt_depth` & `dt_ttc`, thêm `reset_state()`.
- [ ] **Bước 3**: Cập nhật Cell 4 trong `THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`:
  + Cập nhật `MasterIntegratedPipeline.process_frame()` tiếp nhận đủ 5 tham số độ trễ (`dt_lane`, `dt_det`, `dt_byt`, `dt_depth`, `dt_ttc`).
  + Cập nhật schema `FrameRecord v1.0.0` để lưu chi tiết các trường latency thành phần.
  + Thêm phương thức `reset_sequence_state()`.
- [ ] **Bước 4**: Cập nhật Cell 5 trong `THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md`:
  + Gọi `pipeline.reset_sequence_state()` tại đầu mỗi chuỗi video (`0000`, `0001`, `0002`).
  + Cập nhật khối Render HUD Banner hiển thị đầy đủ 5 thành phần đo đạc thời gian thực 100% (không có dấu `*`, không hardcoded).
- [ ] **Bước 5**: Kiểm tra tính toàn vẹn cú pháp Python và lập tệp walkthrough hoàn tất.
