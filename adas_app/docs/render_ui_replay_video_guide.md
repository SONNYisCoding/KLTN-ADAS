# Hướng Dẫn Chi Tiết Sử Dụng `render_ui_replay_video.py` — Xuất Video Giao Diện `adas_app` Từ Dữ Liệu Thực Nghiệm

> **Tệp thực thi**: `/KLTN-ADAS/scripts/render_ui_replay_video.py`  
> **Môi trường hỗ trợ**: Windows 10/11 (`x64`) & Kaggle / Linux Headless (`QT_QPA_PLATFORM=offscreen` + tự dò font TrueType)  
> **Nguyên tắc khoa học**: Duyệt 100% khung hình trong `pipeline_replay_frames.jsonl` (không cắt xén heuristic), giữ nguyên trung thực toàn bộ thông số độ trễ, tốc độ và cảnh báo đã đo trên GPU thật.

---

## 1. Mục Đích & Cơ Chế Hoạt Động

Kịch bản `scripts/render_ui_replay_video.py` đọc trực tiếp nhật ký kết quả suy luận `pipeline_replay_frames.jsonl` (ví dụ bộ 8.008 khung hình đủ 21 chuỗi KITTI từ `Pipeline_test_v6.0_` hoặc tập con chỉ định qua `--sequences`) cùng thư mục ảnh gốc, sau đó dựng video `.mp4` theo **4 chế độ**:
- **`desktop`**: Toàn bộ cửa sổ ứng dụng `adas_app` (`1440 x 840`) gồm Top Bar, huy hiệu độ trễ đổi màu real-time, thanh trạng thái đáy và cột phải 4 Tab (mặc định mở Tab `Source` để thấy biểu đồ thanh ngang 6 phân hệ độ trễ nhảy liên tục theo từng khung hình).
- **`cockpit`**: Chế độ buồng lái toàn màn hình (`1440 x 840`) với thanh nút cảm ứng đáy cỡ lớn dành cho trình diễn trên xe.
- **`showcase`**: Chế độ trình chiếu tổng hợp (`1440 x 840`) **tự động luân phiên trực tiếp giữa giao diện `Desktop Split-View` và `In-Vehicle Fullscreen Cockpit`**: các chuỗi chẵn bắt đầu ở chế độ `Desktop`, chuỗi lẻ bắt đầu ở `Cockpit`, đồng thời với các chuỗi dài (`>= 400` khung hình như `0001, 0007, 0009, 0019, 0020`) hệ thống tự động chuyển đổi trực tiếp ngay tại điểm giữa chuỗi để người xem quan sát rõ cơ chế chuyển trạng thái mượt mà ngay khi xe đang chạy.
- **`hud`**: Chỉ xuất phần khung hình đường phố kèm lớp HUD mới nhất của `adas_app` bằng OpenCV thuần (cực nhanh, không cần khởi tạo cửa sổ Qt).

---

## 2. Bảng Tham Chiếu Chi Tiết Toàn Bộ Các Cờ (`CLI Flags`)

### 2.1. Nhóm Cờ Đường Dẫn Thư Mục Chung & Đầu Vào / Đầu Ra

Bạn chỉ cần truyền **nhóm cờ thư mục chung** (`--artifact-root` + `--run-name` hoặc `--run-dir` + `--kitti-dir`), kịch bản sẽ tự động suy ra đường dẫn tệp `.jsonl`, thư mục `image_02` và tên tệp `.mp4` đầu ra. Các cờ tường minh (`--jsonl`, `--img-root`, `--out-mp4`) luôn được ưu tiên ghi đè khi cần.

