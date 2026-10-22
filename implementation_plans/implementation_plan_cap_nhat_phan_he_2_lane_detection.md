# Kế Hoạch Thực Hiện: Rà Soát, Chuẩn Hóa & Cập Nhật Toàn Diện Phân Hệ 2 (Lane Detection & LDW)

## 1. Bối Cảnh & Mục Tiêu
Dựa trên những bài học xương máu và cam kết kỷ luật rút ra từ quá trình hoàn thiện Phân hệ 1 và Phân hệ 3:
1. **Triệt tiêu lỗi nạp Cache hình thức (Fail Fast)**: Tuyệt đối không để code fallback âm thầm sang quét đĩa thô sơ hoặc sinh mẫu giả khi thiếu metadata cache.
2. **Triệt tiêu lỗi ngụy tạo Deep Learning (Rule 4.9 - Zero Facade)**: Xóa bỏ hoàn toàn việc gán cứng tọa độ điểm neo vạch làn (`raw_left = [[0.35, 1.0]...]`), thay thế bằng bộ giải mã thực chất từ tensor đầu ra của mạng UFLD-ResNet18 kết hợp cơ chế hành lang phối cảnh xe chủ (Ego-path Corridor Fallback) khi mất vạch kẻ.
3. **Chuẩn hóa nhãn HUD & Đồng bộ độ trễ Master Pipeline**: Đổi nhãn `TTC` thành `TTC_lat` trên HUD, đồng bộ các giá trị tham chiếu `Det: 7.0ms*`, `ByT: 2.4ms*`, `Dep: 16.0ms*`, `TTC_lat: 0.17ms*`.
4. **Tuân thủ quy chuẩn ẩn danh học thuật (Rule 5.1)**: Loại bỏ toàn bộ tên riêng cá nhân khỏi mã nguồn và tài liệu.
5. **Cập nhật tài liệu đối chứng & Đồng bộ HTML**: Cập nhật `TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_2_LANE_DETECTION.md` và tạo file `.html` hiển thị động.

---

## 2. Các Bước Thực Hiện Chi Tiết

- [x] **Task 1: Cập nhật tệp thiết kế Notebook Phân hệ 2 (`reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md`)**:
  - [x] 1.1. Cập nhật Mục 3: Điều chỉnh danh sách Kaggle Datasets theo đúng 6 dataset thực tế trên Kaggle (`CULane` 46GB của Manideep Sridhara, `kltn-adas-baseline-models`, `kltn-adas-culane-split`, `kltn-adas-integration-data`, `kltn-adas-trained-artifacts`, `kltn-adas-source-bundle`). Phân giải đường dẫn ảnh thật trực tiếp trong Cell 2.
  - [x] 1.2. Chuẩn hóa Cell 2: Loại bỏ nhánh fallback sinh mẫu giả hời hợt; nạp chuẩn xác từ `culane_split_cache.json` và `kitti_tracking_full_cache.json`. Thay thế biến tên riêng `triet_trajectories_by_fid` và `khang_depth_ttc_by_fid` bằng định danh học thuật chuẩn.
  - [x] 1.3. Khắc phục triệt để Cell 6: Thay thế đoạn hardcode 3 điểm giả `raw_left = ...` bằng hàm giải mã xác suất Row-Anchor Decode thực chất từ tensor `preds`, kết hợp cơ chế Ego-path Corridor Fallback khi đường mất vạch.
  - [x] 1.4. Chuẩn hóa Cell 7: Cập nhật dải Banner HUD đồng bộ chuẩn hệ thống: `SUBSYSTEM: Det: 7.0ms* | ByT: 2.4ms* | Lan: {lane_lat:.1f}ms | Dep: 16.0ms* | TTC_lat: 0.17ms* | Offset: ...`.
  - [x] 1.5. Rà soát Cell 8: Đảm bảo có khối khởi tạo và xuất tệp `run_manifest.json` chuẩn schema RunManifest v1.0.0 và `SHA256SUMS.txt` trước khi nén zip.

- [x] **Task 2: Cập nhật tài liệu đối chứng Phân hệ 2 (`reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_2_LANE_DETECTION.md`)**:
  - [x] 2.1. Cập nhật Mục 1.2: Phân bổ ngân sách thời gian thực chuẩn mực ($T_{\text{lane}} \le 5.0\text{ ms}$, chiếm 16% pipeline).
  - [x] 2.2. Bổ sung Mục 5.3: Thực nghiệm Replay Nối tầng trên 834 frames KITTI Tracking (chỉ số Offset ngang, tỷ lệ cảnh báo LDW ISO 17361, FPS Replay).
  - [x] 2.3. Bổ sung Mục 9: Chứng thực tái lập (Reproducibility & Run Manifest v1.0.0), kiểm kê deliverables và niêm phong SHA-256.
  - [x] 2.4. Đồng bộ mục lục và các liên kết khả chuyển.

