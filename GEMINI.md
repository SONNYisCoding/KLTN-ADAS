# GEMINI.md — KLTN-ADAS Cross-Agent Synchronization Bridge

@AGENTS.md

---

## Cross-Agent Alignment (Gemini / Claude / GPT)

- **Single Source of Truth**: Toàn bộ quy tắc cốt lõi, 6 Nguyên tắc Tối thượng và Bảng Điều Hướng Ngữ Cảnh của dự án KLTN-ADAS được quản lý tập trung tại `/KLTN-ADAS/AGENTS.md` và `.agents/rules/`.
- **Cross-Agent Handoff**: Lưu cặp tài liệu kế hoạch và nghiệm thu trong `implementation_plans/` bằng đường dẫn khả chuyển `/KLTN-ADAS/...` để đồng bộ ngữ cảnh với Claude Code và GPT / Codex.
- **Definition of Done (Bắt buộc)**: Chạy `python scripts/audit_adas_rules.py` đạt mã thoát `0` (`PASS`) trước khi kết thúc nhiệm vụ.