| Cờ (`Flag`) | Kiểu / Mặc định | Chức Năng & Quy Tắc Tự Động Suy Diễn |
| :--- | :--- | :--- |
| `--artifact-root <dir>` | Đường dẫn (tùy chọn) | **Thư mục gốc chung** chứa cả các thư mục kết quả thực nghiệm (ví dụ `Pipeline_test_v5.4/`) lẫn thư mục ảnh KITTI (`KITTI_Tracking_Local/`). |
| `--run-name <name>` | Chuỗi (tùy chọn) | Tên thư mục con bên trong `--artifact-root` (ví dụ `Pipeline_test_v5.4`). Tự ghép thành `<artifact-root>/<run-name>/pipeline_replay_frames.jsonl`. |
| `--run-dir <dir>` | Đường dẫn (tùy chọn) | Đường dẫn trực tiếp tới thư mục kết quả thực nghiệm chứa `pipeline_replay_frames.jsonl`. Nếu không truyền `--out-mp4`, video tự lưu vào `<run-dir>/visualizations/adas_app_<mode>_<run>_<lang>.mp4`. |
| `--kitti-dir <dir>` | Đường dẫn (tùy chọn) | Thư mục chứa ảnh KITTI. Chấp nhận cả thư mục gốc `KITTI_Tracking_Local/`, thư mục `training/` hoặc trỏ thẳng vào `image_02/` (tự dò cấu trúc `<seq>/<frame:06d>.png`). |
| `--jsonl <file>` | Tệp (ghi đè) | Đường dẫn tường minh tới tệp `pipeline_replay_frames.jsonl`. |
| `--img-root <dir>` | Đường dẫn (ghi đè) | Đường dẫn tường minh tới thư mục chứa các thư mục chuỗi ảnh (`0000/`, `0001/`, `0002/`). |
| `--out-mp4 <file>` | Tệp (ghi đè) | Đường dẫn tệp `.mp4` đầu ra tùy chọn. |

### 2.2. Nhóm Cờ Giao Diện, Ngôn Ngữ & Thông Số Video

| Cờ (`Flag`) | Giá Trị Hợp Lệ | Mặc Định | Mô Tả |
| :--- | :--- | :---: | :--- |
| `--mode` | `desktop`, `cockpit`, `showcase`, `hud` | `desktop` | Chế độ xuất video: cửa sổ Desktop, buồng lái Cockpit, trình chiếu luân phiên `Desktop <-> Cockpit` (`showcase`), hoặc khung hình HUD OpenCV. |
| `--sequences` | Danh sách mã chuỗi (phân tách dấu phẩy) | `""` (tất cả) | Lọc đúng 100% khung hình thuộc các chuỗi KITTI chỉ định (ví dụ `0000,0001,0002,0018,0020`) mà không cần sửa tệp JSONL gốc; để trống sẽ xuất toàn bộ các chuỗi có trong JSONL. |
| `--lang` | `en`, `vi`, ... | `en` | Ngôn ngữ giao diện (tương thích mọi tệp ngôn ngữ trong `adas_app/ui/locales/`). |
| `--preset` | `DRIVER_MINIMAL`, `ADAS_STANDARD`, `ENGINEERING_FULL` | `ENGINEERING_FULL` | Bộ lớp hiển thị nền trước khi áp dụng các cờ tắt chi tiết `--no-*`. |
| `--fps` | Số thực (`> 0`) | `10.0` | Tốc độ khung hình đầu ra (KITTI nguyên bản là `10.0 FPS` tương đương tốc độ chạy thật 1:1). |
| `--width` | Số nguyên (`px`) | `1440` | Chiều rộng cửa sổ giao diện (áp dụng cho `desktop` và `cockpit`, tự làm tròn số chẵn YUV420p). |
| `--height` | Số nguyên (`px`) | `840` | Chiều cao cửa sổ giao diện (áp dụng cho `desktop` và `cockpit`). |
| `--tab` | `0`, `1`, `2`, `3` | `0` | Tab mở sẵn ở cột phải trong chế độ `desktop`: `0=Source`, `1=Calib`, `2=HUD`, `3=Safety`. |
| `--backend-label` | Chuỗi | `onnx_trt_t4` | Nhãn hậu cần hiển thị trên thanh trạng thái đáy phản ánh đúng phần cứng đã sinh tệp JSONL. |

### 2.3. Nhóm Cờ Tắt Chi Tiết Từng Lớp HUD (`--no-*`)

Mọi cờ `--no-*` đều có thể **kết hợp tự do với nhau**. Khi có bất kỳ cờ `--no-*` nào được bật, hệ thống tự động chuyển `preset_mode` sang `CUSTOM` trên nền `--preset` đã chọn để áp dụng chính xác từng công tắc lớp vẽ.

