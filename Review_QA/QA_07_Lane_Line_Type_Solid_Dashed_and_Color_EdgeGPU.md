# Q&A 07 — Khả Năng Phân Biệt Vạch Liền / Nét Đứt Và Màu Vàng / Trắng Trên Nền Tảng Edge-GPU (`KLTN-FA26AI50-ADAS`)

> **Ngữ cảnh tài liệu**: Tổng hợp câu hỏi phản biện mở rộng về tính năng nhận diện ngữ nghĩa vạch kẻ đường (kiểu vạch liền/đứt và màu vàng/trắng) trên nhánh **Edge-GPU (`Appendix F / KLTN-FA26AI50-ADAS`, `adas_app v1.0.0`, `NVIDIA Tesla T4 / Windows RTX / Jetson Orin Nano`)**, đối chiếu trung thực giữa hiện trạng `UFLDv2-R18` trên `CULane` và cơ sở công nghệ mở rộng trong ngân sách thời gian thực `<= 35.0 ms`.

---

## Câu Hỏi

> **"Trên cơ sở thông tin và dữ liệu thực nghiệm của project theo hướng Edge-GPU, khả năng phân biệt vạch phân cách làn đường là vạch liền hay vạch nét đứt, màu vàng hay màu trắng có làm được không? Nếu được thì dựa trên cơ sở công nghệ nào?"**

---

## Nội Dung Trả Lời Trung Thực & Có Chiều Sâu Kỹ Thuật

### 1. Hiện trạng hiện tại của nhánh Edge-GPU: **Chưa phân biệt trực tiếp được**

- Trong phiên bản hiện tại của nhánh Edge-GPU (`KLTN-FA26AI50-ADAS`, `adas_app v1.0.0`), phân hệ làn đường sử dụng **`UFLDv2 ResNet-18`** huấn luyện trên tập **`CULane`**.
- Tập `CULane` gốc chỉ cung cấp nhãn **tọa độ hình học của 4 biên làn (`{0, 1, 2, 3}`)** (neo hàng cho làn ego `L1, L2` và neo cột cho làn ngoài `{0, 3}`) kèm xác suất tồn tại (`exist`), hoàn toàn **không có nhãn kiểu vạch (liền/đứt) hay màu sắc (vàng/trắng)**.
- Do đó, đầu ra hiện tại của `UFLDv2-R18` chỉ phục vụ xác định vị trí hình học làn đường, tính độ lệch ngang `LDW` (tham chiếu ISO 17361) và kết hợp với mép vỉa hè ảo `VL2` — **chưa phân loại trực tiếp vạch liền/đứt hay vạch vàng/trắng**.

---

### 2. Khả năng mở rộng trên nền tảng Edge-GPU: **Hoàn toàn khả thi và giữ vững thời gian thực**

Trên nhánh Edge-GPU (`Kaggle NVIDIA Tesla T4`, `Windows RTX / DirectML`, `NVIDIA Jetson Orin Nano 8 GB`), bài toán này **hoàn toàn làm được** với chi phí tính toán rất nhỏ (`< 1.0 ms/khung`) vì hai lý do định lượng:

1. **Dư địa ngân sách thời gian thực và VRAM rất rộng**:
   - Pipeline `KLTN-FA26AI50-ADAS` hiện chạy trung bình **`25.98 ms` (`38.50 FPS`, `P95 = 29.52 ms`)** trên toàn bộ `8,008` khung hình `KITTI` — còn dư **`~9.0 ms/khung`** dưới trần `35.0 ms`.
   - Bộ nhớ đỉnh **`1,738.88 MB` (`~1.70 GB`)** — còn dư **`~310 MB`** dưới trần `2.0 GB VRAM`.
2. **Tận dụng trực tiếp 3 tài sản đã có sẵn trong pipeline `1 -> 3 -> 2 -> 4`**:
   - Đã có sẵn đường cong biên làn mượt từ **`UFLDv2-R18 + B-Spline + EMA`** (xác định chính xác dải pixel dọc biên `L1, L2`).
   - Đã có sẵn **mặt nạ vật thể động từ `YOLOv10s`** (loại trừ đoạn vạch bị xe khác che khuất để không nhận nhầm vạch liền thành vạch nét đứt).
   - Đã có sẵn **bản đồ độ sâu mét dày từ `Depth Anything V2 Metric ViT-S` + `Auto-FOE`** (ánh xạ được dải vạch sang đơn vị **mét vật lý** thay vì pixel bị méo phối cảnh).

---

### 3. Cơ sở công nghệ để triển khai (2 tầng kỹ thuật bổ trợ nhau)

#### 3.1. Tầng 1 — Học sâu nhẹ theo dải biên làn (`Lane-Strip Tiny CNN` — độ chính xác cao nhất, khuyến nghị)
- **Trích xuất dải ảnh dọc vạch (Boundary Strip Sampling)**: Dựa trên tọa độ `(x_i, y_i)` của hai biên `L1, L2` từ `UFLDv2-R18`, cắt lấy một dải ảnh hẹp chạy dọc theo vạch (ví dụ `16–32 px × 101` hàng dọc từ gần đến xa — tương tự nguyên lý bộ phân loại `C16` `0.37M` tham số trên dải `101` hàng trong nhánh PC của chính báo cáo nhóm).
- **Mạng phân loại đa đầu siêu nhẹ (`Multi-Head Tiny CNN`, `< 0.5M` tham số, `~0.5–1.0 ms` trên `TensorRT` / `ONNX-CUDA`)**, huấn luyện trên bộ nhãn thuộc tính làn của **`BDD100K`** (có sẵn nhãn kiểu `solid / dashed / double` và màu `white / yellow`) kết hợp dữ liệu thực tế đường Việt Nam:
  - **Nhánh 1 (Kiểu vạch — Style Head)**: `Solid` (liền) / `Dashed` (đứt) / `Double` (kép) / `Unknown`.
  - **Nhánh 2 (Màu sắc — Color Head)**: `White` (trắng) / `Yellow` (vàng) / `Unknown`.
