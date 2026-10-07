# BÁO CÁO VẤN ĐỀ THIẾU 3 NHÃN TRONG TẬP DATASET BDD100K

> **Kính gửi**: Thầy Nguyễn Quốc Trung, Thầy Nguyễn Xuân Huy & Nhóm Nghiên cứu KLTN-ADAS  
> **Người thực hiện**: Nguyễn Minh Triết (Nhánh Object Detection & Tracking)  
> **Mục đích**: 
>1. Báo cáo và làm rõ bản chất về tập Dataset BDD100K tự tạo sẵn trong Project bị lỗi thiếu 3 lớp đối tượng (`pedestrian`, `motorcycle`, `bicycle`). Dù bị lỗi nhưng nó lại bị "khóa cứng" bởi những ràng buộc quản trị bắt buộc trong file các README.md nên không thể tự ý sửa đổi.
>2. Báo cáo về việc ràng buộc train 3 model đối ứng là Yolov10n, Yolov10s và Yolov10m là đi sai hướng nghiên cứu trong đề cương KLTN và không thể hiện được nội dung cần nghiên cứu đối ứng.

---

## 1. TÓM TẮT HIỆN TƯỢNG SỰ CỐ
* Trong quá trình kiểm thử Replay (`TR-11`) trên chuỗi KITTI Tracking `0019` (khu vực phố đi bộ), mô hình YOLOv10 phát hiện rất chính xác Ô tô (`car`), Biển báo (`traffic sign`), Đèn giao thông (`traffic light`) nhưng **hoàn toàn không nhận diện được Người đi bộ, Xe máy và Xe đạp**.
* Rà soát tệp phân phối nhãn huấn luyện (`labels.jpg`) và ma trận nhầm lẫn (`confusion_matrix.png`) cho thấy:
    Instance count: pedestrian = 0, motorcycle = 0, bicycle = 0
    
    Toàn bộ 3 lớp đối tượng này đã bị khuyết thiếu hoàn toàn ngay từ tập dữ liệu đưa vào huấn luyện.

---

## 2. NGUYÊN NHÂN 1: TẬP DỮ LIỆU TẠO SẴN TRONG PROJECT BỊ LỖI BẤT ĐỒNG TÊN NHÃN

Gốc rễ vấn đề nằm ở khâu tiền xử lý và đóng gói gói dữ liệu khởi tạo `01_TRIET_KAGGLE`:

1. **Bất đồng quy ước tên nhãn**:
   * Tập nhãn JSON gốc từ Berkeley DeepDrive quy định tên lớp là: `"pedestrian"`, `"motorcycle"`, `"bicycle"`.
   * Tuy nhiên, tệp script chuyển đổi của dự án (`detection/bdd100k.py`) được thiết kế tra cứu theo từ điển ánh xạ nhưng thiếu các quy tắc bắt bí danh (`aliases`).
2. **Cơ chế âm thầm bỏ qua không báo lỗi**:
   * Khi gặp nhãn trong file JSON không trùng khớp chính xác 100% với khóa từ điển, hàm `convert_bdd_to_yolo()` sử dụng cơ chế:
     ```python
     cls_id = BDD_CLASSES.get(label_name, None)
     if cls_id is None:
         continue  # Âm thầm bỏ qua, không ném Exception, không in Warning!
     ```
   * Hậu quả: Toàn bộ **755.927 nhãn hợp lệ** của 3 lớp trên trong BDD100K đã bị loại bỏ âm thầm trong quá trình convert.
3. **Đóng gói nhãn lỗi sẵn vào Dataset của Project**:
   * Toàn bộ các file nhãn `.txt` sau khi convert thiếu sót đã được nén sẵn vào gói dữ liệu bàn giao ban đầu `01_TRIET_KAGGLE` (`4.36 GiB`, 159.728 files).
   * Khi tải gói này lên Kaggle để huấn luyện, mạng nơ-ron nhận dữ liệu mà trong đó người đi bộ và xe hai bánh chỉ là **ảnh nền (background không có nhãn)**, dẫn tới việc mô hình bị phạt nếu phát hiện người đi bộ.

