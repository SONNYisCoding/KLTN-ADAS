# Kế Hoạch Cải Tiến Bài Báo Khoa Học Đạt Chuẩn Tạp Chí Q2 & Nâng Hạng Q1

> **Đối tượng bản thảo (`MonoClothoid-ADAS`)**: `/MonoClothoid-ADAS/Research_paper/sn-article.tex`, `/MonoClothoid-ADAS/Research_paper/standalone_article.tex`, `/MonoClothoid-ADAS/Research_paper/sn-bibliography.bib`  
> **Cơ sở phản biện**: Tổng hợp đồng thuận từ 2 báo cáo phản biện độc lập (`Đánh giá Decoupled Synergistic Monocular ADAS (1).md` và `(2).md`).  
> **Công cụ kiểm toán đi kèm**: `python Research_paper/audit_research_paper.py`

---

## 1. Tổng Hợp Đồng Thuận Từ 2 Bản Phản Biện

### 1.1. Điểm Mạnh Cần Giữ Vững
1. **Đặt vấn đề thực tế và rõ ràng**: Xác định đúng 4 điểm nghẽn cốt lõi của ADAS đơn camera dưới ràng buộc thời gian thực (`<= 35 ms`, `<= 2 GB VRAM`).
2. **Cơ chế cổng kiểm định (Parity Gate & Speed Gate)**: Quyết định dựa trên số liệu thực đo để giữ `pytorch_fp16` cho UFLDv2-R18 khi ORT-CUDA chậm hơn là điểm sáng kỹ thuật có giá trị thực tiễn cao.
3. **Báo cáo hiệu năng runtime đầy đủ & minh bạch hạn chế**: Cung cấp Mean, P95, VRAM, phân tách `[Ref]` vs `[Measured]`, có phân tích ca lỗi (Failure Analysis) và giới hạn nghiên cứu thẳng thắn.

### 1.2. 5 Nhóm Lỗi Chí Mạng Cả 2 Reviewer Cùng Chỉ Ra

| Mã nhóm | Hạng mục lỗi | Chi tiết đồng thuận | Mức độ |
| :--- | :--- | :--- | :--- |
| **E1** | **Rò rỉ dữ liệu & Trùng miền KITTI** | • Fit OLS (`α, β`) trên 4,294 cặp của 834 khung hình rồi báo cáo `MAE = 0.671 m` trên chính tập đó (Data Leakage). Chưa giải thích rõ vì sao `α ≈ 0.9978, β ≈ 0.059` lại khiến AbsRel giảm từ `18.18%` (dense) xuống `2.35%` (object median).<br>• **Trùng miền Virtual KITTI**: Depth Anything V2 Metric được fine-tune trên Virtual KITTI (dựng từ KITTI Tracking `0001, 0002, 0006, 0018, 0020`), trong khi bài kiểm thử đúng trên `0001, 0002` (và tập mở rộng `0018, 0020` cũng nằm trong nhóm này).<br>• Chỉ chạy 3/21 chuỗi (`834` frames) mà gọi là *"100% KITTI Tracking benchmark"* gây hiểu nhầm nghiêm trọng. | **Chí mạng (Reject)** |
| **E2** | **Chỉ số Tracking (Bảng 2) bị hỏng** | • `MOTA = 1.41%–3.41%`, `HOTA = 0.54%–1.02%` vì đánh giá detector 10 lớp BDD100K trực tiếp lên ground-truth 2 lớp KITTI mà không lọc/ánh xạ lớp.<br>• Số liệu Bảng 2 hiện cho thấy `YOLOv10n` vượt `YOLOv10s` ở MOTA/HOTA/IDF1/Latency nên lý do chọn `YOLOv10s` chưa có cơ sở thuyết phục. | **Chí mạng (Reject)** |
| **E3** | **Thiếu Ground Truth & Ablation cốt lõi** | • Chưa đối chiếu VO (`v_ego`, `yaw-rate`) với cảm biến **KITTI OXTS** (có sẵn trong bộ KITTI).<br>• FCW chỉ báo `0 false critical`, thiếu **Recall / Precision / F1**.<br>• Thiếu ablation chứng minh từng thành phần đề xuất (`Clothoid`, `Phase Machine`, `VL2`, `Auto-FOE`, và chạy lại `CASE_1..4` trên cùng phần cứng).<br>• Tuyên bố *"ISO 15623 / ISO 17361 compliant"* là quá mức (hai chuẩn này yêu cầu thử nghiệm đường kín). | **Chí mạng (Reject)** |
| **E4** | **Mâu thuẫn số liệu nội bộ & Toán học** | • **Hình 8** hiển thị `54.9 ms / 75.8 ms (13.2 FPS), Fus 30.57 ms` mâu thuẫn trực tiếp với **Bảng 6** (`27.24 ms / 36.71 FPS`, còn tổng 6 cột là `27.63 ms` chưa giải thích CPU-GPU overlap).<br>• **Bảng 3** cột Cross ghi `42 (35f)` quá nhỏ; **Bảng 8** so `[Ref]` từ GPU khác (V100/RTX 3090) với `[Measured T4]`.<br>• **Công thức Optical Looming** `TTC = A / (dA/dt)` thiếu hệ số `2` (vì diện tích `A ∝ 1/Z²` ⇒ `TTC = 2A / (dA/dt)`).<br>• Mâu thuẫn số lượng gate (`11 gates` vs `12 acceptance gates` vs Bảng 7), VRAM Depth (`86.9 MB` chưa nêu rõ có tính CUDA context không), chọn Kalman thay vì Theil-Sen chưa giải thích. | **Nghiêm trọng** |
| **E5** | **Hình thức, Tài liệu tham khảo & Văn phong AI** | • **Mất toàn bộ 3 ảnh ở Hình 10**; **Bảng 7 tràn lề phải**; **Hình 3** cắt trục y (`70–76`) và chồng nhãn.<br>• **Sót Markdown `**...**`** trong LaTeX tại Mục 4.6.<br>• **BibTeX lỗi**: `[12]` Dist-YOLO thiếu tên tác giả; `[24]` DECADE (`Y. Chen and others`) không xác minh được (nguy cơ tài liệu ảo).<br>• **Dấu vết phần mềm & AI**: lộ `v5.4`, `v5.1`, `v1.0.0`, `synergistic_v3`, `run_id`, `CASE_1..4`, `G4_c2_exit_lag`, `H5_unwind_err`, `pytest`, `Qt6 HUD`; tiêu đề dài và nặng buzzword (*Decoupled Synergistic...*); lặp cấu trúc 4 gạch đầu dòng in đậm; thiếu mục tác giả thật, Data/Code Availability, Funding, Conflict of Interest, AI Disclosure. | **Desk-Reject** |