- **Ổn định hóa theo chuỗi thời gian (`Temporal Voting`)**: Bỏ phiếu trượt trên `5–10` khung hình liên tiếp, che mặt nạ các đoạn bị hộp `YOLOv10s` che khuất và giữ nguyên trạng thái **`UNKNOWN`** (im lặng thay vì báo sai) khi độ tự tin thấp.

#### 3.2. Tầng 2 — Thị giác máy tính + Hình học 3D từ `Depth Anything V2` (tốc độ `< 0.3 ms`, bổ trợ & kiểm chứng vật lý)
- **Phân biệt Màu Vàng vs. Màu Trắng**:
  - Chuyển dải pixel dọc vạch sang không gian màu **`CIE Lab`** (kênh **`b*`** tách trục màu vàng–xanh dương rất mạnh và ít bị ảnh hưởng bởi độ sáng/bóng râm hơn `RGB`) kết hợp **`HSV`** (`Hue` vùng vàng `~15°–40°` + `Saturation` cao -> **Vàng**; `Saturation` thấp + độ chói `L*` vượt trội so với mặt đường -> **Trắng**).
  - **Chuẩn hóa tương phản theo mặt nhựa đường cục bộ (`Local Asphalt Reference`)**: Lấy hiệu màu giữa dải sơn vạch và hai dải nhựa đường sát cạnh để bù sai lệch cân bằng trắng khi xe đi vào bóng cây hoặc ngược nắng.
- **Phân biệt Vạch Liền vs. Vạch Nét Đứt**:
  - Dùng độ sâu mét `Z` từ `Depth Anything V2` để ánh xạ cường độ sơn dọc vạch lên **trục độ dài vật lý theo mét `s` (BEV 3D)**, khử hoàn toàn hiện tượng co ngắn phối cảnh ở xa.
  - Tính **tỷ lệ phủ sơn (`paint duty-cycle`)** và **chu kỳ đứt đoạn theo mét**: vạch liền có độ phủ liên tục (`> 80–85%`), còn vạch đứt có chu kỳ sơn–nghỉ lặp đều theo quy chuẩn đường bộ (ví dụ `1–3 m` sơn / `3–9 m` nghỉ).

---

### 4. Thách thức thực tế cần thừa nhận thẳng thắn
- **Ánh đèn đường màu vàng ban đêm**: Có thể làm vạch trắng bị ngả vàng nếu chỉ dựa vào ngưỡng màu cứng -> cần kết hợp mạng `Tiny CNN` học trên dữ liệu đêm cùng chuẩn hóa `CIE Lab` theo mặt nhựa đường lân cận.
- **Vạch sơn mờ, bong tróc ở đô thị Việt Nam**: Dễ khiến vạch liền bị nhận nhầm thành vạch nét đứt -> bắt buộc phải dùng **che mặt nạ vật thể `YOLOv10s` + bỏ phiếu đa khung hình + trạng thái `UNKNOWN`** để tránh cảnh báo vi phạm giả.

---

### 5. Tóm tắt ngắn gọn để trả lời hội đồng (30–45 Giây)

| Ý trọng tâm | Trả lời ngắn gọn kèm cơ sở kỹ thuật |
| :--- | :--- |
| **1. Hiện trạng hiện tại** | **Chưa làm trực tiếp**: `UFLDv2-R18` huấn luyện trên `CULane` chỉ xuất tọa độ hình học 4 biên làn (`{0, 1, 2, 3}`), chưa có nhãn kiểu vạch (liền/đứt) hay màu vạch (vàng/trắng). |
| **2. Khả năng mở rộng trên Edge-GPU** | **Hoàn toàn khả thi** mà vẫn giữ vững thời gian thực: pipeline hiện chạy `25.98 ms` / `1.70 GB VRAM` (còn dư **`~9.0 ms`** và **`~310 MB`**), lại có sẵn tọa độ làn mượt `B-Spline`, mặt nạ che xe `YOLOv10s` và độ sâu mét `Depth Anything V2`. |
| **3. Cơ sở công nghệ triển khai** | Kết hợp 2 tầng (`< 1.0 ms`): **(i) `Lane-Strip Tiny CNN` đa đầu (`< 0.5M` tham số)** cắt dải ảnh dọc biên `L1, L2` huấn luyện trên nhãn thuộc tính làn **`BDD100K`** + bỏ phiếu `5–10` khung hình kèm trạng thái `UNKNOWN`; **(ii) Bổ trợ vật lý** bằng không gian màu **`CIE Lab` (`b*`) / `HSV`** chuẩn hóa mặt đường (vàng vs. trắng) và **tỷ lệ phủ sơn theo mét BEV 3D** từ `DA-V2` (liền vs. đứt). |