- [x] **Task 3: Tạo và đồng bộ tệp HTML đối chứng Phân hệ 2 (`reference/TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_2_LANE_DETECTION.html`)**:
  - [x] 3.1. Tạo tệp HTML hoàn chỉnh với trình kết xuất động marked.js + KaTeX tương tự Phân hệ 1 và Phân hệ 3.
  - [x] 3.2. Cập nhật script `sync_html_docs.py` để đồng bộ tự động cả 4 tài liệu đối chứng.

- [x] **Task 4: Viết báo cáo nghiệm thu tổng thể (`implementation_plans/walkthrough_cap_nhat_phan_he_2_lane_detection.md`)**:
  - [x] 4.1. Đối chiếu chi tiết từng dòng code đã sửa trong Cell 2, Cell 6, Cell 7 để chứng minh đã khắc phục triệt để 2 căn bệnh người dùng chỉ ra.
  - [x] 4.2. Báo cáo tổng kết sẵn sàng cho pha thực nghiệm trên Kaggle.

- [x] **Task 5: Nâng cấp tiện ích trích xuất CULane trọn vẹn 44.355 ảnh & Cơ chế Fail-Fast (Rule 1 & Rule 5.1)**:
  - [x] 5.1. Sửa `NOTEBOOK_TRICH_XUAT_VA_DONG_GOI_CULANE_EVAL.md`: Gom trọn vẹn 44.355 ảnh duy nhất (Val 9.675 + 9 kịch bản Test 34.680) kèm 44.355 nhãn `.lines.txt`, dung lượng ~10.5 GB, loại bỏ tình trạng thiếu 9 kịch bản test.
  - [x] 5.2. Sửa `THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md`: Cập nhật Bảng 3; loại bỏ hoàn toàn việc gán đường dẫn ảo trong Cell 2; kích hoạt Fail-Fast (`raise FileNotFoundError`) khi thiếu ảnh thực tế.
  - [x] 5.3. Cập nhật `TAI_LIEU_DOI_CHUNG_CHI_TIET_PHAN_HE_2_LANE_DETECTION.md` và đồng bộ lại HTML bằng `scratch/sync_html_docs.py`.

- [x] **Task 6: Chuyển dịch toàn diện sang UFLDv2 Chuẩn (Rule 5.13 - Phương án A, IEEE TPAMI 2022)**:
  - [x] 6.1. Thay thế hoàn toàn mã lai tạp UFLDv1/v2 cũ bằng cấu trúc `StandaloneUFLDv2R18` chuẩn mực, nạp trực tiếp checkpoint `culane_res18.pth` (LayerNorm + Linear Head) trên GPU FP16.
  - [x] 6.2. Cập nhật giải mã Row-Anchor Sub-pixel Expectation Decoding theo đúng phân phối xác suất tensor đầu ra của UFLDv2, fallback linh hoạt Ego-path Corridor khi vạch bị gián đoạn.
  - [x] 6.3. Cập nhật RunManifest v1.0.0, bảng tài liệu đối chứng, và đồng bộ HTML tự động.
- [x] **Task 7: Biên soạn tài liệu kỹ thuật chuyên sâu về UFLDv2 & Tệp trọng số `culane_res18.pth` (Rule 5.13)**:
  - [x] 7.1. Tạo tài liệu `reference_quan/PHAN_TICH_CHUYEN_SAU_KIEN_TRUC_UFLDV2_VA_TRONG_SO_CULANE_RES18.md` phân tích toàn diện 8 mục kỹ thuật: bóc tách 91,224 logits (Hệ neo lai Hybrid Anchor), kiến trúc `StandaloneUFLDv2R18` thuần PyTorch, giải mã kỳ vọng sub-pixel, giao thức Line Dilation IoU và cơ chế Ego-path Corridor.
  - [x] 7.2. Cập nhật `scratch/sync_html_docs.py` và đồng bộ xuất tệp HTML `reference_quan/PHAN_TICH_CHUYEN_SAU_KIEN_TRUC_UFLDV2_VA_TRONG_SO_CULANE_RES18.html` phục vụ trình chiếu trực quan.
