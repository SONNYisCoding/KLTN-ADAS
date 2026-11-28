# CLAUDE.md — KLTN-ADAS Cross-Agent Synchronization Bridge

@AGENTS.md

---

## Cross-Agent Alignment (Claude / Gemini / GPT)

- **Single Source of Truth**: Toàn bộ quy tắc cốt lõi, 6 Nguyên tắc Tối thượng và Bảng Điều Hướng Ngữ Cảnh của dự án KLTN-ADAS được quản lý tập trung tại `/KLTN-ADAS/AGENTS.md`. Mọi cập nhật luật chỉ sửa tại `AGENTS.md` và `.agents/rules/` để bảo đảm đồng bộ tuyệt đối giữa các agent (Claude Code, Antigravity / Gemini, Codex / GPT).
- **Scoped Rule Loading**: Chỉ nạp tệp luật chuyên biệt tương ứng với miền nhiệm vụ trong `.agents/rules/` (`00_MASTER_PIPELINE_CONTRACTS.md` đến `04_ACADEMIC_REPORTING.md`) để tránh phình Context Window.
- **Cross-Agent Handoff**: Mọi kế hoạch và kết quả thực hiện phải được ghi nhận theo cặp tệp trong `implementation_plans/` (`implementation_plan_<ten_nhiem_vu>.md` và `walkthrough_<ten_nhiem_vu>.md`) bằng đường dẫn khả chuyển `/KLTN-ADAS/...` để các agent khác có thể tiếp nối liền mạch.
- **Definition of Done (Bắt buộc)**: Trước khi báo cáo hoàn thành bất kỳ nhiệm vụ nào, phải chạy `python scripts/audit_adas_rules.py` và đạt mã thoát `0` (`PASS`).
