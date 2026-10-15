# KLTN-ADAS CULane 9 Scenario Splits & Cache

Bộ dữ liệu phân chia chuẩn hóa 9 kịch bản kiểm thử cho bài toán Lane Detection trên bộ dữ liệu **CULane Benchmark**.

## 1. Thống Kê 9 Kịch Bản Thực Nghiệm
| STT | Mã Tệp | Tên Kịch Bản | Mô Tả | Số Lượng Khung Hình |
|:---:|:---|:---|:---|:---:|
| 1 | `test0_normal.txt` | `normal` | Điều kiện đường bình thường | 9,621 |
| 2 | `test1_crowd.txt` | `crowd` | Giao thông đông đúc, tắc đường | 8,113 |
| 3 | `test2_hlight.txt` | `dazzle_light` | Chói đèn xe ngược chiều / ánh sáng gắt | 486 |
| 4 | `test3_shadow.txt` | `shadow` | Bóng cây, bóng cầu che khuất | 930 |
| 5 | `test4_noline.txt` | `no_line` | Mất vạch kẻ đường hoặc vạch mờ | 4,067 |
| 6 | `test5_arrow.txt` | `arrow` | Mũi tên chỉ hướng trên mặt đường | 890 |
| 7 | `test6_curve.txt` | `curve` | Khúc cua bán kính hẹp / đường đèo | 422 |
| 8 | `test7_cross.txt` | `crossroad` | Ngã tư, giao lộ không có vạch dẫn hướng | 3,122 |
| 9 | `test8_night.txt` | `night` | Điều kiện ban đêm, thiếu sáng | 7,029 |
| **Tổng** | | | **Toàn bộ tập Test CULane** | **34,680** |

## 2. Cơ Chế Cache Nạp Nhanh Trong Python
Thay vì mở đọc từng file văn bản, sử dụng tệp `culane_split_cache.json` nạp tức thì trong 1 dòng lệnh:
```python
import json
with open("culane_split_cache.json", "r", encoding="utf-8") as f:
    cache = json.load(f)

# Lấy danh sách ảnh ban đêm:
night_images = cache["scenarios"]["night"]["samples"]
print(f"Tổng số ảnh kịch bản đêm: {len(night_images)}")
```
