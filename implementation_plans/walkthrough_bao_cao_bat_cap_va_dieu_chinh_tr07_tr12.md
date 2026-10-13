# Walkthrough: Báo cáo Nhận diện Bất cập Thực nghiệm & Đề xuất Điều chỉnh Kỹ thuật Benchmark Bám vết (TR-07 đến TR-12)

## 1. Tóm tắt Nhiệm vụ
Đã tạo lập tài liệu nghiên cứu chuyên sâu [BAO_CAO_BAT_CAP_THUC_NGHIEM_VA_DE_XUAT_DIEU_CHINH_TR07_TR12.md](file:///e:/KLTN-ADAS/reference/BAO_CAO_BAT_CAP_THUC_NGHIEM_VA_DE_XUAT_DIEU_CHINH_TR07_TR12.md) ghi nhận toàn diện 5 bất cập thực nghiệm thực tế từ kết quả chạy Cell 3 trên Kaggle, phân tích nguyên nhân gốc rễ và đề xuất 4 phương án điều chỉnh kỹ thuật chuẩn mực khoa học làm kim chỉ nam cho các bước cập nhật mã nguồn tiếp theo.

## 2. Các điểm cốt lõi đã được ghi nhận trong tài liệu
1. **Minh bạch hóa số liệu mAP**: Thừa nhận thực tế khách quan sau 100 epochs trên BDD100K 10 lớp, YOLOv8s đạt 30.40% mAP50-95 và 53.99% mAP50, nhỉnh hơn YOLOv10s (30.22% mAP50-95, 53.52% mAP50). Lợi thế cốt lõi của YOLOv10s là NMS-free và ít hơn 35.7% tham số chứ không phải mAP vượt trội.
2. **Nguyên nhân san phẳng độ trễ**: Làm rõ chi phí cố định (Letterbox resize + ByteTrack Kalman Filter trên CPU ~8-10ms) là nguyên nhân khiến độ trễ của các mô hình bị co cụm trong khoảng 13.6ms - 14.9ms.
3. **Cơ chế Discard First Pass / Warmup**: Đề xuất chạy nháp và hủy bỏ kết quả lần đầu của Model 1 để nạp nóng bộ nhớ đệm (Hot RAM Cache) và ổn định xung nhịp CUDA GPU trước khi ghi nhận số liệu chính thức.
4. **Cô lập Tracker giữa các Sequences**: Bắt buộc giải phóng và tạo mới tracker khi chuyển giữa các chuỗi KITTI `0000`, `0001`, `0002` để triệt tiêu hiện tượng dồn tích ID và kéo theo vết bám ma.
5. **Đo đạc bóc tách Det Latency vs Track Latency thực tế**: Loại bỏ hoàn toàn công thức gán cứng viết tay, dùng `torch.cuda.synchronize()` để đo đạc trung thực trên phần cứng GPU T4.

## 3. Các bước tiếp theo
Tiến hành cập nhật mã nguồn Notebook thiết kế tại [THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md](file:///e:/KLTN-ADAS/reference/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_TRIET.md) theo 4 giải pháp kỹ thuật đã thống nhất trong tài liệu này.
