# Hướng Dẫn Kiểm Tra Log Khởi Tạo GPU Thực Tế Trên Máy NVIDIA GTX 950M (Windows Optimus / DirectML)

Tài liệu này hướng dẫn quy trình chuẩn để chẩn đoán và xác thực quá trình nhận diện GPU rời **NVIDIA GeForce GTX 950M** (`GM107` Maxwell, `SM 5.0` / DirectX 12) của ứng dụng `adas_app` trên cả **hai hình thức chạy**:
1. Chạy từ **gói phát hành Windows độc lập** (`win-dml` — `KLTN_ADAS.exe`).
2. Chạy trực tiếp từ **mã nguồn Python** trong Terminal.

---

## 1. Kiến Trúc Tương Thích Cho GTX 950M Đã Tích Hợp Trong `adas_app`

Do kiến trúc Maxwell `SM 5.0` không còn được hỗ trợ bởi CUDA 12 / TensorRT 10–11 hiện đại, `adas_app` định tuyến tăng tốc cho GTX 950M thông qua **Microsoft DirectML (`DmlExecutionProvider` trên nền DirectX 12)** với 3 cơ chế tương thích tự động:

1. **Tự động ưu tiên GPU rời trên Laptop NVIDIA Optimus (`DXGI Adapter Probing`)**:
   - Liệt kê phần cứng qua `IDXGIFactory1::EnumAdapters1` và xếp hạng card rời NVIDIA/AMD (`0x10de` / `0x1002`, VRAM rời lớn hơn) lên trước card tích hợp Intel HD Graphics (`device_id = 1` thử trước `device_id = 0`).
2. **Tự động nâng kiểu `Mixed-FP16 -> FP32` cho GPU DirectX 12 đời cũ (`FL 11_0`)**:
   - Thực thi kiểm thử khói 1 khung hình (`_smoke_verify_dml`) ngay khi tạo `ONNXRuntimeRunner`. Nếu phần cứng Maxwell `GM107` từ chối shader `float16`, hệ thống tự động chuyển đổi đồ thị sang bản đệm `*_dml_fp32.onnx` tại `adas_app/models/engine_cache/` và nạp lại trên `DmlExecutionProvider` trước khi phải lùi về CPU.
3. **Mở rộng dò cảm biến `nvidia-smi.exe` trong `DriverStore` & hiển thị đúng tên GPU trên giao diện**:
   - Tự động quét `%SystemRoot%\System32\DriverStore\FileRepository\nv*\nvidia-smi.exe` (nơi trình điều khiển DCH / laptop Optimus lưu `nvidia-smi.exe`) và hiển thị tên GPU vật lý kèm nhãn `DirectX12 DML` trên hộp thoại khởi động.

---

## 2. Bước Chuẩn Bị Bắt Buộc Trên Windows 10/11 (NVIDIA Optimus)

Trước khi đo log, đảm bảo Windows không khóa tiến trình vào card tích hợp đời cũ:

1. Mở **Windows Settings → System → Display → Graphics** (Cài đặt Đồ họa).
2. Nhấn **Add an app (Browse)** và thêm tệp thực thi bạn dùng:
   - Với bản đóng gói: trỏ tới `adas_app/releases/.../KLTN_ADAS.exe` hoặc `adas_app/dist/win-dml/KLTN_ADAS/KLTN_ADAS.exe` (Lưu ý: dùng bản **`win-dml`**, không dùng bản `win-rtx`).
   - Với mã nguồn: trỏ tới `adas_app/.venv/Scripts/python.exe` hoặc `adas_app/.build_venvs/venv_win_dml/Scripts/python.exe` (trình thông dịch Python đã cài `onnxruntime-directml`).
3. Chọn **Options → High performance (NVIDIA GeForce GTX 950M) → Save**.

---

## 3. Cách Chạy Lệnh Chẩn Đoán Tự Động (`--diagnose-gpu`)

Ứng dụng đã tích hợp sẵn cờ `--diagnose-gpu` để kiểm tra toàn diện phần cứng DXGI, `nvidia-smi`, quá trình nạp cả 3 mô hình ONNX (`YOLOv10s`, `DepthAnythingV2`, `UFLDv2`), chạy thử 1 khung hình thật và **luôn ghi tệp nhật ký ra đĩa** (hoạt động tin cậy ngay cả khi `KLTN_ADAS.exe` đóng gói ở chế độ không mở cửa sổ console).

### Trường hợp A: Kiểm tra từ mã nguồn trong Terminal

> **Lưu ý quan trọng**: Không gọi `python` mặc định của hệ thống nếu môi trường đó chỉ cài `onnxruntime` bản CPU. Hãy gọi Python trong môi trường ảo DirectML (`venv_win_dml`) hoặc môi trường đã cài `onnxruntime-directml`.

Mở PowerShell tại thư mục gốc dự án `/KLTN-ADAS` và chạy:

```powershell
# 1. Nếu máy đã có sẵn môi trường build DirectML của dự án:
.\adas_app\.build_venvs\venv_win_dml\Scripts\python.exe -m adas_app.main --diagnose-gpu

# 2. Hoặc nếu tạo mới môi trường ảo trên máy GTX 950M:
python -m venv .venv_dml
.\.venv_dml\Scripts\pip install -r adas_app/deploy/requirements_win_igpu.txt
.\.venv_dml\Scripts\python.exe -m adas_app.main --diagnose-gpu
```

### Trường hợp B: Kiểm tra trên gói xuất Windows (`win-dml`)

Nếu bạn đã cập nhật mã nguồn mới, hãy đóng gói lại bản `win-dml` trước khi mang sang máy GTX 950M:

