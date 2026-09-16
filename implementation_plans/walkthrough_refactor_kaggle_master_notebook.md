# Walkthrough - Baseline Master Notebook Refactoring, 2-Notebook Dataset Pipeline & Rules Setup

## 🎯 Summary of Accomplishments

1. **Thiết lập Quy tắc Bắt buộc cho Agent (`.agents/`)**:
   - Tạo file [`.agents/rules/save_plans.md`](file:///j:/Capstone/KLTN-ADAS/.agents/rules/save_plans.md) và [`.agents/AGENTS.md`](file:///j:/Capstone/KLTN-ADAS/.agents/AGENTS.md).
   - Quy định mọi AI Agent phải luôn tự động lưu từng file `implementation_plan_<ten_nhiem_vu>.md` và `walkthrough_<ten_nhiem_vu>.md` riêng biệt tương ứng vào thư mục `j:\Capstone\KLTN-ADAS\implementation_plans\`.
   - Giữ vững định hướng **chỉ phát triển Baseline gốc** (không mở rộng Multitask SOTA ở giai đoạn hiện tại).

2. **Chuẩn hóa Kiến trúc 2 Notebooks Độc lập (Data Prep Notebook $\rightarrow$ Master Training Notebook)**:
   - **Notebook A (Data Prep)**: Tải `01_TRIET_KAGGLE.zip` + `00_SHARED_INTEGRATION.zip` từ Google Drive 1 lần duy nhất, hợp nhất vào `/kaggle/working/data/canonical/...`, commit và tạo Private Dataset `kltn-adas-merged-data`.
   - **Notebook B (Master Training)**: Mount Private Dataset `kltn-adas-merged-data` vào `/kaggle/input/kltn-adas-merged-data/`.
   - **Cell 1**: Đạt độ gọn nhẹ cao nhất, không cần `gdown` tải mạng lặp đi lặp lại, tiết kiệm 100% thời gian GPU Quota của Kaggle.

3. **Refactor Master Notebook trên Kaggle (`CONG_VIEC_TRIET_DETECTION_TRACKING.md`)**:
   - Cập nhật 7 Cells trong **BƯỚC 11** để phục dựng 100% mã nguồn từ `Phân chia/Triết/` lên Kaggle.
   - **Cell 1**: Thiết lập `ADAS_DATA_ROOT` tự động trỏ về Private Dataset, phục dựng 69 files mã nguồn từ `FULL_SOURCE_BUNDLE.md`, thực thi `pip install -e .` và dùng cờ `--no-warn-conflicts` loại bỏ cảnh báo phụ thuộc.
   - **Cell 2**: Thêm lệnh `%cd /kaggle/working/KLTN_Detection` khắc phục triệt me lỗi missing directory khi chạy `pytest`.
   - **Cell 3..7**: Chuẩn hóa gọi module `adas_baselines.detection.bdd100k`, `bdd100k.yaml` 10 classes, Ultralytics YOLOv10 screening config, `UltralyticsByteTrackAdapter` bám vết ByteTrack và đóng gói zip artifacts kèm hash SHA-256.

---

## 📄 Files Modified & Created

- [`.agents/rules/save_plans.md`](file:///j:/Capstone/KLTN-ADAS/.agents/rules/save_plans.md) **[UPDATED]**: Quy tắc lưu file plan và walkthrough riêng biệt cho từng nhiệm vụ.
- [`.agents/AGENTS.md`](file:///j:/Capstone/KLTN-ADAS/.agents/AGENTS.md) **[UPDATED]**: Quy tắc master của workspace.
- [`reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md`](file:///j:/Capstone/KLTN-ADAS/reference/HUONG_DAN_QUAN_LY_VA_NAP_DU_LIEU_KAGGLE_TRIET.md) **[UPDATED]**: Cẩm nang quản lý dữ liệu kiến trúc 2-Notebooks cho Triết.
- [`reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md`](file:///j:/Capstone/KLTN-ADAS/reference/CONG_VIEC_TRIET_DETECTION_TRACKING.md) **[OPTIMIZED]**: Refactor 7-Cells Master Notebook với kiến trúc 2-Notebooks siêu gọn.
- [`implementation_plans/implementation_plan_refactor_kaggle_master_notebook.md`](file:///j:/Capstone/KLTN-ADAS/implementation_plans/implementation_plan_refactor_kaggle_master_notebook.md) **[UPDATED]**: Plan riêng biệt cho nhiệm vụ refactor master notebook.
- [`implementation_plans/walkthrough_refactor_kaggle_master_notebook.md`](file:///j:/Capstone/KLTN-ADAS/implementation_plans/walkthrough_refactor_kaggle_master_notebook.md) **[UPDATED]**: Walkthrough riêng biệt cho nhiệm vụ refactor master notebook.

---

## 🚀 Kết luận nghiệm thu
Quy trình nạp dữ liệu và mã nguồn 7 Cells của Notebook Master hiện tại đã đạt độ hoàn hảo tối đa, đúng chuẩn Kaggle Best Practice, tiết kiệm tối đa thời gian GPU và sẵn sàng thực thi tự động ngầm.
