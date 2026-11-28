# AGENTS.md — Pointer to Root Control Plane

> **Lưu ý quan trọng**: Tệp quy tắc trung tâm của dự án KLTN-ADAS đã được tái cấu trúc theo Kiến trúc Phân tầng 3 lớp (3-Tier Layered Architecture).  
> Tệp điều khiển gốc (Root Control Plane) đặt tại: `/KLTN-ADAS/AGENTS.md`.

---

## Điều Hướng Nhanh Đến Quy Tắc Chuyên Biệt

Để tiết kiệm Context Window và tối ưu độ tập trung, vui lòng đọc trực tiếp các tệp luật chuyên biệt trong `.agents/rules/`:

1. **Hợp đồng Tích hợp Toàn diện & Full Pipeline**: [00_MASTER_PIPELINE_CONTRACTS.md](rules/00_MASTER_PIPELINE_CONTRACTS.md)
2. **Phân hệ 1: Phát hiện & Bám vết (YOLOv10s + ByteTrack)**: [01_DETECTION_TRACKING.md](rules/01_DETECTION_TRACKING.md)
3. **Phân hệ 2: Phát hiện Làn & Cảnh báo Chệch làn (UFLDv2-R18 + LDW)**: [02_LANE_DETECTION.md](rules/02_LANE_DETECTION.md)
4. **Phân hệ 3: Độ sâu Đơn mục & Tính toán Va chạm (Depth Anything V2 + TTC)**: [03_DEPTH_TTC_ENGINE.md](rules/03_DEPTH_TTC_ENGINE.md)
5. **Văn phong Khoa học, Giấu tên & Quản lý Task**: [04_ACADEMIC_REPORTING.md](rules/04_ACADEMIC_REPORTING.md)

---
Xem toàn văn 6 Nguyên tắc Tối thượng tại [AGENTS.md](../AGENTS.md).  
Các điểm nạp đồng bộ đa tác tử (Single Source of Truth): `AGENTS.md` (Antigravity / Codex / GPT), `CLAUDE.md` (Claude Code), `GEMINI.md` (Gemini CLI).
