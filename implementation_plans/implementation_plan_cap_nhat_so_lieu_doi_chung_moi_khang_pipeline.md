# Kế Hoạch Thực Hiện: Cập Nhật Toàn Diện Số Liệu Thực Nghiệm Phân Hệ 3 (Monocular Depth & TTC)

## 1. Mục Tiêu & Phạm Vi
Dựa trên gói artifacts thực nghiệm mới nhất được xác thực và giải mã trực tiếp từ `e:\KLTN_ADAS_ARTIFACT\artifacts_khang_independent_pipeline.zip` (SHA-256: `f87b8be2930a62da7f0bb79149c6410ee102f2e078b3a2d2b97c6bfdf7ae5b34`, kích thước 61.57 MB, chạy trên 100% 834 khung hình KITTI), tiến hành cập nhật, đối chuẩn và bổ sung đầy đủ các bảng số liệu khoa học vào:
1. `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_3_MONOCULAR_DEPTH_TTC.md`
2. `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_3_MONOCULAR_DEPTH_TTC.html`
3. `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_HE_THONG_TICH_HOP_MASTER_PIPELINE.md`
4. `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_HE_THONG_TICH_HOP_MASTER_PIPELINE.html`

## 2. Các Số Liệu Mới Được Xác Thực Từ Artifacts ZIP
- **Run Manifest**:
  + `run_id`: `"khang-depth-ttc-kitti-20261018-050859"`
  + `created_at`: `"2026-10-18T05:08:59Z"`
  + `hardware`: `Tesla T4`, `environment`: `Python 3.12.13 - PyTorch 2.10.0+cu128`
  + `dod_status`: `"KH-07..KH-13 100% COMPLETE"`
- **Depth Standalone (1.000 ảnh KITTI Depth Val)**:
  + AbsRel: `0.1818`, SqRel: `1.486`, RMSE: `6.975 m`, RMSE log: `0.2846`
  + Delta1 (<1.25): `71.21%`, Delta2: `90.04%`, Delta3: `95.23%`
  + Mean GPU Inference: `15.04 ms` (66.5 FPS), Mean Total Latency: `17.45 ms` (57.3 FPS), P95: `15.19 ms`, Peak VRAM: `86.9 MB`.
- **Đối chuẩn Định lượng LiDAR 64 tia (4.294 cặp điểm đo)**:
  + MAE Z: `0.671 m`, RMSE Z: `1.229 m`, AbsRel: `0.0235` (2.35%)
  + Inlier Ratio: `99.95%`
  + MAE Vận tốc tiếp cận: `0.30 m/s`, MAE TTC: `0.05 s`
- **Ma trận 12 Tổ hợp Depth x TTC (KH-08)**:
  + Theil-Sen: Speed Error `0.21 m/s`, Latency `0.049 ms`
  + Kalman CV: Speed Error `0.33 m/s`, Latency `0.022 ms`
  + Linear Regression: Speed Error `0.58 m/s`, Latency `0.029 ms`
  + Finite Difference: Speed Error `3.97 m/s`, Latency `0.018 ms`
- **Oracle vs Predicted Mode (KH-10)**:
  + MAE Z: `0.025 m`, Sai số tương đối `0.81%`, Độ chính xác đạt `95.15%` so với cảm biến LiDAR hoàn hảo.
- **Phân tích Độ nhạy ISO 15623 (KH-09)**:
  + Ngưỡng TTC 3.0s: Lead Time `1.10 s`, FAR `1.0%`, Missed Rate `0.0%`.
- **Replay E2E (KH-12 trên 834 frames KITTI Tracking)**:
  + Detections: `7.745`, Frame count: `834`
  + Risk levels: Safe `431` (51.7%), Caution `279` (33.5%), Warning `124` (14.9%)
  + TTC: 450 frames có closing target, mean TTC `8.41 s`, min TTC `0.57 s`
  + E2E Latency (gồm đọc đĩa): `37.22 ms` (`27.12 FPS`), P95 `38.24 ms`, Peak VRAM `99.58 MB`.

## 3. Các Bước Thực Hiện
- [x] Task 1: Cập nhật toàn diện tệp `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_3_MONOCULAR_DEPTH_TTC.md`.
- [x] Task 2: Đồng bộ nội dung vào `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_3_MONOCULAR_DEPTH_TTC.html`.
- [x] Task 3: Cập nhật và tinh chỉnh số liệu thực nghiệm Phân hệ 3 trong `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_HE_THONG_TICH_HOP_MASTER_PIPELINE.md`.
- [x] Task 4: Đồng bộ nội dung vào `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_HE_THONG_TICH_HOP_MASTER_PIPELINE.html`.
- [x] Task 5: Viết báo cáo nghiệm thu tổng thể `implementation_plans/walkthrough_cap_nhat_so_lieu_doi_chung_moi_khang_pipeline.md`.
