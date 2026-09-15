# FA26AI71 private upload packages

Không upload nguyên `E:\Đồ án\data`. Mỗi thành viên tải package chuyên sâu của mình và `00_SHARED_INTEGRATION`.

| Package | Payload files | Payload size | Sharing |
|---|---:|---:|---|
| `00_SHARED_INTEGRATION` | 6,607 | 4.96 GiB | Private only |
| `01_TRIET_KAGGLE` | 159,728 | 4.36 GiB | Private only |
| `02_QUAN_CULANE` | 402,960 | 41.42 GiB | Private only |
| `03_KHANG_DEPTH_TTC` | 30,964 | 13.49 GiB | Private only |

## Phân công

- Triết: `01_TRIET_KAGGLE` + `00_SHARED_INTEGRATION`.
- Quân: `02_QUAN_CULANE` + `00_SHARED_INTEGRATION`.
- Khang: `03_KHANG_DEPTH_TTC` + `00_SHARED_INTEGRATION`.

## Quy trình duy nhất

1. Upload package ở chế độ private.
2. Thành viên tải/mount đúng hai package được giao.
3. Chạy `python verify_data.py --root <package-root>` cho từng package.
4. Chạy `prepare_member_view.py --package-root <member-root> --package-root <shared-root> --output <data-root>`.
5. Đặt `ADAS_DATA_ROOT=<data-root>` và chạy notebook smoke trước training.

## Cảnh báo

- Binary payload trong staging này dùng NTFS hardlink để tiết kiệm dung lượng. Không sửa ảnh/video/mask trong `upload_packages`; thay đổi nội dung hardlink có thể ảnh hưởng canonical source.
- Text labels/manifests được copy riêng.
- Không upload folder `_SEALED_TEST_DO_NOT_UPLOAD`.
- `SHA256SUMS.txt` ghi rõ phạm vi hash; `verify_data.py --full` kiểm tra content hashes.
- CULane/BDD/KITTI/CCD chỉ được chia sẻ private theo quyền truy cập của nhóm.