---

## 2. Nhận Định Khoa Học Thẳng Thắn: Q2 vs. Q1

- **Mục tiêu Q2** (*Sensors*, *Journal of Real-Time Image Processing*, *IEEE Access*, *Engineering Applications of Artificial Intelligence*): **Khả thi 100%** bằng chính hạ tầng hiện tại (Kaggle Tesla T4 + KITTI / BDD100K / CULane) sau khi hoàn tất **Giai đoạn 1 + Giai đoạn 2 + Giai đoạn 3**.
- **Mục tiêu Q1** (*IEEE T-ITS*, *IEEE T-IV*, *Pattern Recognition*, *Transportation Research Part C*): **Cần bổ sung Giai đoạn 4** (đối chứng trực tiếp cùng phần cứng với mạng Multi-Task SOTA như `YOLOPv2`/`HybridNets`, kiểm chứng đa miền trên dữ liệu giao thông hỗn hợp Việt Nam hoặc `nuScenes`, và đo đạc thực tế trên thiết bị biên **NVIDIA Jetson Orin Nano**).

---

## 3. Lộ Trình Khắc Phục 100% Theo 4 Giai Đoạn

### Giai đoạn 1 — Sửa Lỗi Toán Học, Mâu Thuẫn Số Liệu & Hình Thức (Hoàn tất 6/6)
- [x] **[P01]** Sửa công thức Optical Looming thành `TTC = 2A / (dA/dt)` (vì `A ∝ 1/Z²`) và đồng bộ cả trong `sn-article.tex`, `standalone_article.tex`, lẫn `adas_app/core/perception_pipeline.py`. *(Gate: `G08_MATH_LOOMING_FORMULA` — PASS)*
- [x] **[P02]** Giải thích tường minh trong Bảng 6 lý do `Total E2E (27.24 ms) < Tổng 6 tầng (27.63 ms)` là nhờ chạy song song CPU-GPU overlap của ByteTrack; thống nhất `11` gates xuyên suốt bản thảo; bổ sung lý do chọn Kalman thay Theil-Sen cho chạy trực tuyến. *(Gate: `G13_GATE_COUNT_CONSISTENCY` — PASS)*
- [x] **[P03]** Thay toàn bộ **Hình 8** bằng ảnh chụp thật từ `Pipeline_test_v5.5` (`27.6 ms / 27.1 ms`, khớp Bảng 6); tái tạo **Hình 10** với 3 khung hình thực tế rõ nét (bỏ nhãn "đêm" sai sự thật trên ảnh ban ngày); bọc `\resizebox` chống tràn lề cho Bảng 6 & Bảng 7; bỏ cắt trục y và sửa chồng nhãn **Hình 3**. *(Gate: `G02_IMAGE_INTEGRITY`, `G03_TABLE_OVERFLOW` — PASS)*
- [x] **[P04]** Xóa sạch dấu Markdown `**...**` ở Mục 4.6 trong cả `sn-article.tex` và `standalone_article.tex`. *(Gate: `G01_MARKDOWN_LEAK` — PASS)*
- [x] **[P05]** Kiểm toán `sn-bibliography.bib` & `standalone_article.tex`: khôi phục đầy đủ tác giả `[12]` (Dist-YOLO), sửa `[24]` (DECADE) sang bài báo IROS 2024 xác thực của Shahzad et al. (`arXiv:2410.19336`), và bổ sung 4 tài liệu SOTA (`ZoeDepth`, `OC-SORT`, `StrongSORT`, `Depth Pro`). *(Gate: `G04_BIBTEX_INTEGRITY` — PASS)*
- [x] **[P06]** Hạ tuyên bố *"ISO 15623 / ISO 17361 compliant"* xuống *"ISO 15623 / ISO 17361-inspired thresholds"* và bỏ cụm *"100% of the 834-frame KITTI Tracking benchmark"*. *(Gate: `G07_OVERCLAIMS_AND_SCOPE`)*