| Cờ (`Flag`) | Khóa YAML Tương Ứng | Tác Động Cụ Thể Trên Video |
| :--- | :--- | :--- |
| `--no-lane1` | `show_physical_lane_1 = False` | Ẩn **vạch làn vật lý trái** (đường xanh lá `Lane 1`). |
| `--no-lane2` | `show_physical_lane_2 = False` | Ẩn **vạch làn vật lý phải** (đường vàng `Lane 2`). |
| `--no-vl2` | `show_virtual_lane_2 = False` | Ẩn **Lane ảo bên phải** phát hiện vật cản / bó vỉa từ độ sâu (`Virtual Lane 2` màu tím/đỏ và nhãn `VL2`). |
| `--no-label` | `show_object_distance_ttc = False` | Ẩn **toàn bộ nhãn chữ khoảng cách/ID/TTC gắn trực tiếp trên hộp vật thể** (như `OUT #32 40.6m`, `ID:05 car 14.2m [EGO]`), vẫn giữ khung hộp 3D và cột danh sách bên phải. |
| `--no-out` | `show_out_of_lane_objects_dist = False` | Ẩn **toàn bộ vật thể ngoài làn `[OUT]`** (cả hộp 3D, nhãn trên xe lẫn các thẻ `[OUT]` trong cột mục tiêu bên phải). |
| `--no-ego` | `show_in_lane_objects_dist = False` | Ẩn **toàn bộ vật thể trong làn `[EGO]`** (cả hộp 3D, nhãn TTC lẫn các thẻ `[EGO]` trong cột mục tiêu bên phải). |
| `--no-stack` | `show_right_target_stack = False` | Ẩn toàn bộ **cột danh sách mục tiêu động 8 dòng** ở góc trên-phải (vẫn giữ thẻ Dòng 1 `FCW \| LDW`). |
| `--no-corridor` | `show_ego_corridor_* = False` | Ẩn thảm hành lang an toàn Clothoid, 2 đường biên xanh ngọc và đường tâm nét đứt. |
| `--no-banner` | `show_top_telemetry_banner = False` | Ẩn thanh banner kỹ thuật 2 dòng phía trên khung hình video. |

> **Lưu ý khi kết hợp `--no-out` và `--no-ego`**: Nếu bật đồng thời cả `--no-out` lẫn `--no-ego`, toàn bộ khung vật thể 3D và dòng `2..8` của cột mục tiêu bên phải sẽ tự động thu gọn sạch (chỉ còn lại đường làn, hành lang Clothoid và thẻ tổng `FCW | LDW`).

---

## 3. Các Mẫu Lệnh Thực Chiến Thường Dùng

### 3.1. Dùng Cờ Thư Mục Chung (`--artifact-root` + `--run-name`) — Ngắn Gọn Nhất
Xuất video Desktop Tiếng Anh, tắt Lane ảo (`VL2`), tự động tìm ảnh KITTI và tự lưu vào `Pipeline_test_v5.4/visualizations/`:
```bash
python scripts/render_ui_replay_video.py \
  --artifact-root ../KLTN_ADAS_ARTIFACT \
  --run-name Pipeline_test_v5.4 \
  --mode desktop \
  --lang en \
  --no-vl2
```

### 3.2. Xuất Video Sạch Cho Trình Chiếu Slide (Tắt Vạch Vật Lý, Lane Ảo & Nhãn Chữ Trên Xe)
Giữ lại thảm hành lang Clothoid, hộp vật thể và cột mục tiêu 8 dòng bên phải nhưng ẩn `Lane 1`, `Lane 2`, `VL2` và nhãn chữ gắn trên hộp vật thể:
```bash
python scripts/render_ui_replay_video.py \
  --artifact-root ../KLTN_ADAS_ARTIFACT \
  --run-name Pipeline_test_v5.4 \
  --mode cockpit \
  --lang en \
  --no-lane1 --no-lane2 --no-vl2 --no-label
```

### 3.3. Chế Độ Chỉ Tập Trung Xe Trong Làn (`[EGO]`) Không Hiển Thị Vật Thể Ngoài Làn (`[OUT]`)
```bash
python scripts/render_ui_replay_video.py \
  --run-dir ../KLTN_ADAS_ARTIFACT/Pipeline_test_v5.4 \
  --kitti-dir ../KLTN_ADAS_ARTIFACT/KITTI_Tracking_Local \
  --mode desktop \
  --lang en \
  --no-vl2 --no-out
```