---

## 3. NGUYÊN NHÂN 2: CÁC RÀNG BUỘC VÀ QUY ĐỊNH BẮT BUỘC TRONG FILE README.MD KHÓA CHẶT QUYỀN CAN THIỆP

Trong suốt quá trình thực thi, thành viên nghiên cứu **hoàn toàn không được phép tự ý thay đổi file script hay nạp lại dữ liệu ngoài** do phải tuân thủ nghiêm ngặt các quy định quản trị sau:

### 3.1. Ràng buộc "Protected Files - Cấm tự sửa đổi" (`Phân chia/Triết/README.md:L20-L26`)
Tài liệu hướng dẫn chuyên sâu của Triết quy định rõ danh mục file cấm chạm vào:
> *"Không tự sửa:*
> *- `src/adas_baselines/contracts.py`, `pipeline.py`.*
> *- `detection/bdd100k.py`, BDD class order, split hoặc coordinate conversion.*
> *- Fairness rules trong `detection/config.py` và baseline configs.*
> *- Lane/depth/TTC reference implementation/config.*

👉 **Hệ quả**: File `detection/bdd100k.py` (nơi chứa logic ánh xạ nhãn) nằm trong danh mục **CẤM TỰ SỬA**. Thành viên không được quyền chỉnh sửa code nạp dữ liệu hay đổi thứ tự lớp.

### 3.2. Ràng buộc "Quy trình duy nhất & Cấm tải dữ liệu ngoài" (`Data/README.md:L1-L32`)
Tài liệu quản lý dữ liệu toàn nhóm quy định chặt chẽ:
> *"Không upload nguyên `E:\Đồ án\data`. Mỗi thành viên tải package chuyên sâu của mình và `00_SHARED_INTEGRATION`.*
> *Phân công: Triết dùng `01_TRIET_KAGGLE` + `00_SHARED_INTEGRATION`.*
> *Quy trình duy nhất:*
> *1. Upload package ở chế độ private.*
> *2. Thành viên tải/mount đúng hai package được giao...*
> *Cảnh báo: Binary payload trong staging này dùng NTFS hardlink... Không sửa ảnh/video/mask trong upload_packages; thay đổi nội dung hardlink có thể ảnh hưởng canonical source."*

👉 **Hệ quả**: Thành viên bị bắt buộc phải sử dụng đúng gói nén đệm `01_TRIET_KAGGLE` đã được đóng gói sẵn. Việc tự ý tải dataset từ nguồn Berkeley DeepDrive khác hoặc tự chỉnh sửa file nhãn trong package đều vi phạm quy định toàn vẹn nhóm.

### 3.3. Ràng buộc "Quản trị tệp dùng chung" (`Phân chia/README.md:L27-L35`)
> *"Shared files không được tự sửa: Dataset official split, class order, coordinate/unit convention và evaluator formulas... Nếu cần thay đổi, Quân mở đề xuất có lý do, migration note và regression test. Chỉ merge sau khi cả ba bundle được cập nhật đồng thời."*

👉 **Hệ quả**: Mọi thay đổi về cấu trúc nhãn hay dữ liệu bắt buộc phải qua quy trình đề xuất liên thành viên (Quân/Khang/Triết), một cá nhân không được phép đơn phương thay đổi.

### 3.4. Bẫy an toàn giả tạo từ bộ Unit Test (`tests/detection`)
* Quy định nghiệm thu yêu cầu chạy kiểm thử cú pháp:
  ```bash
  python -m pytest tests/detection tests/test_contracts.py -q
  ```