### Giai đoạn 2 — Làm Lại 5 Thực Nghiệm Cốt Lõi Cho Chuẩn Q2 (Hoàn tất 5/5)
- [x] **[P07]** **Mở rộng & tách miền KITTI Tracking (Chống bẫy Virtual KITTI)**: Đã chạy đánh giá trên đủ 21/21 chuỗi KITTI Tracking (`8,008` frames), tách bạch *Virtual-KITTI-overlap* (`0001, 0002, 0006, 0018, 0020`, `2,126` frames) và *Strict Held-Out Out-of-Domain* (`16` chuỗi, `5,882` frames). *(Gate: `G07_OVERCLAIMS_AND_SCOPE` — PASS)*
- [x] **[P08]** **Cross-Validation theo chuỗi cho OLS Depth**: Đã thực hiện 5-Fold Sequence-Disjoint Huber CV + kiểm thử không rò rỉ `Fit-on-VKITTI -> Test-on-Strict-OOD` (`1.44 m` MAE / `13.94%` AbsRel vùng `1.5–15 m`, `2.42 m` vùng `1.5–25 m`, kèm sai số mức track `Mean ± Std` và tầng minh bạch `1–80 m` có che khuất).
- [x] **[P09]** **Làm lại Bảng 2 (MOT) chuẩn TrackEval**: Đã lọc đầu ra về đúng 2 lớp `Car` + `Pedestrian`, chạy đa seed (`N=3`: seeds `17, 29, 43`) trên cùng Tesla T4 — `YOLOv10s` dẫn đầu (`55.09 ± 0.87%` MOTA, `71.63 ± 0.75%` IDF1, `59.55 ± 0.82%` HOTA, `46.0` ID_Sw; `58.57%` Car MOTA trên đủ 21 chuỗi). *(Gate: `G09_MOT_SANITY` — PASS)*
- [x] **[P10]** **Định lượng VO bằng KITTI OXTS & FCW Precision/Recall**: Đã đối chiếu toàn bộ `8,008` frames với `oxts/*.txt` (`MAE_yaw = 0.0186 rad/s`, `r = 0.9595`, `MAE_v = 1.65 m/s`, `r = 0.8617`, `Stationary Lock = 97.41%`, lệch OOD chỉ `+0.029 m/s`) và báo cáo đủ 3D GT FCW (`Prec = 76.27%`, `Rec = 58.15%`, `F1 = 65.99%`) + triệt tiêu **`98.73%`** báo động giả làn kế cận (`2,905 -> 37`).
- [x] **[P11]** **Ablation Study đầy đủ trên cùng GPU Tesla T4**: Đã chạy đủ 9 biến thể kiểm soát (`CASE_1..4` + `w/o Clothoid`, `w/o Corridor Smoother`, `w/o VL2`, `Pitch +8px Fixed FOE`, `+ Online Auto-FOE`), minh bạch hóa Bảng 3 (`315f` parity check) và tách rõ `[Ref]` khỏi `[Measured T4]` ở Bảng 8.

