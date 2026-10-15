# TÓM TẮT ĐỀ CƯƠNG & PHƯƠNG PHÁP NGHIÊN CỨU ADAS

**Đề tài:** Real-time Vision-Based Lane Detection, Object Detection, and Collision Warning System for Driver Assistance

---

### 1. Lưu đồ kiến trúc & Mục tiêu Latency (Real-time ≥ 25 – 30 FPS)

```text
[ Object Detection & Tracking ] ──> [ Lane Detection ] ──> [ Distance Estimation ] ──> [ Collision Warning (TTC) ]
        ~12 – 15 ms                     ~5 – 8 ms                 ~12 – 15 ms                    ~1 – 2 ms
──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
===> TỔNG LATENCY TOÀN HỆ THỐNG: ≤ 33 – 40 ms (Đạt chuẩn Real-time ≥ 25 – 30 FPS)
```

**Nhiệm vụ chính từng phân hệ:**
- **Object Detection & Tracking:**
  - Ưu tiên kiến trúc NMS-free (loại bỏ NMS) để giảm Latency và tránh nghẽn cổ chai khi gặp cảnh đông đúc.
  - Huấn luyện/pretrain trên tập BDD100K để bao quát đa dạng tình huống giao thông thực tế.
  - So sánh, chọn model tối ưu nhất với ưu tiên hàng đầu là chỉ số Latency.
- **Lane Detection:**
  - Không pretraining từ đầu; chỉ khảo sát và chọn baseline SOTA có sẵn phù hợp nhất, ưu tiên Latency.
  - Chạy thực nghiệm kiểm tra thông số trên chuỗi video dựa trên kết quả đầu ra của Object Detection & Tracking.
- **Vision-based Distance Estimation & TTC:**
  - Không pretraining từ đầu; chỉ khảo sát chọn baseline SOTA có sẵn phù hợp nhất, ưu tiên Latency.
  - Chạy thực nghiệm kiểm tra thông số dựa trên đối tượng/tracklet đầu ra của Object Detection & Tracking.
- **ADAS Integration (Object Detection & Tracking + Lane Detection + Distance Estimation & TTC):**
  - Tích hợp các kết quả nghiên cứu của từng phân hệ độc lập thành một hệ thống ADAS thời gian thực dùng camera đơn hướng về phía trước.
  - Xây dựng sản phẩm demo hoàn chỉnh.

---

### 2. Tổng quan các công bố khoa học uy tín hiện tại
- Các nghiên cứu uy tín hiện chỉ công bố kết quả cho **từng phân hệ độc lập** hoặc **kết hợp tối đa 2 phân hệ** (như Detection + Lane, hoặc Detection + Depth).
- **Chưa có công bố** về một hệ thống hoàn chỉnh tích hợp cả 3 phân hệ chạy thời gian thực trên camera đơn.

---

### 3. Phương án đối chứng (Chiến lược 2 giai đoạn)
- **Phương án lựa chọn:**
  - Dùng baseline độc lập của từng phân hệ để đối chứng từng phần.
  - Dùng các công trình kết hợp 2 phân hệ làm mốc đối chứng cho toàn bộ hệ thống tích hợp 3 phân hệ.
- **2 giai đoạn thực hiện:**
  - **Giai đoạn 1:** So sánh các chỉ số công bố trên paper uy tín để chọn ra baseline tiềm năng nhất cho từng phần.
  - **Giai đoạn 2:** Chạy thực nghiệm tự đo đạc trên cùng phần cứng/dữ liệu để kiểm chứng lại kết quả lựa chọn của Giai đoạn 1.