### 3.4. Chạy Tự Động Ngay Trong Cell Cuối Notebook Kaggle (Linux Headless)
```bash
# Cài PySide6 1 lần trong phiên Kaggle nếu dùng --mode desktop hoặc --mode cockpit
pip install -q PySide6

# Xuất video Cockpit từ kết quả vừa chạy xong trên Kaggle
python /kaggle/working/KLTN-ADAS/scripts/render_ui_replay_video.py \
  --run-dir /kaggle/working/Pipeline_test_v5.4 \
  --kitti-dir /kaggle/input/kitti-tracking/training/image_02 \
  --mode cockpit \
  --lang en \
  --no-vl2
```
*(Nếu trên Kaggle chỉ muốn xuất nhanh phần video HUD mà không cần cài `PySide6`, đổi `--mode cockpit` thành `--mode hud`.)*

### 3.5. Lọc Tập Chuỗi Con Cụ Thể Bằng `--sequences` Để Đối Chiếu Trực Quan 1-1
Trích xuất đúng 100% khung hình của 5 chuỗi (`0000, 0001, 0002, 0018, 0020` — `2.010` khung hình) từ tệp JSONL 21 chuỗi mà không chỉnh sửa dữ liệu gốc:
```bash
python scripts/render_ui_replay_video.py \
  --jsonl ../KLTN_ADAS_ARTIFACT/Pipeline_test_v6.0_/artifacts_master_case_4_ui/pipeline_replay_frames.jsonl \
  --kitti-dir ../KLTN_ADAS_TRACKING_KITTI/kltn-adas-integration-data/canonical/KITTI/Tracking/training \
  --out-mp4 ../KLTN_ADAS_ARTIFACT/Pipeline_test_v6.0_/artifacts_master_case_4_ui/visualizations/adas_app_desktop_5seq_case_4_en.mp4 \
  --mode desktop \
  --sequences "0000,0001,0002,0018,0020" \
  --lang en \
  --fps 10.0 \
  --backend-label "trt_ort_t4"
```

### 3.6. Xuất Video Trình Chiếu Toàn Bộ 21 Chuỗi Luân Phiên `Desktop <-> Cockpit` (`--mode showcase`)
Dựng video trình chiếu toàn tập (`0000` đến `0020`, `8.008` khung hình @ `10.0 FPS` tốc độ thực 1:1) tự động chuyển đổi mượt giữa chế độ cửa sổ kỹ thuật `Desktop Split-View` và chế độ buồng lái `In-Vehicle Fullscreen Cockpit`:
```bash
python scripts/render_ui_replay_video.py \
  --jsonl ../KLTN_ADAS_ARTIFACT/Pipeline_test_v6.0_/artifacts_master_case_4_ui/pipeline_replay_frames.jsonl \
  --kitti-dir ../KLTN_ADAS_TRACKING_KITTI/kltn-adas-integration-data/canonical/KITTI/Tracking/training \
  --out-mp4 ../KLTN_ADAS_ARTIFACT/Pipeline_test_v6.0_/artifacts_master_case_4_ui/visualizations/adas_app_showcase_21seq_case_4_en.mp4 \
  --mode showcase \
  --lang en \
  --fps 10.0 \
  --backend-label "trt_ort_t4"
```

---

## 4. Xử Lý Sự Cố Thường Gặp

1. **Chữ hiển thị thành ô vuông `□□□` trên Linux/Docker**:
   - Đảm bảo môi trường có font TrueType (ví dụ `sudo apt-get install -y fonts-dejavu-core`) hoặc chỉ định rõ biến môi trường `QT_QPA_FONTDIR=/usr/share/fonts/truetype/dejavu` trước khi chạy lệnh.
2. **Không tìm thấy ảnh `<seq>/<frame:06d>.png`**:
   - Kiểm tra đường dẫn `--kitti-dir` có chứa trực tiếp các thư mục chuỗi (`0000/`, `0001/`, `0002/`) hoặc thư mục con `training/image_02/` hay chưa.
3. **Thay đổi Tab hiển thị ở cột phải trong video Desktop**:
   - Dùng `--tab 0` (`Source` — có biểu đồ thanh ngang độ trễ nhảy liên tục, khuyên dùng), `--tab 1` (`Calib`), `--tab 2` (`HUD`), hoặc `--tab 3` (`Safety`).