### Giai đoạn 3 — "Khử Mùi AI" & Tái Cấu Trúc Văn Phong Hàn Lâm (Hoàn tất 4/4)
- [x] **[P12]** Rút gọn Tiêu đề (14 từ, bỏ *Synergistic*) và Abstract (~195 từ: Bối cảnh → Khoảng trống → Phương pháp → 4 số liệu chính → Hạn chế). *(Gate: `G10_TITLE_ABSTRACT_BUDGET` — PASS)*
- [x] **[P13]** Xóa sạch định danh phần mềm khỏi văn bản học thuật (`v5.4`, `v5.1`, `v1.0.0`, `synergistic_v3`, `run_id`, `CASE_1..4`, `G4_c2_exit_lag`, `H5_unwind_err`, `pytest`, `Qt6 HUD`, `adas_app`, `FrameRecord`). *(Gate: `G05_SOFTWARE_JARGON` — PASS)*
- [x] **[P14]** Viết lại Mục 1 (1 giả thuyết khoa học trung tâm), Mục 2 (Related Work phân tích phê phán theo chủ đề), Mục 4.5 và Mục 6.1 theo văn xuôi học thuật mạch lạc; loại bỏ mẫu câu sáo rỗng AI và cấu trúc liệt kê 4 gạch đầu dòng lặp lại. *(Gate: `G11_AI_CLICHE_AND_LIST_DENSITY` — PASS)*
- [x] **[P15]** Hoàn thiện đầy đủ thủ tục xuất bản: định dạng tác giả ẩn danh học thuật chuẩn tạp chí, `Data and Code Availability`, `Funding`, `Conflict of Interest`, `Author Contributions`, và `AI-Assisted Writing Disclosure`. *(Gate: `G12_PUBLISHING_METADATA` — PASS)*

### Giai đoạn 4 — 3 Đòn Bẩy Nâng Hạng Từ Q2 Lên Q1 (Hoàn tất 1/3 — Đã xong Đối chứng Cùng GPU T4)
- [x] **[P16]** **Đối chứng cùng phần cứng Decoupled vs. Multi-Task (`MonoClothoid-ADAS` vs. `YOLOPv2`, `HybridNets`, `YOLOPX`)**: Đã chạy thực nghiệm 100% trên cùng GPU **NVIDIA Tesla T4** xuyên suốt đủ **21/21 chuỗi KITTI Tracking (`8,008` frames, `48,048` bản ghi per-frame)** cho cả **Scenario A** và **Scenario B**, xác lập vượt `3.25x–3.77x` về 3D FCW `F1` (`65.99%` vs. `17.51%–20.28%`), giảm `12.7x–22.3x` phanh khẩn cấp giả (`6` vs. `76–134` Critical FP), tăng `+8.71%–+22.98%` Car MOTA và `+17.48%–+27.87%` 2-Class MOTA. *(Gate: `G15_EMPIRICAL_CONSISTENCY` — PASS)*
- [ ] **[P17]** **Đánh giá đa miền (Cross-Domain)**: Bổ sung tập kiểm thử giao thông hỗn hợp Việt Nam (xe máy đông, đường hẹp thiếu vạch) hoặc `nuScenes` / `BDD100K video`.
- [ ] **[P18]** **Đo đạc thực tế trên thiết bị biên (NVIDIA Jetson Orin Nano)**: Đo Latency, FPS, VRAM, nhiệt độ và công suất (W) thực tế để chứng minh trọn vẹn định vị *Edge Real-Time ADAS*.

---

## 4. Ranh Giới Giữa Kiểm Toán Tự Động & Phản Biện Con Người

Script kiểm toán tự động `Research_paper/audit_research_paper.py` nên được chạy như **Continuous Gate** sau mỗi giai đoạn (không chờ đến cuối cùng):

```powershell
# Kiểm toán bản thảo Springer Nature chuẩn
python Research_paper/audit_research_paper.py

# Kiểm toán kèm kiểm tra trực tuyến DOI / arXiv (chống tài liệu ảo)
python Research_paper/audit_research_paper.py --verify-doi
```

> **Lưu ý khoa học bắt buộc**: Script đạt `PASS (exit 0)` chỉ xác nhận bản thảo đã sạch lỗi kỹ thuật, hình thức, cú pháp, trích dẫn và dấu vết mã nguồn (~60% rủi ro Desk-Reject). Tác giả vẫn **bắt buộc tự kiểm tra bằng mắt** 4 hạng mục không thể tự động hóa hoàn toàn: (1) chiều sâu học thuật và tính mới của Mục 1–2, (2) tính hợp lệ không rò rỉ dữ liệu của thí nghiệm OLS/OXTS/TrackEval, (3) chất lượng thị giác từng trang PDF (chồng chữ, khớp số liệu trong ảnh chụp HUD), và (4) độ tự nhiên của mạch văn.
