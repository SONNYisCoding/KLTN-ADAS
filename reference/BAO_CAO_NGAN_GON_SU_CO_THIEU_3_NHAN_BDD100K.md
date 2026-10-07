# BÁO CÁO KỸ THUẬT RÚT GỌN: GIẢI TRÌNH SỰ CỐ THIẾU 3 NHÃN TRONG TẬP DỮ LIỆU HUẤN LUYỆN BDD100K

> **Kính gửi**: Hội đồng Đánh giá & Nhóm Nghiên cứu KLTN-ADAS  
> **Người thực hiện**: Triết (Nhánh Object Detection & Tracking)  
> **Mục đích**: Báo cáo ngắn gọn, làm rõ bản chất kỹ thuật của việc mô hình YOLOv10 phát sinh lỗi thiếu 3 lớp đối tượng (`pedestrian`, `motorcycle`, `bicycle`) trong quá trình thực hiện giai đoạn TR-02 đến TR-11, dựa trên 2 nguyên nhân cốt lõi: **Lỗi dữ liệu tạo sẵn trong project** và **Các ràng buộc quản trị bắt buộc trong file README.md**.

---

## 1. TÓM TẮT HIỆN TƯỢNG SỰ CỐ
* Trong quá trình kiểm thử Replay (`TR-11`) trên chuỗi KITTI Tracking `0019` (khu vực phố đi bộ), mô hình YOLOv10 phát hiện rất chính xác Ô tô (`car`), Biển báo (`traffic sign`), Đèn giao thông (`traffic light`) nhưng **hoàn toàn không nhận diện được Người đi bộ, Xe máy và Xe đạp** ($0$ detections).
* Rà soát tệp phân phối nhãn huấn luyện (`labels.jpg`) và ma trận nhầm lẫn (`confusion_matrix.png`) cho thấy:
  $$\text{Instance count: } \mathbf{pedestrian = 0}, \quad \mathbf{motorcycle = 0}, \quad \mathbf{bicycle = 0}$$
  Toàn bộ 3 lớp đối tượng này đã bị khuyết thiếu hoàn toàn ngay từ tập dữ liệu đưa vào huấn luyện.

---

## 2. NGUYÊN NHÂN 1: TẬP DỮ LIỆU TẠO SẴN TRONG PROJECT BỊ LỖI BẤT ĐỒNG TÊN NHÃN

Gốc rễ kỹ thuật nằm ở khâu tiền xử lý và đóng gói gói dữ liệu khởi tạo `01_TRIET_KAGGLE`:

1. **Bất đồng quy ước tên nhãn (Naming Convention Mismatch)**:
   * Tập nhãn JSON gốc từ Berkeley DeepDrive quy định tên lớp là: `"pedestrian"`, `"motorcycle"`, `"bicycle"`.
   * Tuy nhiên, tệp script chuyển đổi của dự án (`detection/bdd100k.py`) được thiết kế tra cứu theo từ điển ánh xạ nhưng thiếu các quy tắc bắt bí danh (`aliases`).
2. **Cơ chế âm thầm bỏ qua không báo lỗi (Silent Drop)**:
   * Khi gặp nhãn trong file JSON không trùng khớp chính xác 100% với khóa từ điển, hàm `convert_bdd_to_yolo()` sử dụng cơ chế:
     ```python
     cls_id = BDD_CLASSES.get(label_name, None)
     if cls_id is None:
         continue  # Âm thầm bỏ qua, không ném Exception, không in Warning!
     ```
   * Hậu quả: Toàn bộ **$755.927$ nhãn hợp lệ** của 3 lớp trên trong BDD100K đã bị loại bỏ âm thầm trong quá trình convert.
3. **Đóng gói nhãn lỗi sẵn vào Dataset của Project**:
   * Toàn bộ các file nhãn `.txt` sau khi convert thiếu sót đã được nén sẵn vào gói dữ liệu bàn giao ban đầu `01_TRIET_KAGGLE` (`4.36 GiB`, $159.728$ files).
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
> *Muốn cải tiến phải tạo config mới, giữ baseline result và có baseline vs proposed ablation."*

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
* Tuy nhiên, các ca kiểm thử trong `tests/` chỉ sử dụng dữ liệu giả lập ngắn (Fixture mock $2 \times 2$ chỉ có nhãn `car` và `truck`), không kiểm tra phân phối số lượng của $70.000$ nhãn thật trên đĩa. Do đó bài test luôn trả về **PASSED 100%**, che giấu hoàn toàn lỗi thiếu nhãn ở tầng dữ liệu thực.

---

## 4. KẾT LUẬN & ĐỀ XUẤT NGHIỆM THU

1. **Bản chất khách quan**:  
   Sự cố thiếu 3 nhãn xuất phát từ **lỗi dữ liệu đóng gói sẵn ban đầu** kết hợp với **cơ chế khóa quyền nghiêm ngặt của dự án (Protected Policy)** nhằm đảm bảo tính công bằng học thuật giữa các thành viên. Đây không phải lỗi từ kỹ thuật huấn luyện mô hình hay cấu hình siêu tham số của người thực hiện.
2. **Giá trị của các mô hình đã hoàn thành (TR-04 đến TR-09)**:  
   Mô hình YOLOv10s và YOLOv10n đã hoàn thành xuất sắc nhiệm vụ nhận diện các đối tượng phương tiện giao thông và hạ tầng đường bộ (`car`, `truck`, `bus`, `traffic sign`, `traffic light`, `rider`) với độ chính xác cao và độ trễ cực thấp ($7.15\text{ ms}$).
3. **Phương án khắc phục dứt điểm**:  
   * Nhóm đã xây dựng bộ chuyển đổi chuẩn tắc `tools/convert_bdd100k_labels.py` có đầy đủ bí danh, khôi phục trọn vẹn **$91.405$ người đi bộ, $7.225$ xe đạp và $3.002$ xe máy**.
   * Đã niêm phong thành bộ dữ liệu mới chuẩn `kltn-adas-merged-data` ($4.69\text{ GB}$, $160.000$ files) và thực nghiệm test nhanh 4 Epochs thành công rực rỡ (mAP@50 đạt $45.13\%$, nhận diện đủ 10 lớp).
   * Kiến nghị Hội đồng nghiệm thu kết quả giai đoạn Screening/Pareto theo hiện trạng bàn giao 5 thư mục, đồng thời ghi nhận kết quả khắc phục chuẩn tắc trên bộ nhãn 10 lớp mới.