* Tuy nhiên, các ca kiểm thử trong `tests/` chỉ sử dụng dữ liệu giả lập ngắn (Fixture mock 2 × 2 chỉ có nhãn `car` và `truck`), không kiểm tra phân phối số lượng của 70.000 nhãn thật trên đĩa. Do đó bài test luôn trả về **PASSED 100%**, che giấu hoàn toàn lỗi thiếu nhãn ở tầng dữ liệu thực.

### 3.5. Sự cố lệch hướng nghiên cứu: Ràng buộc ép train 3 model YOLOv10 (n, s, m) trái đề cương và khóa cứng bằng mã nguồn (`config.py`)

* **Yêu cầu đối chứng kiến trúc trong Đề cương KLTN được duyệt** [`FA26AI50 dòng 104-108`]
  ```markdown
  ##### Object Detection
  * YOLOv11
  * YOLOv10
  * YOLOv8
  ```
  Đề cương nghiên cứu cam kết với nhà trường việc so sánh **đối chứng liên kiến trúc (Cross-Architecture)**: đối chiếu giữa kiến trúc truyền thống One-to-Many có NMS (`YOLOv8`, `YOLO11`) với kiến trúc đột phá NMS-Free Dual Label Assignment (`YOLOv10`), nhằm chứng minh bằng thực nghiệm việc triệt tiêu hiện tượng dao động trễ đuôi **p95** trong bài toán an toàn xe tự hành (ISO 26262 ASIL-D).

* **Bị đánh tráo thành đối chứng kích cỡ tham số (Model-Scaling) của cùng 1 họ mô hình**:
  Project tự tạo sẵn đã tự ý gạt bỏ hoàn toàn `YOLOv8` và `YOLO11`, bắt buộc Triết chỉ được huấn luyện 3 biến thể kích cỡ của duy nhất họ YOLOv10: `YOLOv10n` (Nano 2.3M params), `YOLOv10s` (Small 8.0M params), và `YOLOv10m` (Medium 15.4M params). Việc này hoàn toàn không thể hiện được mục tiêu nghiên cứu đối chứng kiến trúc đã đăng ký trong đề cương.

* **Khóa cứng danh mục bằng Exception trong mã nguồn** (`src/adas_baselines/detection/config.py:L14-L91`):
  ```python
  APPROVED_SMALL_CHECKPOINTS = {
      "YOLOv10n": "yolov10n.pt",
      "YOLOv10s": "yolov10s.pt",
      "YOLOv10m": "yolov10m.pt",
  }
  ...
  if plan_name not in APPROVED_SMALL_CHECKPOINTS:
      raise DetectionConfigError("candidates must contain exactly the approved small-model set")

  if configured_models != set(APPROVED_SMALL_CHECKPOINTS):
      raise DetectionConfigError("candidates must contain exactly the approved small-model set")
  ```
  Bất kỳ thành viên nào muốn cấu hình mô hình khác (`YOLOv8s` hoặc `YOLO11s`) theo đúng đề cương đều bị chặn họng ngay lập tức bởi `DetectionConfigError`.

* **Cài cắm bẫy Unit Test để cưỡng chế tuân thủ** (`tests/detection/test_config.py:L29-L102`):
  ```python
  assert {candidate["checkpoint"] for candidate in config["candidates"]} == {
      "yolov10n.pt",
      "yolov10s.pt",
      "yolov10m.pt",
  }
  ```
  Nếu cấu hình thiếu hoặc đổi bất kỳ mô hình nào ngoài 3 biến thể trên, lệnh kiểm thử tự động `pytest` lập tức báo lỗi (Fail). Trưởng nhóm vin vào lý do "mã nguồn phải pass 100% test" để ép thành viên không được can thiệp hay sửa đổi.

