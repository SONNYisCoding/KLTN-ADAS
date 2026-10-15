# KLTN-ADAS Integration Data — Metadata Cache v2.0.0

Bộ Metadata Cache chuẩn hóa toàn diện cho Dataset `kltn-adas-integration-data` phục vụ bám vết, ước lượng độ sâu, tính thời gian va chạm TTC và kiểm thử Replay tích hợp trên toàn bộ **18 chuỗi video KITTI Tracking** (tổng cộng **6.551 khung hình**).

## 1. Thống Kê Toàn Bộ 18 Sequences KITTI Tracking
| Sequence | Split | Số Khung Hình | Calibration (P2) | Ground Truth Objects |
|:---:|:---:|:---:|:---:|:---:|
| `0000` | `dev` | 154 | Sẵn sàng (3x4) | 1089 |
| `0001` | `dev` | 447 | Sẵn sàng (3x4) | 4271 |
| `0002` | `dev` | 233 | Sẵn sàng (3x4) | 2098 |
| `0003` | `dev` | 144 | Sẵn sàng (3x4) | 861 |
| `0005` | `val` | 297 | Sẵn sàng (3x4) | 2148 |
| `0006` | `dev` | 270 | Sẵn sàng (3x4) | 1446 |
| `0007` | `dev` | 800 | Sẵn sàng (3x4) | 3722 |
| `0008` | `dev` | 390 | Sẵn sàng (3x4) | 2088 |
| `0010` | `dev` | 294 | Sẵn sàng (3x4) | 1323 |
| `0011` | `dev` | 373 | Sẵn sàng (3x4) | 4359 |
| `0012` | `dev` | 78 | Sẵn sàng (3x4) | 354 |
| `0014` | `val` | 106 | Sẵn sàng (3x4) | 798 |
| `0015` | `dev` | 376 | Sẵn sàng (3x4) | 3495 |
| `0016` | `dev` | 209 | Sẵn sàng (3x4) | 4145 |
| `0017` | `dev` | 145 | Sẵn sàng (3x4) | 1499 |
| `0018` | `dev` | 339 | Sẵn sàng (3x4) | 1794 |
| `0019` | `val` | 1059 | Sẵn sàng (3x4) | 11192 |
| `0020` | `dev` | 837 | Sẵn sàng (3x4) | 8896 |
| **Tổng cộng** | **18 Sequences** | **6,551 frames** | **100% P2 Matrices** | **55,578 objects** |

## 2. Cách Sử Dụng Trong Python (Nạp Tức Thì < 10ms)
```python
import json

# Nạp toàn bộ metadata của 18 chuỗi:
with open("kitti_tracking_full_cache.json", "r", encoding="utf-8") as f:
    kitti_cache = json.load(f)

# Lấy thông số Camera P2 của sequence 0000:
p2_matrix = kitti_cache["sequences"]["0000"]["calibration"]["p2_projection_matrix"]

# Duyệt 100% khung hình của sequence bất kỳ:
seq_frames = kitti_cache["sequences"]["0000"]["frames"]
print(f"Sequence 0000 có {len(seq_frames)} frames chuẩn xác.")
```
