# Phân tích Gói Dữ liệu Kaggle Zip & Cấu trúc Đĩa cho Quân

> **Phạm vi**: Nhánh phát triển của **Quân (Track 2: Lane Detection & Master Pipeline Integration Architecture)**.
> **Dữ liệu phân công**: Gói dữ liệu chuyên sâu `02_QUAN_CULANE` và gói chia sẻ tích hợp `00_SHARED_INTEGRATION`.

---

## 1. Thông số Kỹ thuật Gói Dữ liệu Gốc

Dựa trên kết quả rà soát siêu dữ liệu tại [`Phân chia/Quân/manifests/culane_summary.json`](file:///j:/Capstone/KLTN-ADAS/Phân%20chia/Quân/manifests/culane_summary.json) và [`Data/README.md`](file:///j:/Capstone/KLTN-ADAS/Data/README.md):

| Tên Gói Upload (Kaggle Private) | Số lượng Tệp Payload | Dung lượng Đóng gói | Mục đích & Mô hình Sử dụng |
|---|---:|---:|---|
| `02_QUAN_CULANE` | 402,960 | 41.42 GiB | Huấn luyện & Đánh giá 5 mô hình Lane Detection (`Canny-Roi-Hough`, `UFLD-R18`, `LaneATT`, `RESA`, `CLRNet`) |
| `00_SHARED_INTEGRATION` | 6,607 | 4.96 GiB | Đánh giá Downstream End-to-End Collision Warning & Pareto Frontier Selection |

---

## 2. Chi tiết 7 Archive Gốc của Gói `02_QUAN_CULANE`

Gói `02_QUAN_CULANE` gồm 7 tệp nén chứa dữ liệu ảnh đường phố và nhãn vạch kẻ đường:

1. `driver_23_30frame-005.tar.gz` (21,948,347,053 bytes / ~21.95 GB) — 125,064 tệp
2. `driver_182_30frame-006.tar.gz` (5,894,986,740 bytes / ~5.89 GB) — 35,580 tệp
3. `driver_100_30frame.tar.gz` (5,099,277,019 bytes / ~5.10 GB) — 36,458 tệp
4. `driver_161_90frame-002.tar.gz` (5,035,836,913 bytes / ~5.04 GB) — 36,466 tệp
5. `driver_193_90frame-004.tar.gz` (4,507,915,856 bytes / ~4.51 GB) — 27,645 tệp
6. `CULane-20260914T123959Z-1-007.zip` (1,932,801,510 bytes / ~1.93 GB) — Nhãn segment & lists
7. `CULane-20260914T123959Z-1-003.zip` (1,158,404,388 bytes / ~1.16 GB) — Nhãn segment & corrected annotations

---

## 3. Cấu trúc Phân chia Tập dữ liệu CULane (Official Split)

Tổng số mẫu hình ảnh được gán nhãn trong CULane: **133,235 ảnh**.

| Tập Phân chia (Split) | Số lượng Mẫu (Samples) | Tệp Manifest Kiểm định SHA-256 | Nguồn gốc Provenance |
|---|---:|---|---|
| **Train** | 88,880 | `manifests/train.jsonl` (`1cf30086a8...`) | Official CULane train list |
| **Val** | 9,675 | `manifests/val.jsonl` (`345a659ed7...`) | Official CULane val list |
| **Test** | 34,680 | `manifests/test.jsonl` (`25c13f2eef...`) | Official CULane test list |

### Bảng Thống kê 9 Scenarios trên Tập Test (34,680 ảnh)

Official CULane Benchmark bắt buộc đánh giá chỉ số F1-measure riêng trên 9 điều kiện thực tế:

| Scenario ID | Tên kịch bản | Số lượng Ảnh (Samples) | Tỷ lệ % trên Test Set | Đặc điểm thách thức kỹ thuật |
|---|---|---:|---:|---|
| 01 | `Normal` | 9,621 | 27.74% | Điều kiện ánh sáng tiêu chuẩn, đường rõ nét |
| 02 | `Crowd` | 8,113 | 23.39% | Mật độ xe cao, vạch bị che khuất một phần |
| 03 | `Night` | 7,029 | 20.27% | Thiếu sáng, nhiễu camera, chói đèn pha |
| 04 | `No line` | 4,067 | 11.73% | Vạch mờ hoàn toàn hoặc đường đang thi công |
| 05 | `Crossroad` | 3,122 | 9.00% | Giao lộ phức tạp (chỉ đo False Positives) |
| 06 | `Shadow` | 930 | 2.68% | Bóng cây/cầu vượt đổ xuống mặt đường |
| 07 | `Arrow` | 890 | 2.57% | Mũi tên chỉ dẫn ghi trên làn gây nhiễu |
| 08 | `Highlight` | 486 | 1.40% | Ánh sáng chói mạnh tương phản cao |
| 09 | `Curve` | 422 | 1.22% | Đoạn đường khúc khuỷu bán kính cong hẹp |
| **Tổng** | **All Scenarios** | **34,680** | **100.00%** | **Độ phân giải gốc $1640 \times 590$** |

---

## 4. Cấu trúc Đĩa Phẳng sau khi Giải nén (Flat Directory Layout)

Khi cài đặt trên máy cục bộ hoặc môi trường Kaggle Notebook, bộ dữ liệu phải nằm dưới gốc `ADAS_DATA_ROOT`:

```text
$ADAS_DATA_ROOT/
├── canonical/
│   ├── CULane/
│   │   ├── driver_23_30frame/
│   │   ├── driver_37_30frame/
│   │   ├── driver_100_30frame/
│   │   ├── driver_161_90frame/
│   │   ├── driver_182_30frame/
│   │   ├── driver_193_90frame/
│   │   ├── laneline_label_with_lines/
│   │   ├── laneseg_label_w16/
│   │   └── list/
│   │       ├── train.txt
│   │       ├── val.txt
│   │       ├── test.txt
│   │       └── test_split/
│   │           ├── normal.txt
│   │           ├── crowd.txt
│   │           ├── night.txt
│   │           ├── no_line.txt
│   │           ├── shadow.txt
│   │           ├── arrow.txt
│   │           ├── highlight.txt
│   │           ├── curve.txt
│   │           └── crossroad.txt
│   └── Integration/
│       ├── dev/
│       ├── val/
│       └── test/
```

---

## 5. Quy định Nghiêm ngặt về Dữ liệu

1. **Không Resplit**: Tuyệt đối giữ nguyên danh sách file trong `list/train.txt`, `list/val.txt`, `list/test.txt`.
2. **Không Sửa Annotation**: Nhãn vạch kẻ đường `.lines.txt` chứa tọa độ $(x, y)$ điểm nối vạch kẻ đường. Không được làm mịn hoặc nội suy làm thay đổi ground truth gốc.
3. **Giữ Nguyên Độ Phân Giải Đánh Giá**: Mọi dự đoán phải được map ngược lại kích thước ảnh gốc $1640 \times 590$ trước khi đưa vào Official CULane C++ Evaluator.