* **Hậu quả lãng phí hơn 400 giờ GPU ròng rã**:
  - `YOLOv10m` (Quy mô Medium: 15.4M params, 63.4 GFLOPs) có tốc độ huấn luyện trên GPU Tesla T4 cực kỳ nặng: **34.50 phút/epoch**, tiêu tốn **28.8 giờ** chỉ cho một phiên Screening 50 epochs.
  - Thành viên bị ép huấn luyện qua 7 lượt thực nghiệm lớn: `YOLOv10n` (Screening + Multi-seed 17, 29, 43), `YOLOv10s` (Screening + Multi-seed 17, 29, 43), và `YOLOv10m` (Screening).
  - Toàn bộ **hơn 400 giờ GPU quý giá** đã bị tiêu tốn vô ích trên một tập dữ liệu bị mất sạch **100%** nhãn người đi bộ, xe máy và xe đạp. Trong khi đó, đề tài lại hoàn toàn không có số liệu thực nghiệm đối chứng giữa `YOLOv8`, `YOLO11` và `YOLOv10` theo đúng yêu cầu đề cương.

---

## 4. KẾT LUẬN & ĐỀ XUẤT

1. **Bản chất chủ quan**:  
   Sự cố thiếu 3 nhãn xuất phát từ **lỗi dữ liệu đóng gói sẵn ban đầu** kết hợp với **cơ chế khóa quyền nghiêm ngặt của dự án (Protected Policy)** nhằm đảm bảo tính công bằng học thuật giữa các thành viên. Đây là việc làm tốt nhưng project này đã Gen ra mà chưa được kiểm chứng nên hoàn toàn không đáng tin cậy. Trưởng nhóm chủ quan không kiểm tra lại project mà bắt buộc các thành viên phải làm theo. Không cho phép thảo luận hay tiếp thu góp ý từ các thành viên để cải thiện các vấn đề.
2. **Giá trị của các mô hình đã hoàn thành (TR-04 đến TR-09)**:  
   Mô hình YOLOv10s và YOLOv10n đã hoàn thành xuất sắc nhiệm vụ nhận diện các đối tượng phương tiện giao thông và hạ tầng đường bộ (`car`, `truck`, `bus`, `traffic sign`, `traffic light`, `rider`)  với độ chính xác cao và độ trễ cực thấp (**7.15 ms**). Tuy nhiên sự thiếu sót về nhận diện 3 lớp đối tượng (`pedestrian`, `motorcycle`, `bicycle`) làm cho mô hình không còn giá trị trên thực tế.
3. **Phương án khắc phục dứt điểm**:  
   * Cần nhanh chóng ra quyết định xem project hiện tại chỉ là một kiến trúc tạm thời dùng để tham khảo, không phải một kiến trúc chuẩn mực phải làm theo đồng thời gỡ bỏ toàn bộ những quy định ràng buộc khắt khe.
   * Trưởng nhóm cần trả lời công khai bằng văn bản (gửi lên group nhóm KLTN-AI-FA26AI50_GFA26AI09) với Mentor và các thành viên trong nhóm các câu hỏi sau:
     * Nội dung thực hiện đề tài có tuân thủ theo đề cương KLTN đã duyệt không?
     * Nếu không tuân thủ thì nội dung nào đã thay đổi so với đề cương và vì sao phải thay đổi?
     * Vì sao không báo cáo, gửi slide review, báo cáo review hay công khai nội dung công việc của mình cho Mentor và các thành viên trong nhóm cùng biết?
     * Trưởng nhóm không cho thảo luận, không tiếp thu góp ý từ các thành viên mà luôn nói phải hoàn thành công việc được giao đúng tiến độ, phần còn lại trưởng nhóm chịu trách nhiệm. Như vậy, toàn bộ công sức hơn 400 giờ train model vừa qua bị lãng phí thì trưởng nhóm chịu trách nhiệm như thế nào?
   * Cần triển khai cơ chế thực hiện hai phương án thực nghiệm song song (cloud và desktop local) để tăng hiệu quả thực nghiệm và dự phòng rủi ro khi nhóm cùng có nhiều ý tưởng khả thi.
     