```powershell
python adas_app/deploy/package_release.py --target win-dml
```

Sau đó trên máy GTX 950M, mở PowerShell tại thư mục giải nén gói `KLTN_ADAS` và chạy:

```powershell
.\KLTN_ADAS.exe --diagnose-gpu --diag-out .\gpu_init_diagnostic.log
Get-Content .\gpu_init_diagnostic.log
```

*(Nếu chạy không truyền `--diag-out`, tệp log mặc định được lưu tại `recordings/gpu_init_diagnostic.log`).*

---

## 4. Cách Đọc Và Đối Chiếu Kết Quả Log Khởi Tạo

Mở tệp `gpu_init_diagnostic.log` và kiểm tra 4 mục trọng tâm sau:

### 4.1. Kiểm tra `ORT Providers` và thứ tự `DXGI Adapters`
Log đạt chuẩn trên laptop Optimus (Intel HD + GTX 950M) sẽ có dạng:

```text
[1] HOST HARDWARE & RUNTIME PROVIDERS
  OS / Arch         : windows / amd64
  Primary GPU Name  : NVIDIA GeForce GTX 950M
  CUDA SM Arch      : cpu (has_cuda_runtime=False, has_torch_cuda=False)
  ONNX Runtime Ver  : 1.19.2
  ORT Providers     : ['DmlExecutionProvider', 'CPUExecutionProvider']
  DirectML Probe IDs: [1, 0]
  nvidia-smi Path   : ...\System32\DriverStore\FileRepository\nv...\nvidia-smi.exe
  Telemetry Sample  : gpu='NVIDIA GeForce GTX 950M' | vram=.../2048.0 MB | temp=48.0 C | util=...%
  DXGI Adapters (2) :
    • device_id=0 | Intel(R) HD Graphics 530 | vendor=0x8086 | VRAM=128 MB | shared=... MB | INTEGRATED (iGPU)
    • device_id=1 | NVIDIA GeForce GTX 950M | vendor=0x10de | VRAM=2048 MB | shared=... MB | DISCRETE (dGPU)
```

- **Nếu `ORT Providers` KHÔNG có `'DmlExecutionProvider'`**: bạn đang gọi nhầm môi trường Python cài `onnxruntime` (CPU) hoặc nhầm gói `win-rtx` (`onnxruntime-gpu`). Khắc phục: `pip uninstall onnxruntime onnxruntime-gpu -y` rồi `pip install onnxruntime-directml`.
- **Nếu `CUDA SM Arch : cpu`**: hoàn toàn **bình thường** đối với nhánh DirectML (vì DirectML chạy qua DirectX 12, không nạp CUDA Toolkit 12).

### 4.2. Kiểm tra kết quả nạp 3 mô hình & nhánh `Mixed-FP16` vs `FP32-promoted`
Trong phần `[2] 3-SUBSYSTEM PIPELINE INITIALIZATION & 1-FRAME SMOKE TEST`:

```text
  Active Backends   : {'det': 'onnx_directml', 'depth': 'onnx_directml', 'lane': 'onnx_directml'}
    • det  : provider=DmlExecutionProvider, dml_device_id=1 | model=...
    • depth: provider=DmlExecutionProvider, dml_device_id=1 | model=...
    • lane : provider=DmlExecutionProvider, dml_device_id=1 | model=...
  Router Notes / Fallback Trace:
    - ORT-DirectML active (yolov10s_custom): device_id=1 (NVIDIA GeForce GTX 950M) [FP32-promoted]
    - ORT-DirectML active (depth_anything_v2_vits): device_id=1 (NVIDIA GeForce GTX 950M) [FP32-promoted]
    - ORT-DirectML active (ufldv2_culane_r18): device_id=1 (NVIDIA GeForce GTX 950M) [FP32-promoted]
```

- **Trạng thái ĐẠT (`PASS`)**: `Active Backends` hiển thị `'onnx_directml'`, `provider=DmlExecutionProvider`, và `dml_device_id` trỏ đúng vào chỉ số của `NVIDIA GeForce GTX 950M` (dù chạy ở `[Mixed-FP16]` hay tự động nâng lên `[FP32-promoted]`). Lần khởi động đầu tiên nếu kích hoạt `[FP32-promoted]` sẽ mất thêm khoảng 5–15 giây để lưu 3 tệp `*_dml_fp32.onnx` vào `engine_cache/`; từ lần chạy thứ 2 trở đi hệ thống nạp tức thì O(1).
- **Nếu vẫn rơi về `'onnx_cpu'`**: xem dòng `ORT-DirectML FP32 fallback (...)` ngay trong mục `Router Notes / Fallback Trace` — thông báo lỗi của DirectX/WDDM tại đó (ví dụ trình điều khiển NVIDIA quá cũ dưới chuẩn WDDM 2.0 / Windows 10 1903+, hoặc thiếu VRAM rời khi mở nhiều ứng dụng 3D) sẽ chỉ rõ nguyên nhân chính xác từ trình điều khiển.

---

## 5. Ép Thủ Công Chỉ Số `dml_device_id` (Tùy Chọn Khi Máy Có Nhiều Hơn 2 GPU)

Nếu máy trạm có nhiều card đồ họa và bạn muốn khóa cứng vào một `device_id` cụ thể đã thấy trong báo cáo `DXGI Adapters`, mở tệp `adas_app/configs/adas_default_config.yaml` và thêm khóa `dml_device_id` dưới mục `inference_acceleration`:

```yaml
inference_acceleration:
  backend_priority: ["tensorrt", "onnx_cuda", "onnx_directml"]
  dml_device_id: 1
```
