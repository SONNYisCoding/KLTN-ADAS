# Ý NGHĨA KHOA HỌC & KIẾN TRÚC THỰC NGHIỆM: PIPELINE ĐỘC LẬP (VỚI FROZEN REFERENCE STACK) SO VỚI MASTER PIPELINE TÍCH HỢP

> **Dự án**: Hệ thống hỗ trợ lái xe thời gian thực dựa trên thị giác máy tính: nhận diện làn đường, vật cản và cảnh báo va chạm (FA26AI50 / FA26AI71).  
> **Phạm vi phân tích**: Cấu trúc phân công chuyên môn trong [`Phân chia/`](file:///e:/KLTN-ADAS/Phân%20chia) (`Triết`, `Quân`, `Khang`), đề cương [`FA26AI50_...md`](file:///e:/KLTN-ADAS/FA26AI50_Real-time%20Vision-Based%20Lane%20Detection,%20Object%20Detection,%20and%20Collision%20Warning%20System%20for%20Driver%20Assistance_Huynx23_trungnq46.md) và slide bảo vệ [`Review 1`](file:///e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html).  
> **Ngày lập tài liệu**: 01/10/2026.

---

## 1. ĐẶT VẤN ĐỀ

Trong quá trình triển khai đồ án, một câu hỏi quan trọng về mặt phương pháp luận thường được đặt ra:  
> *"Nếu Triết không cần đến phần của Quân và Khang, hoặc ngược lại, mà mỗi người khi hoàn thành mô hình của mình (Object Detection & Tracking, Lane Detection, Depth & TTC) rồi chạy test pipeline độc lập như chỉ định trong `Phân chia/` thì kết quả và mục tiêu có ý nghĩa gì không? Tại sao không đợi làm xong hết cả 3 rồi mới chạy chung một lần?"*

Câu trả lời khẳng định từ góc độ kỹ thuật phần mềm và nghiên cứu khoa học:  
**Việc mỗi người chạy test pipeline độc lập không những CÓ Ý NGHĨA RẤT LỚN, mà đây chính là THIẾT KẾ KIẾN TRÚC THỰC NGHIỆM BẮT BUỘC (Scientific Best Practice) của toàn bộ đồ án này.**

---

## 2. BẢN CHẤT KIẾN TRÚC "FROZEN REFERENCE STACK" TRONG `Phân chia/`

Nếu rà soát tỉ mỉ từng dòng quy định trong cả 3 tệp hướng dẫn gốc tại thư mục `Phân chia/`:

1. **Nhánh của Triết ([`Phân chia/Triết/README.md`](file:///e:/KLTN-ADAS/Phân%20chia/Triết/README.md#L3))**:
   > *"Triết chạy toàn bộ pipeline nhưng chỉ train/tuning YOLOv10 và ByteTrack. Lane, depth và TTC dùng **frozen reference stack**."*
2. **Nhánh của Quân ([`Phân chia/Quân/README.md`](file:///e:/KLTN-ADAS/Phân%20chia/Quân/README.md#L3))**:
   > *"Quân chạy toàn bộ pipeline, nghiên cứu sâu lane... Detection, tracking và depth dùng **frozen reference stack** trong lane experiments."*
3. **Nhánh của Khang ([`Phân chia/Khang/README.md`](file:///e:/KLTN-ADAS/Phân%20chia/Khang/README.md#L3))**:
   > *"Khang chạy toàn bộ pipeline, nhưng nghiên cứu sâu depth error... Lane/detection/tracking dùng **frozen reference stack**."*

### Bảng Định Nghĩa Cọc Tiêu Đối Chuẩn Cố Định (Frozen Reference Stack):
Để đảm bảo tính nhất quán giữa 3 thành viên, hệ thống đã "đóng băng" (freeze) một cấu hình tham chiếu cố định:
- **Lane Reference**: Checkpoint chuẩn `UFLD-R18` đã kiểm định.
- **Detection & Tracking Reference**: Checkpoint `YOLOv10s` kết hợp thuật toán liên kết `ByteTrack`.
- **Depth Reference**: Checkpoint `Depth Anything V2 Metric Small`.
- **TTC Reference**: Thuật toán hồi quy tuyến tính theo cửa sổ thời gian (`windowed linear regression` / `robust temporal config`).
- **Nền Tảng Dữ Liệu Thực Nghiệm Chung**: Gói dữ liệu [`00_SHARED_INTEGRATION`](file:///e:/KLTN-ADAS/reference/CAU_TRUC_VA_MA_NGUON_GOI_00_SHARED_INTEGRATION.md) (5.32 GiB, 18 sequences, 6.551 frames liên tục kèm ma trận camera $P_2$ và nhãn ground-truth 3D LiDAR `label_02`).

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        CƠ CHẾ PIPELINE ĐỘC LẬP TRÊN DỮ LIỆU CHUNG                      │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ • Pipeline của Triết = [ YOLOv10s (Custom) ] + [ Ref Lane ] + [ Ref Depth & TTC ]      │
│   -> Chạy trên 18 sequences, đối chiếu nhãn 3D label_02 đo HOTA, MOTA, IDF1 thật.      │
│ • Pipeline của Quân  = [ Ref Detection ] + [ UFLDv2 B-Spline (Custom) ] + [ Ref Depth]│
│   -> Chạy trên 18 sequences video thật, kiểm nghiệm B-Spline khử rung giật và LDW.    │
│ • Pipeline của Khang = [ Ref Detection ] + [ Ref Lane ] + [ Depth & TTC (Custom) ]    │
│   -> Chạy trên 18 sequences, kiểm nghiệm 4 phương pháp TTC đối chứng chùm tia LiDAR 3D.│
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. BA TRỤ CỘT KHOA HỌC CỦA VIỆC CHẠY PIPELINE ĐỘC LẬP

```mermaid
graph TD
    P_IND["KIẾN TRÚC TEST PIPELINE ĐỘC LẬP (VỚI REFERENCE STACK)"] --> C1["Trụ cột 1: Cô lập Biến số Nghiên cứu<br>(Controlled Experiment / Isolation of Variables)"]
    P_IND --> C2["Trụ cột 2: Triệt tiêu Điểm nghẽn Dự án<br>(Zero-Blocking Parallel Engineering)"]
    P_IND --> C3["Trụ cột 3: Đo đạc Lan truyền Sai số<br>(Error Propagation & Failure Taxonomy)"]

    C1 --> R1["Khẳng định 100% cải tiến là do mô hình của mình mang lại, không bị nhiễu"]
    C2 --> R2["3 thành viên làm việc song song từ ngày 1, không ai phải ngồi chờ ai"]
    C3 --> R3["Hiểu rõ module mình bị lỗi thì toàn bộ ADAS phản ứng ra sao"]
```

### Trụ Cột 1: Phương pháp nghiên cứu khoa học cô lập biến số (Isolation of Variables)
- **Quy tắc vàng trong nghiên cứu AI/ADAS**: Muốn chứng minh một giải pháp cải tiến $A$ có hiệu quả hay không, nhà nghiên cứu **bắt buộc phải cố định toàn bộ các biến số còn lại** ($B$ và $C$).
- **Ví dụ điển hình của Khang (Depth & TTC)**:
  - Khang cần trả lời câu hỏi: *"Liệu thuật toán TTC của Khang có giúp giảm thiểu tỷ lệ cảnh báo va chạm giả (False Alarm Rate) hay không?"*
  - **Nếu Triết liên tục thay đổi model detector**: Hôm nay Triết dùng YOLOv10n, ngày mai đổi sang YOLOv10s, lúc conf = 0.25, lúc conf = 0.5 $\rightarrow$ Khang sẽ **không thể nào kết luận được** cảnh báo sai là do Depth của Khang đo khoảng cách lệch, hay do detector của Triết nhận diện nhầm cột đèn thành người đi bộ!
  - **Nhờ có Frozen Detection Reference**: Khang có một môi trường chuẩn mực 100% để khẳng định: *Mọi sự cải thiện về chỉ số rủi ro hay số ca cảnh báo đúng đều là nhờ thuật toán của Khang*.
- **Tương tự với Quân (Lane)**: Quân đánh giá thuật toán làm mịn **B-Spline** và cảnh báo lệch làn **LDW** trên một nền tảng nhận diện vật thể và độ sâu đã được đóng băng hoàn toàn.

### Trụ Cột 2: Triệt tiêu điểm nghẽn tiến độ dự án (Zero-Blocking Parallel Engineering)
Trong quản trị dự án phần mềm đa nhiệm:
- Nếu thiết kế theo kiểu phụ thuộc nối tiếp (Waterfall dependency):
  - Khang không thể test cảnh báo va chạm suốt 3 tuần đầu vì phải ngồi chờ Triết train xong YOLOv10 trên BDD100K để lấy Bounding Box.
  - Triết không thể kiểm tra xem detector của mình có làm nghẽn pipeline thời gian thực hay không vì chưa có module làn đường của Quân.
  - Quân không thể kiểm thử cỗ máy `IntegratedPipeline` vì không có ai cấp dữ liệu đầu vào.
  $\rightarrow$ **Hệ thống sẽ rơi vào trạng thái bế tắc (Deadlock) và chậm tiến độ nghiêm trọng.**
- Nhờ có **Frozen Reference Stack**: Cả 3 thành viên có thể **bắt tay vào lập trình, chạy thử nghiệm và kiểm chứng pipeline của mình ngay từ ngày đầu tiên** mà không hề bị cản trở bởi tiến độ của nhau.

### Trụ Cột 3: Đo đạc sự lan truyền sai số (Error Propagation Analysis)
- Đề tài tốt nghiệp không chỉ yêu cầu báo cáo kết quả tốt, mà Hội đồng chấm thi đặc biệt quan tâm đến: *"Khi một thành phần bị lỗi (Failure Case), hệ thống ADAS sẽ phản ứng như thế nào?"*
- Khi chạy pipeline độc lập:
  - Khang khảo sát được: Khi Depth bị ước lượng non/già 1 mét thì $TTC$ bị sai bao nhiêu giây?
  - Quân khảo sát được: Khi vạch kẻ đường bị đứt đoạn hoặc chói sáng thì tâm hành lang làn (Ego-path) bị lệch bao nhiêu cm?
  - Triết khảo sát được: Khi vật thể bị che khuất một phần (occlusion) thì ByteTrack có giữ được ID hay không?
- Từng thành viên sẽ lập ra được một **Failure Taxonomy (Thư viện phân loại lỗi)** độc lập, tạo nên chiều sâu học thuật vượt trội cho cuốn báo cáo luận văn.

---

## 4. Ý NGHĨA KẾT QUẢ ĐẠT ĐƯỢC CỦA TỪNG THÀNH VIÊN KHI CHẠY ĐỘC LẬP

Khi mỗi người chạy pipeline độc lập của mình trên Kaggle/máy trạm, họ thu được các kết quả mang giá trị khoa học rất rõ ràng để đưa vào Luận văn tốt nghiệp:

| Thành viên | Khi chạy Pipeline độc lập với Reference Stack | Bằng chứng thực nghiệm thu được | Ý nghĩa đóng góp khoa học trong Luận văn |
| :--- | :--- | :--- | :--- |
| **Triết** | Chạy mô hình YOLOv10 (n/s/m) của mình ghép với Reference Lane + Reference Depth trên 18 sequences của `00_SHARED_INTEGRATION`. | • Bảng so sánh Pareto của Detector: mAP50, mAP50-95, FPS, VRAM giữa các kích thước YOLO.<br>• Bảng chỉ số tracking thật đối chiếu nhãn `label_02`: **HOTA, MOTA, IDF1, ID switches**.<br>• Đo đạc độ trễ khi có và không có NMS. | **Trả lời Câu hỏi Nghiên cứu 1 (RQ1)**: Xác lập điểm cân bằng tối ưu (Sweet spot) giữa độ chính xác và tốc độ suy luận thời gian thực cho phát hiện & bám vết vật thể. |
| **Quân** | Chạy mô hình UFLDv2 + B-Spline của mình ghép với Reference Detection + Reference Depth trên video xe chạy thật của `00_SHARED_INTEGRATION`. | • Bảng F1-score trên 9 kịch bản CULane.<br>• Đồ thị chứng minh thuật toán B-Spline giúp triệt tiêu hiện tượng rung giật vạch làn liên khung hình (temporal jitter).<br>• Tỷ lệ kích hoạt cảnh báo lệch làn LDW theo chuẩn ISO 17361 trên video đường phố thực tế. | **Trả lời Câu hỏi Nghiên cứu 2 (RQ2)**: Định vị hành lang làn đường của xe mình (Ego-path) và cảnh báo chệch làn an toàn với độ trễ siêu thấp ($> 120$ FPS). |
| **Khang** | Chạy 3 Depth models x 4 TTC methods ghép với Reference Detection + Reference Lane trên 18 sequences chuỗi thời gian của `00_SHARED_INTEGRATION`. | • Bảng sai số độ sâu metric ($AbsRel < 0.12$, $RMSE$, $\delta_1$).<br>• Bảng ma trận so sánh 12 tổ hợp Depth-TTC so sánh đối chứng chùm tia LiDAR 3D.<br>• Độ chính xác cảnh báo va chạm FCW (Precision/Recall, Failsafe rate, Lead-time cảnh báo). | **Trả lời Câu hỏi Nghiên cứu 3 (RQ3)**: Chứng minh tính khả thi của việc dùng camera đơn (Monocular RGB) thay thế Radar/LiDAR đắt tiền để cảnh báo va chạm trước. |

---

## 5. MỐI QUAN HỆ GIỮA "PIPELINE ĐỘC LẬP" VÀ "MASTER PIPELINE CUỐI CÙNG"

Một hiểu lầm thường gặp là cho rằng: *"Nếu chạy độc lập đã đầy đủ như vậy rồi thì không cần ghép nối Master Pipeline nữa"*.  
Trên thực tế, đồ án tốt nghiệp được chia thành **2 giai đoạn mang sứ mệnh hoàn toàn khác nhau**:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        HAI GIAI ĐOẠN CỦA ĐỒ ÁN TỐT NGHIỆP                              │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ GIAI ĐOẠN 1: NGHIÊN CỨU & THỰC NGHIỆM CHUYÊN SÂU (Chạy 3 Pipeline Độc Lập)             │
│ • Triết = YOLOv10s (custom) + Ref Lane + Ref Depth                                    │
│ • Quân  = UFLDv2 (custom)   + Ref Detection + Ref Depth                                │
│ • Khang = Depth & TTC (custom) + Ref Detection + Ref Lane                              │
│ 🎯 Ý NGHĨA HỌC THUẬT:                                                                  │
│    - Phục vụ viết CHƯƠNG THỰC NGHIỆM & ABLATION STUDY trong Báo cáo Luận văn.          │
│    - Phục vụ CHẤM ĐIỂM CÁ NHÂN cho từng thành viên (Ai đóng góp gì, cải tiến ra sao?). │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ GIAI ĐOẠN 2: TÍCH HỢP HỆ THỐNG HOÀN CHỈNH (Master Pipeline & Desktop Demo)             │
│ • Master Pipeline = YOLOv10s (Triết) + UFLDv2 B-Spline (Quân) + Depth/TTC (Khang)      │
│ 🎯 Ý NGHĨA SẢN PHẨM:                                                                   │
│    - Phục vụ BÀN GIAO SẢN PHẨM PHẦN MỀM (Complete Software Prototype).                 │
│    - Phục vụ DEMO TRỰC TIẾP TRƯỚC HỘI ĐỒNG (Review 2, Review 3 và Lễ Bảo vệ).          │
│    - Phục vụ CHẤM ĐIỂM TOÀN DIỆN CHO CẢ NHÓM (Hệ thống có hoạt động đồng thời          │
│      thời gian thực trên cùng một GPU máy tính hay không?).                             │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

### So sánh đối chiếu trực tiếp giữa hai hình thức:

| Tiêu chí | Chạy 3 Pipeline Độc Lập (Giai đoạn 1) | Chạy Master Pipeline Hợp Nhất (Giai đoạn 2) |
| :--- | :--- | :--- |
| **Thành phần sử dụng** | 1 module custom của bản thân + 2 module reference có sẵn | Cả 3 module custom tốt nhất của 3 thành viên |
| **Mục đích chính** | Kiểm chứng giả thuyết khoa học, đo lường sai số biệt lập | Đánh giá tải trọng toàn hệ thống, kiểm thử thực tế |
| **Sản phẩm xuất ra** | Bảng số liệu, đồ thị Pareto, phân tích ablation trong báo cáo | Tệp `frames.jsonl` hợp nhất, ứng dụng Desktop Dashboard |
| **Người thực hiện** | Mỗi người tự chạy độc lập trên Kaggle của mình | Nhóm ghép nối chung (Quân làm Lead Integration) |
| **Tiêu chí chấm điểm** | **Chấm điểm cá nhân** từng sinh viên | **Chấm điểm sản phẩm nhóm** và tính ứng dụng thực tế |

---

## 6. KẾT LUẬN & ĐỊNH HƯỚNG TRIỂN KHAI

1. **Khẳng định tính đúng đắn**: Việc thiết kế để mỗi người chạy test pipeline độc lập trong `Phân chia/` là hoàn toàn đúng đắn, khoa học và là điều kiện bắt buộc để mỗi thành viên có đủ dữ liệu viết Luận văn tốt nghiệp của riêng mình.
2. **Lộ trình thực hiện chuẩn mực**:
   - **Bước 1**: Mỗi người tập trung hoàn thành và chạy thực nghiệm pipeline độc lập của mình trên Kaggle để chốt bảng số liệu cá nhân.
   - **Bước 2**: Đóng gói các file trọng số tốt nhất (`best.pt`, `ufldv2_r18.pth`, `depth_anything_v2_vits.pth`) chuyển giao cho Quân.
   - **Bước 3**: Ghép nối vào Master Pipeline thông qua `IntegratedPipeline` và xây dựng ứng dụng Desktop hoàn chỉnh để chuẩn bị nghiệm thu sản phẩm trước Hội đồng.
