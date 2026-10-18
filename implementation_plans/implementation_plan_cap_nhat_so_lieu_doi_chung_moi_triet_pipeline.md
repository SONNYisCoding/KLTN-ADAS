# Kế Hoạch Thực Hiện: Đồng Bộ Số Liệu Thực Nghiệm Mới Trong 4 Tài Liệu Đối Chứng

## Mục Tiêu & Phạm Vi
Dựa trên kết quả thực nghiệm mới nhất được giải nén và kiểm định trực tiếp từ `e:\KLTN_ADAS_ARTIFACT\artifacts_triet_independent_pipeline.zip` (chạy trên 100% dữ liệu 834 khung hình KITTI Tracking, dataset mới không có `kltn-adas-config`), tiến hành đồng bộ số liệu khoa học chính xác 100% vào 4 tài liệu đối chứng:
1. `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_1_OBJECT_DETECTION_TRACKING.md`
2. `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_1_OBJECT_DETECTION_TRACKING.html`
3. `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_HE_THONG_TICH_HOP_MASTER_PIPELINE.md`
4. `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_HE_THONG_TICH_HOP_MASTER_PIPELINE.html`

## Các Chỉ Số Mới Xác Thực Từ Artifacts ZIP
- **YOLOv10s**: Det Latency `9.31 ms` (107.5 FPS), NMS `1.17 ms`, Track Latency `12.38 ms` (80.8 FPS), Peak VRAM `207.50 MB`, MOTA `3.41%`, IDF1 `61.22%`, HOTA `1.02%`, ID Switches `73 lần`.
- **YOLOv10n**: Det Latency `9.14 ms` (109.4 FPS), NMS `1.16 ms`, Track Latency `12.00 ms` (83.3 FPS), Peak VRAM `65.05 MB`, MOTA `19.80%`, IDF1 `64.71%`, HOTA `3.47%`, ID Switches `101 lần`.
- **YOLOv8s**: Det Latency `10.57 ms` (94.6 FPS), NMS `1.16 ms`, Track Latency `13.83 ms` (72.3 FPS), Peak VRAM `188.70 MB`, MOTA `3.70%`, IDF1 `60.11%`, HOTA `0.90%`, ID Switches `82 lần`.
- **YOLO11s**: Det Latency `10.83 ms` (92.3 FPS), NMS `1.18 ms`, Track Latency `14.08 ms` (71.0 FPS), Peak VRAM `188.70 MB`, MOTA `3.19%`, IDF1 `60.02%`, HOTA `0.83%`, ID Switches `110 lần`.
- **Ablation Study ByteTrack (`track_low_thresh`)**:
  + `0.10`: 352 tracks, 8.162 dets, 74 idsw, MOTA 1.41%, IDF1 59.62%, HOTA 0.54%, Latency 12.28 ms, 81.4 FPS.
  + `0.20`: 358 tracks, 7.856 dets, 75 idsw, MOTA 2.86%, IDF1 60.92%, HOTA 0.78%, Latency 12.33 ms, 81.1 FPS.
  + `0.30`: 348 tracks, 7.745 dets, 73 idsw, MOTA 3.41%, IDF1 61.22%, HOTA 1.02%, Latency 12.23 ms, 81.8 FPS.
- **Replay E2E (TR-11)**:
  + AI Pure FPS: `37.4 FPS`
  + Total Replay Latency: `22.31 ms` (`45.27 FPS`), P95: `23.36 ms`
  + Mean Render Latency: `13.15 ms`
  + Peak VRAM: `156.07 MB`
  + Hộp dữ liệu bàn giao: SHA-256 zip `d6ac320068149fe51214fe8c3bd9438faa60f28b788289d7d7632c2f58258c3b`
  + `run_manifest.json`: Run ID `detection-tracking-kitti-replay-20261017-131540`, Created `2026-10-17T13:15:40Z`.

## Các Bước Thực Hiện
- [x] Task 1: Cập nhật `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_1_OBJECT_DETECTION_TRACKING.md`.
- [x] Task 2: Cập nhật `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_1_OBJECT_DETECTION_TRACKING.html`.
- [x] Task 3: Cập nhật `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_HE_THONG_TICH_HOP_MASTER_PIPELINE.md`.
- [x] Task 4: Cập nhật `reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_HE_THONG_TICH_HOP_MASTER_PIPELINE.html`.
- [x] Task 5: Tạo báo cáo nghiệm thu `walkthrough_cap_nhat_so_lieu_doi_chung_moi_triet_pipeline.md`.
