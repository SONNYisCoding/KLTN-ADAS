# Kế hoạch v5.4 — Phát triển lại tầng tăng tốc từ nền v5.2 (PyTorch thuần, đo trước – tích hợp sau)

> Nguồn gốc: `/KLTN-ADAS/reference/THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md` tại commit `64ce318`
> (đã xác minh: 8 cell của notebook Kaggle v5.2 **trùng khớp 100%** với commit này — 0 dòng khác biệt).
> Bằng chứng: `/KLTN_ADAS_ARTIFACT/Pipeline_test_v5.2/` và `/KLTN_ADAS_ARTIFACT/Pipeline_test_v5.3/` (log, CSV, JSONL).

---

## 1. Chẩn đoán v5.3 — vì sao là "thảm họa"

| # | Phát hiện (số liệu thực đo) | Nguyên nhân gốc | Mức độ |
|---|---|---|---|
| D1 | **0 đối tượng trên toàn bộ 834 khung** (v5.2: 5.73 đối tượng/khung, 361 khung-đối tượng CRITICAL) | Ultralytics 8.4.220 xuất YOLOv10 ra tensor **(1, 14, 8400)** (đầu ra thô 4 hộp + 10 lớp), nhưng `decode_yolov10_one2one_output` giả định **[1, 300, 6]** → giải mã rác, lọc sạch. Không có Fail-Fast → pipeline "chạy thành công" với nhận thức rỗng | **Vi phạm Nguyên tắc 1** |
| D2 | Det 169.8 ms (v5.2: 10.7 ms) | ORT 1.32 cài từ pip (bản dựng CUDA 12) chạy cạnh PyTorch cu130 / cuDNN 9.27: log báo `No registered plugin EP device found for 'CUDAExecutionProvider'` và **414 lần `OP Conv running in Fallback mode. May be extremely slow`** | Nghiêm trọng |
| D3 | TensorRT không bao giờ chạy | `pip install tensorrt` kéo **TensorRT 11.5** (mới nhất), API đổi tiếp (`Builder.platform_has_fast_fp16` bị gỡ). Vá TRT 10 không đủ — phụ thuộc phiên bản pip không ghim là rủi ro hệ thống | Nghiêm trọng |
| D4 | Cell 1 mất ~114 s cài gói, ghi ~900 MB ONNX (UFLD 787 MB) mỗi lần chạy | Cài ORT + TRT ở thời điểm chạy | Trung bình |
| D5 | Peak VRAM 55 MB (v5.2: 1317 MB) | `torch.cuda.max_memory_allocated` không thấy bộ cấp phát của ORT → số đo sai | Liêm chính số liệu |
| D6 | Depth Parity Gate PASS (MAE 0.0000 m) | Cổng chỉ so trên **nhiễu ngẫu nhiên randn**, không trên khung KITTI thật; và không có cổng tương đương cho Det/Lane → không phát hiện D1 | Thiết kế kiểm chứng yếu |
| D7 | Lane ONNX 22.3 ms (v5.2: 13.1 ms) dù đầu ra trùng (sai lệch x trung bình 0.06 px) | Cùng nguyên nhân D2 | — |

**Kết luận**: Hướng "ONNX/TensorRT cài lúc chạy trên Kaggle" bị chặn bởi xung đột phiên bản CUDA/cuDNN/TRT không kiểm soát được. Không tiếp tục hướng này làm đường chính.

---

## 2. Giải phẫu độ trễ v5.2 (55.5 ms) — nền để phát triển lại

Bằng chứng từ CSV v5.2: `total_ai ≈ tổng các thành phần` (chênh lệch trung bình −0.35 ms) → **toàn tuyến chạy nối tiếp**, không có chồng lấn thực.

