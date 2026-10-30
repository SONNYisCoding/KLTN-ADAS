# CHUYÊN LUẬN KỸ THUẬT: GIẢI MÃ KIẾN TRÚC DÒNG DỮ LIỆU (DATAFLOW) VÀ BẢN CHẤT PHÂN TÁCH ĐỘC LẬP TRONG HỆ THỐNG ADAS PIPELINE

> **Tài liệu tham chiếu chuyên sâu dành cho Hội đồng Đánh giá & Bảo vệ Khóa luận Tốt nghiệp**  
> *Hệ thống Hỗ trợ Lái xe Nâng cao Đa nhiệm: Nhận diện Làn đường, Phát hiện Vật cản và Cảnh báo Va chạm Thời gian thực*

* **Mã đề tài**: FA26AI50  
* **Giảng viên hướng dẫn**: Thầy Nguyễn Xuân Huy & Thầy Nguyễn Quốc Trung  
* **Sinh viên thực hiện**: Nguyễn Trần Minh Quân (Leader), Nguyễn Minh Triết, Đỗ Khang  
* **Tài nguyên liên kết**:
  - Giao diện sơ đồ tương tác 5 cột: [`adas_pipeline_architecture.html`](file:///e:/KLTN-ADAS/reference/adas_pipeline_architecture.html)
  - Mã nguồn thực thi chuẩn hóa: [`Phân chia/Triết/src/adas_baselines/`](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/)

---

## MỤC LỤC CHUYÊN ĐỀ
1. [Khái quát Kiến trúc Phân tầng 5 Cột (5-Stage Decoupled Dataflow Architecture)](#1-khái-quát-kiến-trúc-phân-tầng-5-cột)
2. [Bí ẩn Đường cao tốc Trên cao: Vì sao Lane Slicing đi thẳng sang LDW Engine mà không qua In-Path Filter?](#2-bí-ẩn-đường-cao-tốc-trên-cao-lane-slicing--ldw-engine)
3. [Tấm lá chắn In-Path Vehicle Filter: Khắc tinh của "Bóng ma Phanh oan" (Phantom Braking)](#3-tấm-lá-chắn-in-path-vehicle-filter-chống-phanh-oan)
4. [Sự hội tụ Hai Mảnh ghép tại FCW Engine (ISO 15623): Logic Ra quyết định Phanh khẩn](#4-sự-hội-tụ-hai-mảnh-ghép-tại-fcw-engine-iso-15623)
5. [So sánh Đối chứng: LDW (ISO 17361) vs FCW (ISO 15623)](#5-so-sánh-đối-đầu-ldw-vs-fcw)
6. [Đối chiếu Mã nguồn Thực tế 100% trong Repo `Phân chia/`](#6-đối-chiếu-mã-nguồn-thực-tế-100-trong-repo)

---

## 1. KHÁI QUÁT KIẾN TRÚC PHÂN TẦNG 5 CỘT

Khác với các hệ thống AI nghiên cứu đơn lẻ thường gộp tất cả các tác vụ vào một mô hình "hộp đen" (End-to-End Blackbox), kiến trúc ADAS công nghiệp hướng đến sự **an toàn, tường minh và phân tách vật lý (Decoupling)**. Hệ thống chia luồng dữ liệu thành **5 cột giai đoạn** độc lập:

```
┌─────────────────┐     ┌───────────────────────┐     ┌────────────────────────┐     ┌────────────────────────┐     ┌─────────────────┐
│ CỘT 1: INGEST   │     │ CỘT 2: 3 BACKBONES    │     │ CỘT 3: SPATIAL-TEMPORAL│     │ CỘT 4: RISK ENGINES    │     │ CỘT 5: HUD      │
│ Thu nhận & Đệm  │ ──► │ 3 Mô hình tri giác    │ ──► │ Ghép nối Không-Thời gian│ ──► │ Bộ xử lý rủi ro độc lập│ ──► │ Giao diện lái xe│
└─────────────────┘     └───────────────────────┘     └────────────────────────┘     └────────────────────────┘     └─────────────────┘
```

```
[ CỘT 1: INGEST ]     [ CỘT 2: 3 BACKBONES ]       [ CỘT 3: SPATIAL-TEMPORAL ]        [ CỘT 4: RISK ENGINES ]       [ CỘT 5: HUD ]
┌───────────────┐     ┌──────────────────────┐
│ Camera Ingest │     │ 🛣️ Lane Slicing       │───(ĐƯỜNG CAO TỐC TRÊN CAO TRỰC TIẾP)──►┌──────────────────────┐     ┌─────────────┐
└───────┬───────┘     │    (UFLDv2 R-18)     │────┐                                   │ 🛣️ LDW Engine        │────►│             │
        │             └──────────────────────┘    │                                   │    (ISO 17361)       │     │             │
        ▼                                         ▼                                   └──────────────────────┘     │             │
┌───────────────┐     ┌──────────────────────┐ ┌──────────────────────┐                                            │             │
│ Preproc & Disp│────►│ 🚗 Object Detect     │─┴►│ 🚘 In-Path Filter    │──(in_ego_path)──┐                        │ Cockpit HUD │
│ (Pinned Buffer│─┬──►│    (YOLOv10s)        │──┐│ (Lane/BBox Corridor) │                 │                        │ (Live Overlay│
└───────────────┘ │   └──────────────────────┘  │└──────────────────────┘                 ▼                        │  AR & Sound)│
                  │                             ▼                                     ┌──────────────────────┐     │             │
                  │   ┌──────────────────────┐ ┌──────────────────────┐               │ 🎯 FCW Engine        │────►│             │
                  └──►│ 📏 Metric Depth      │─┴►│ 🎯 ByteTrack + ROI   │──(TTC & Z)─────►│    (ISO 15623)       │     │             │
                      │    (DA-V2 Metric)    │  │ (ID + Depth + Speed) │               └──────────────────────┘     └─────────────┘
                      └──────────────────────┘  └──────────────────────┘
```

---

## 2. BÍ ẨN ĐƯỜNG CAO TỐC TRÊN CAO: LANE SLICING $\rightarrow$ LDW ENGINE

Một trong những câu hỏi cốt lõi về mặt kiến trúc: **Tại sao tín hiệu từ `Lane Slicing` lại chạy thẳng sang `LDW Engine` bằng một "Đường cao tốc trên cao" (Overhead Highway) mà không đi qua khối `In-Path Vehicle Filter` ở Cột 3?**

Để hiểu bản chất, hãy xem xét 3 luận cứ kỹ thuật bất biến sau:

### 2.1. Bản chất Đối tượng Giám sát: "Xe của mình" vs. "Xe của người khác"
* **`LDW Engine (ISO 17361)`**: Giám sát **CHÍNH BẢN THÂN XE CHỦ (Ego-Vehicle / Host Car)**. Câu hỏi duy nhất mà LDW cần trả lời là: *"Tài xế có đang lạng lái đè lên vạch phân làn trái/phải hay không?"*.
* **`In-Path Vehicle Filter`**: Giám sát **VẬT CẢN PHÍA TRƯỚC (Target Obstacles / Other Cars)**. Câu hỏi của khối này là: *"Chiếc xe tải hay chiếc xe máy phía trước có đang nằm trong làn đường xe mình đang chạy hay không?"*.

👉 **Kết luận**: Xe chủ đè vạch làn là việc của xe chủ; phía trước có xe khác hay không hoàn toàn không làm thay đổi việc tài xế đang chạy lệch làn.

### 2.2. Nghịch lý "Đêm vắng trên cao tốc" (The Empty Highway Paradox)
Hãy hình dung kịch bản giao thông thực tế sau:
* **Tình huống**: Bạn lái xe một mình trên đường cao tốc lúc 2 giờ sáng. Phía trước tầm nhìn hàng trăm mét không có bất kỳ chiếc xe nào ($N_{bbox} = 0$). Tài xế bắt đầu mệt mỏi, mắt nhắm lại, chiếc xe trôi dần sang làn bên cạnh và sắp lao xuống vực.
* **Điều gì xảy ra nếu LDW bị bắt buộc đi qua khối `In-Path Vehicle Filter`?**:
  * Khối `In-Path Filter` kiểm tra danh sách xe phía trước: $N_{bbox} = 0 \rightarrow$ Không có mục tiêu để xử lý $\rightarrow$ Không xuất dữ liệu!
  * Vì luồng dữ liệu bị chặn lại tại `In-Path Filter`, khối `LDW Engine` không nhận được tín hiệu vạch làn $\rightarrow$ **Hệ thống LDW bị tê liệt hoàn toàn!**
  * Hậu quả: Chiếc xe lao ra khỏi đường mà không hề có tiếng còi báo động hay rung vô lăng!
* **Giải pháp chuẩn hóa**: Tín hiệu từ `Lane Slicing` phải chạy thẳng độc lập 100% sang `LDW Engine`. Đường vắng tanh không một bóng xe, LDW vẫn hoạt động liên tục và nhạy bén để cứu mạng tài xế!

```
                               ĐƯỜNG CAO TỐC TRÊN CAO (OVERHEAD HIGHWAY)
┌───────────────────────┐                                                     ┌───────────────────────┐
│  🛣️ Lane Slicing      │════════════════════════════════════════════════════►│  🛣️ LDW Engine        │
│  (UFLDv2 ResNet-18)   │         (Vận hành liên tục dù đường vắng tanh,      │  (ISO 17361)          │
└───────────────────────┘          tốc độ siêu tốc >120 FPS độc lập)          └───────────────────────┘
```

### 2.3. Tối ưu hóa Độ trễ Thời gian thực (>120 FPS)
* Mô hình `UFLDv2` chạy trên kiến trúc phân loại điểm neo hàng (Row-Anchor Classification) cực nhẹ, đạt tốc độ **>120 FPS** (Inference p95 ~6.8 ms).
* Trong khi đó, các mô hình phát hiện vật thể (`YOLOv10s`) và chiều sâu (`Depth Anything V2`) chạy ở dải 40 - 70 FPS.
* Bằng cách nối thẳng `Lane Slicing` $\rightarrow$ `LDW Engine`, tính năng Cảnh báo Chệch làn đường duy trì tần số phản hồi cực nhanh, kịp thời rung vô lăng ngay khoảnh khắc bánh xe chạm mép vạch sơn, không chịu bất kỳ độ trễ nào từ các khối AI nặng nề khác.

---

## 3. TẤM LÁ CHẮN IN-PATH VEHICLE FILTER: CHỐNG PHANH OAN

### 3.1. Hiểm họa "Bóng ma Phanh oan" (Phantom Braking) trên đường nhiều làn
Hãy tưởng tượng hệ thống ADAS lái xe trên một cao tốc 3 làn đường:
* Xe của bạn đang chạy ở làn giữa với vận tốc $80\text{ km/h}$.
* Ở làn bên phải, một chiếc xe bồn chở dầu đang di chuyển chậm ở vận tốc $40\text{ km/h}$, cự ly cách đầu xe bạn chỉ $6\text{ mét}$ ($Z = 6\text{m}$, vận tốc tiếp cận tương đối $v_z = -11.1\text{ m/s} \rightarrow \text{TTC} \approx 0.54\text{s}$).

```
          Làn Trái                Làn Giữa (Xe Mình)              Làn Phải (Xe Khác)
      ┌──────────────┐          ┌──────────────────┐          ┌──────────────────────┐
      │              │          │                  │          │  🚛 Xe bồn chậm chạp │
      │  (Đường trống│          │   🚗 XE CỦA BẠN  │          │      (Z = 6m)        │
      │              │          │   (Đang chạy 80) │          │                      │
```

* **Nếu KHÔNG CÓ khối `In-Path Vehicle Filter`**:
  * Khối FCW chỉ nhận Bounding Box từ YOLO và khoảng cách $Z = 6\text{m}$, $\text{TTC} = 0.54\text{s}$.
  * Thuật toán thấy $\text{TTC} < 1.5\text{s} \rightarrow$ **KÍCH HOẠT PHANH GẤP KHẨN CẤP!**
  * Hậu quả thảm khốc: Chiếc xe của bạn tự nhiên giật phanh đứng im giữa cao tốc trong khi làn đường phía trước hoàn toàn thông thoáng! Các xe phía sau đang chạy $80 - 100\text{ km/h}$ không kịp phản ứng sẽ đâm dồn toa (Pile-up Crash) vào đuôi xe bạn!

### 3.2. Sứ mệnh của `In-Path Vehicle Filter`
Khối `In-Path Vehicle Filter` ra đời như một **"Bộ lọc gác cổng" (Gating Mechanism)** cực kỳ nghiêm ngặt:
1. **Lấy đầu vào 1**: Tọa độ 2 vạch giới hạn làn xe chủ: `left_polyline(y)` và `right_polyline(y)` từ `Lane Slicing`.
2. **Lấy đầu vào 2**: Tọa độ Bounding Box xe mục tiêu $[x_1, y_1, x_2, y_2]$ từ `YOLOv10s`.
3. **Thực thi Thuật toán Điểm Tiếp Đất (Bottom-Center Ground Contact Point)**:
   * Điểm đáy tiếp xúc mặt đường của vật thể: $X_{ground} = \frac{x_1 + x_2}{2}$, $Y_{ground} = y_2$.
   * Chiếu $Y_{ground}$ vào 2 hàm vạch làn: $X_{left} = \text{lane}_{left}(Y_{ground})$, $X_{right} = \text{lane}_{right}(Y_{ground})$.
   * Kiểm tra điều kiện lọt làn:
     $$\text{in\_ego\_path} = \begin{cases} \text{True} & \text{khi } X_{left} \le X_{ground} \le X_{right} \\ \text{False} & \text{khi } X_{ground} < X_{left} \text{ hoặc } X_{ground} > X_{right} \end{cases}$$
4. **Hành động bảo vệ**: Khối phát hiện chiếc xe bồn nằm ở làn phải ($X_{ground} > X_{right}$) $\rightarrow$ Gán ngay cờ **`in_ego_path = False`** $\rightarrow$ Ra lệnh cho FCW: *"Đây là xe làn bên cạnh, giữ nguyên trạng thái SAFE, tuyệt đối cấm phanh oan!"*.

---

## 4. SỰ HỘI TỤ HAI MẢNH GHÉP TẠI FCW ENGINE (ISO 15623)

Để đưa ra phán quyết kích hoạt cảnh báo va chạm theo tiêu chuẩn an toàn công nghiệp **ISO 15623**, khối `FCW Engine` hoạt động như một "Vị thẩm phán tối cao" đòi hỏi phải có đủ **2 mảnh ghép bằng chứng độc lập**:

```
                              ┌────────────────────────────────────────┐
                              │    🚘 In-Path Vehicle Filter           │
                              │    (Xuất cờ: in_ego_path = True/False) │
                              └───────────────────┬────────────────────┘
                                                  │ [MẢNH GHÉP 1: ĐIỀU KIỆN CHẶN LÀN]
                                                  ▼
┌──────────────────────────────────┐      ┌────────────────────────────┐      ┌──────────────────────────┐
│ 🎯 ByteTrack + ROI Depth         │─────►│ 🎯 FCW Engine (ISO 15623)  │─────►│ 🖥️ Cockpit HUD           │
│ (Xuất cự ly Z & chỉ số TTC)      │      │ (SAFE / WARN / BRAKE)      │      │ (Banner Đỏ + Chuông Phanh│
└──────────────────────────────────┘      └────────────────────────────┘      └──────────────────────────┘
 [MẢNH GHÉP 2: ĐỘNG HỌC VA CHẠM]
```

### 4.1. Mảnh ghép 1 — Điều kiện Không gian: "Xe đó có nằm trong làn mình không?"
* Do khối **`In-Path Vehicle Filter`** cung cấp qua cờ boolean `in_ego_path`.
* Nếu `in_ego_path == False` $\rightarrow$ FCW tự động tắt mọi nguy cơ, giữ trạng thái **`🟢 SAFE`**.

### 4.2. Mảnh ghép 2 — Động học Thời gian: "Bao lâu nữa sẽ đâm và cách bao nhiêu mét?"
* Do khối **`ByteTrack + ROI Depth`** cung cấp qua bộ ba thông số $(Track\_ID, Z, TTC)$:
  1. `ByteTrack`: Cung cấp **Track ID duy nhất bất biến** qua chuỗi frame ảnh, loại bỏ hiện tượng nhấp nháy định danh (ID Switch).
  2. `Box-to-Depth ROI`: Cắt vùng ma trận độ sâu theo BBox, áp dụng bộ lọc lấy trung vị `median()` để loại bỏ điểm nhiễu phản xạ: $Z = \text{median}(\text{DepthMap}[BBox])$.
  3. `Bộ lọc Kalman 1-D`: Tính toán vận tốc tiếp cận tương đối $v_z = \frac{dZ}{dt}$ và thời gian va chạm $\text{TTC} = \frac{-Z}{v_z}$.

### 4.3. Ma trận Quyết định An toàn Tuyệt đối tại FCW Engine

$$\text{FCW State} = \begin{cases} 
\text{🔴 CRITICAL BRAKE (Phanh gấp)} & \text{khi } \text{in\_ego\_path} == \text{True} \text{ VÀ } (\text{TTC} \le 1.5\text{s} \text{ HOẶC } Z \le 3.0\text{m}) \\
\text{🟡 WARNING (Cảnh báo chú ý)}   & \text{khi } \text{in\_ego\_path} == \text{True} \text{ VÀ } (1.5\text{s} < \text{TTC} \le 3.0\text{s}) \\
\text{🟢 SAFE (An toàn)}            & \text{khi } \text{in\_ego\_path} == \text{False} \text{ HOẶC } (\text{TTC} > 3.0\text{s})
\end{cases}$$

👉 **Nguyên tắc vàng**: Chỉ khi **CẢ HAI MẢNH GHÉP** đều khẳng định nguy hiểm (xe vừa nằm trong làn, vừa có TTC cực ngắn) thì hệ thống mới phát cảnh báo đỏ và kích hoạt chuông phanh.

---

## 5. SO SÁNH ĐỐI CHỨNG: LDW (ISO 17361) VS FCW (ISO 15623)

Bảng đối chiếu rạch ròi bản chất kỹ thuật giữa 2 hệ thống cảnh báo độc lập:

| Tiêu chí So sánh | Cảnh báo Chệch làn đường LDW | Cảnh báo Va chạm Phía trước FCW |
| :--- | :--- | :--- |
| **Tiêu chuẩn Quốc tế** | **ISO 17361** | **ISO 15623** |
| **Đối tượng Giám sát** | **Xe của mình (Ego-Vehicle)** so với mặt đường | **Xe của người khác (Target Obstacles)** phía trước |
| **Phân hệ AI Phụ thuộc** | Duy nhất `UFLDv2 Lane Slicing` | Phối hợp cả 3: `UFLDv2`, `YOLOv10s`, `DA-V2 Depth` |
| **Vai trò của In-Path Filter** | **Hoàn toàn KHÔNG qua** (Độc lập 100%) | **Bắt buộc phải qua** (Làm điều kiện chặn phanh oan) |
| **Tốc độ Vận hành** | Siêu nhanh (>120 FPS) | Đồng bộ theo chu kỳ (30 - 45 FPS) |
| **Hành vi khi Đường vắng** | Hoạt động bình thường liên tục | Chờ mục tiêu, tự động duy trì SAFE |
| **Hình thức Cảnh báo** | Rung vô lăng + Nháy đồ họa vạch làn vàng/đỏ | Chuông bíp gấp gáp + Banner đỏ cảnh báo phanh |

---

## 6. ĐỐI CHIẾU MÃ NGUỒN THỰC TẾ 100% TRONG REPO

| Khối Chức năng | Tệp Mã nguồn Thực tế | Lớp (Class) / Hàm cốt lõi | Chức năng Kỹ thuật |
| :--- | :--- | :--- | :--- |
| **Lane Slicing** | [`Phân chia/Triết/.../lane/external.py`](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/lane/external.py#L105-L170) | `ExternalLaneAdapter` | Chạy UFLDv2 ResNet-18 trích xuất B-Spline vạch làn |
| **Object Detect** | [`Phân chia/Triết/.../detection/external.py`](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/detection/external.py#L73-L138) | `UltralyticsDetectorAdapter` | Chạy YOLOv10s NMS-Free phát hiện 10 lớp vật cản BDD100K |
| **Metric Depth** | [`Phân chia/Triết/.../depth/external.py`](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/depth/external.py#L79-L110) | `ExternalDepthAdapter` | Chạy DA-V2 Metric Small sinh ma trận khoảng cách mét |
| **ByteTrack Tracking** | [`Phân chia/Triết/.../detection/external.py`](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/detection/external.py#L139-L152) | `UltralyticsByteTrackAdapter` | Theo dõi vật thể liên tục, cấp Track ID bất biến |
| **In-Path Vehicle Filter** | [`Phân chia/Triết/.../contracts.py`](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/contracts.py#L306-L321) | `RiskAssessment.in_ego_path` | Thuật toán hành lang điểm tiếp đất, lọc xe trong làn |
| **FCW Engine (ISO 15623)**| [`Phân chia/Triết/.../depth/ttc.py`](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/depth/ttc.py#L126-L155) | `classify_warning()` & `estimate_ttc()` | Ma trận cảnh báo va chạm SAFE / WARN / BRAKE |
| **LDW Engine (ISO 17361)**| [`Phân chia/Triết/.../lane/external.py`](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/lane/external.py) | `trigger_ldw_alert()` | Cảnh báo chệch làn xe chủ độc lập |
| **Cockpit HUD** | [`Phân chia/Triết/.../pipeline.py`](file:///e:/KLTN-ADAS/Phân%20chia/Triết/src/adas_baselines/pipeline.py) | `IntegratedPipeline` | Tích hợp hiển thị AR Overlay và xuất Artifacts |

---

*Tài liệu được hoàn thiện và đóng gói phục vụ công tác phản biện, bảo vệ khóa luận tốt nghiệp của nhóm nghiên cứu FA26AI50.*