| Thành phần | Mean | Cơ chế hiện tại (v5.2) | Giả thuyết điểm nghẽn |
|---|---|---|---|
| Depth | 24.3 ms | DA-V2 ViT-S, eager + `autocast` mỗi khung, 154×518 | **Giới hạn bởi CPU phát lệnh kernel** (Xeon 2.0 GHz, hàng trăm kernel nhỏ + overhead dispatch autocast). Bằng chứng gián tiếp: ORT (phát lệnh từ C++) đạt 15.4 ms *ngay cả khi* 414 Conv chạy chế độ Fallback chậm. Attention dùng đường thuần `q@kᵀ→softmax→@v` (log: `xFormers not available`) |
| Lane | 13.1 ms | UFLDv2-R18 320×1600, trọng số FP32 + `autocast` | Lớp FC `2048→91224` (~187 triệu tham số, ~747 MB FP32) **bị ép kiểu FP32→FP16 lại mỗi khung** dưới autocast (đọc 747 MB + ghi 374 MB/khung trên băng thông ~320 GB/s của T4). Đây cũng là nguồn chính của VRAM 1317 MB |
| Det | 10.7 ms | `YOLO.predict(numpy)` FP32, letterbox CPU | FP32 (không `half=True`), tiền xử lý CPU, overhead Python của predictor |
| Fusion | 5.8 ms (max 230 ms) | CPU (Clothoid VO ~5.4 ms) | Gai 230 ms tại `0001_000338` — nghi GC Python / khởi tạo lại trạng thái; cần truy vết |
| ByteTrack + TTC | 1.9 ms | CPU | Không ưu tiên |

> [!IMPORTANT]
> `dep_ms`, `lan_ms` đo bằng CUDA Event trên trục thời gian GPU. Khi giới hạn bởi CPU phát lệnh, event đo cả **thời gian GPU chờ lệnh** → con số phản ánh overhead phát lệnh chứ không phải năng lực tính toán. Đây là lý do CUDA Graph (không cần cài gói nào) là đòn bẩy lớn nhất.

---

## 3. Chiến lược v5.4: "Đo trước – Tích hợp sau", PyTorch thuần, không cài gói lúc chạy

### Nguyên tắc thiết kế mới
1. **Không cài ORT/TensorRT trên Kaggle** trong đường chính. `backend_priority` mặc định = `["pytorch_fp16"]`. Mã ONNX/TRT giữ lại như tùy chọn tắt mặc định (không xóa, để báo cáo đối chứng).
2. **Mọi tối ưu phải qua 2 cổng trên khung KITTI thật** (không dùng randn):
   - *Cổng chính xác*: so với đầu ra eager v5.2 (Det: số hộp & IoU khớp; Depth: MAE/P99 theo mét; Lane: sai lệch x theo px).
   - *Cổng tốc độ*: chỉ nhận biến thể nếu median nhanh hơn eager với biên ≥ 10%; nếu không → tự quay về eager.
3. **Fail-Fast khi nhận thức rỗng bất thường**: nếu bộ phát hiện trả 0 đối tượng trên ≥ N khung đầu liên tiếp của chuỗi có xe (KITTI), raise `RuntimeError` thay vì chạy tiếp.

### Các hạng mục (theo thứ tự triển khai, mỗi hạng mục đo độc lập)

| ID | Hạng mục | Thay đổi (cục bộ, tối thiểu) | Kỳ vọng (giả thuyết, phải đo) |
|---|---|---|---|
| **S0** | Cell profiler độc lập (Cell 3b) | Chạy A/B từng mô hình trên 50 khung KITTI thật: eager v5.2 vs từng biến thể; in bảng median/P95, parity, VRAM | Công cụ ra quyết định — không đổi kết quả pipeline |
| **S1** | Lane: FP16 thuần + LayerNorm FP32 | `lane_model.half()`, bọc `cls[0]` (LayerNorm) chạy FP32; bỏ autocast cho lane; `channels_last` | Lane −4…6 ms; VRAM −~370 MB (đưa tổng về dưới 1000 MB) |
| **S2** | Depth: CUDA Graph tĩnh 1×3×154×518 | Capture forward (autocast bên trong, `cache_enabled=False`) sau warmup trên stream phụ; replay mỗi khung; tiền xử lý ghi vào buffer tĩnh | Depth −8…14 ms nếu giả thuyết "CPU-bound" đúng |
| **S3** | Depth: Attention → `F.scaled_dot_product_attention` | Monkey-patch `Attention.forward` của dinov2 (toán học tương đương), chỉ khi cổng chính xác đạt | −1…3 ms (phụ) |
| **S4** | Lane: CUDA Graph tĩnh 1×3×320×1600 | Như S2, sau S1 | Lane thêm −1…3 ms |
| **S5** | Det: FP16 + giữ hậu xử lý chuẩn Ultralytics | `predict(..., half=True)`; giữ đường Ultralytics (tránh tự giải mã sai định dạng như D1). Biến thể nâng cao (tiền xử lý GPU + gọi thẳng `model.model`) chỉ nhận khi cổng chính xác Det đạt | Det −2…5 ms |
| **S6** | Fusion: chặn gai GC | `gc.collect(); gc.freeze()` sau warmup, tắt GC tự động trong Pha 1, bật lại sau; truy vết khung `0001_000338` | Cắt gai max 230 ms; mean ít đổi |
| **S7** | Đo lường trung thực | VRAM: thêm `torch.cuda.mem_get_info` (toàn tiến trình) cạnh `max_memory_allocated`; ghi cả thời gian wall và GPU-event cho từng phân hệ; ghi `active_variant` từng mô hình vào manifest | Liêm chính số liệu |
| **S8** | Cell 1 gọn | Bỏ cài ORT/TRT mặc định (chỉ cài khi bật cờ), không xuất ONNX mặc định | −~114 s khởi động, −900 MB ghi đĩa |

Ước lượng tổng (giả thuyết cần kiểm chứng): Det ~6 + Depth ~10–14 + Lane ~6–8 + Fusion ~5.8 + ByT/TTC ~1.9 ≈ **30–36 ms**. Nếu S0 cho thấy giả thuyết CPU-bound sai, sẽ dừng và báo cáo lại trước khi làm tiếp.

---

## 4. Quy trình thực hiện

```mermaid
flowchart LR
    A["Khôi phục nền v5.2 (commit 64ce318)"] --> B["S0: Cell profiler A/B trên Kaggle"]
    B --> C{"Người dùng gửi bảng đo"}
    C --> D["Chỉ tích hợp biến thể đạt 2 cổng (S1..S6)"]
    D --> E["S7, S8 + Fail-Fast nhận thức rỗng"]
    E --> F["Chạy full 834 khung trên Kaggle"]
    F --> G["So sánh v5.2 / v5.4: latency, VRAM, số đối tượng, FCW, LDW"]
```

1. **Khôi phục nền**: đưa Cell 1, 3, 4 về đúng nội dung commit `64ce318`; bản v5.3 lưu lại thành nhánh/tệp đối chứng (không xóa). `scripts/unified_inference_backend.py` giữ nguyên làm tài liệu tham chiếu.
2. **S0 trước**: gửi Cell profiler để chạy trên Kaggle (~3–5 phút), không động vào pipeline chính.
3. Dựa trên bảng đo thật, tích hợp từng hạng mục đạt cổng; mỗi lần chạy lại kiểm chứng cục bộ (`ast.parse` 8 cell, `offline_replay_benchmark.py`, `audit_adas_rules.py`).
4. Chạy full trên Kaggle; tiêu chí nghiệm thu bên dưới.

## 5. Tiêu chí nghiệm thu v5.4

- Số đối tượng/khung, số khung CAUTION/CRITICAL, LDW: lệch so với v5.2 trong biên nhỏ (Det parity), **không bao giờ bằng 0**.
- Lane sai lệch x so với v5.2: mean ≤ 1 px; Depth MAE ≤ 0.04 m trên khung thật.
- Mean total AI latency: mục tiêu ≤ 35 ms; tối thiểu **không chậm hơn v5.2 (55.5 ms)** ở bất kỳ phân hệ nào.
- Peak VRAM (đo toàn tiến trình) ≤ 1000 MB.
- Kiểm chứng liên khung (Nguyên tắc 6): độ giật khoảng cách |ΔZ|/khung và số lần đảo dấu v_rel của các track chính không xấu hơn v5.2.
- `python scripts/audit_adas_rules.py` thoát mã 0.

## 6. Câu hỏi cần xác nhận
1. Đồng ý **bỏ ORT/TensorRT khỏi đường chính trên Kaggle** (giữ làm tùy chọn tắt mặc định)?
2. Đồng ý **khôi phục Cell 1/3/4 về commit `64ce318`** làm nền, lưu bản v5.3 làm đối chứng?
3. Đồng ý làm **S0 (profiler) trước**, chạy Kaggle, gửi lại bảng đo rồi mới tích hợp?
