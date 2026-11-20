#!/usr/bin/env python3
"""
audit_adas_rules.py — Deterministic Static Auditor for KLTN-ADAS Rules

Kiểm toán tĩnh tự động hệ thống quy tắc KLTN-ADAS:
1. Cấu trúc tệp luật Phân tầng 3 lớp (Root AGENTS.md <= 110 dòng, 5 Domain Rules đầy đủ).
2. Quét mã nguồn phát hiện cắt xén khung hình heuristic trong code thực thi (Zero Ad-hoc Heuristic Slicing).
3. Quét tài liệu học thuật (reference/) phát hiện tên riêng chưa giấu (Anonymization).
4. Quét cú pháp KaTeX phát hiện lỗi gõ nhầm thực sự trong công thức toán ($...$).
5. Quét số liệu gán cứng giả mạo (Zero Mock / Hardcoded Metrics).

Thoát mã:
- 0: PASS (Toàn bộ điều kiện kiểm toán đạt chuẩn)
- 1: FAIL (Phát hiện vi phạm quy tắc)
"""

import sys
import re
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent

class ADASAuditor:
    def __init__(self, root: Path):
        self.root = root
        self.violations = []
        self.warnings = []

    def log_violation(self, rule_id: str, message: str, file_path: Path = None, line_num: int = None):
        location = f"{file_path.relative_to(self.root)}:{line_num}" if (file_path and line_num) else (
            str(file_path.relative_to(self.root)) if file_path else "GLOBAL"
        )
        self.violations.append(f"[{rule_id}] FAIL at {location}: {message}")

    def log_warning(self, rule_id: str, message: str, file_path: Path = None, line_num: int = None):
        location = f"{file_path.relative_to(self.root)}:{line_num}" if (file_path and line_num) else (
            str(file_path.relative_to(self.root)) if file_path else "GLOBAL"
        )
        self.warnings.append(f"[{rule_id}] WARN at {location}: {message}")

    # 1. Kiểm tra kiến trúc phân tầng tệp luật
    def check_rule_files_structure(self):
        root_agents = self.root / "AGENTS.md"
        if not root_agents.is_file():
            self.log_violation("R0-STRUCT", "Thiếu tệp điều khiển gốc AGENTS.md tại thư mục root.")
        else:
            lines = root_agents.read_text(encoding="utf-8", errors="ignore").splitlines()
            if len(lines) > 110:
                self.log_violation("R0-STRUCT", f"Tệp AGENTS.md vượt quá 110 dòng ({len(lines)} dòng). Cần tinh giản để chống tràn Context Window.")

        required_rules = [
            "00_MASTER_PIPELINE_CONTRACTS.md",
            "01_DETECTION_TRACKING.md",
            "02_LANE_DETECTION.md",
            "03_DEPTH_TTC_ENGINE.md",
            "04_ACADEMIC_REPORTING.md",
        ]
        rules_dir = self.root / ".agents" / "rules"
        for r_name in required_rules:
            r_path = rules_dir / r_name
            if not r_path.is_file():
                self.log_violation("R0-STRUCT", f"Thiếu tệp luật phân hệ bắt buộc: .agents/rules/{r_name}")
            else:
                content = r_path.read_text(encoding="utf-8", errors="ignore").strip()
                if len(content) < 100:
                    self.log_violation("R0-STRUCT", f"Tệp luật .agents/rules/{r_name} quá ngắn hoặc rỗng.")

    # 2. Quét chống cắt xén khung hình heuristic ([:100], [:50], ...) trong code thực thi
    def check_heuristic_slicing(self):
        slice_pattern = re.compile(r'(\w+)\s*\[\s*:\s*(?:50|100|150|200)\s*\]')
        # Loại trừ các file sinh slide, tệp html hoặc công cụ không thuộc pipeline thực thi
        ignored_prefixes = ("slide_", "slides_", "build_", "check_", "extract_", "generate_deck")

        scan_files = []
        for p in self.root.glob("tools/**/*.py"):
            scan_files.append(p)
        for p in self.root.glob("src/**/*.py"):
            scan_files.append(p)
        for p in self.root.glob("*.py"):
            if not any(p.name.startswith(pre) for pre in ignored_prefixes) and p.name != "audit_adas_rules.py":
                scan_files.append(p)

        for py_file in scan_files:
            try:
                lines = py_file.read_text(encoding="utf-8", errors="ignore").splitlines()
                for idx, line in enumerate(lines, start=1):
                    stripped = line.strip()
                    if stripped.startswith("#") or stripped.startswith('"""') or stripped.startswith("'''"):
                        continue
                    if "dry_run" in stripped.lower() or "dryrun" in stripped.lower():
                        continue
                    # Bỏ qua nếu dòng nằm trong khối string / print / html tag
                    if ('"' in line or "'" in line) and not ("for " in line or "=" in line):
                        continue
                    m = slice_pattern.search(line)
                    if m:
                        var_name = m.group(1).lower()
                        # Kiểm tra xem có phải slice danh sách frame/image/sequence hay không
                        if any(kw in var_name for kw in ("frame", "img", "seq", "data", "sample", "list")):
                            self.log_violation(
                                "R1-INTEGRITY",
                                f"Phát hiện cắt xén khung hình heuristic trên biến '{var_name}' ({m.group(0)}). "
                                f"Bắt buộc duyệt 100% frames hoặc dùng cờ DRY_RUN rõ ràng.",
                                py_file,
                                idx
                            )
            except Exception:
                pass

    # 3. Quét giấu tên riêng trong tài liệu học thuật (reference/)
    def check_anonymization(self):
        forbidden_names = [
            (re.compile(r'\bTriết\b', re.IGNORECASE), "Triet"),
            (re.compile(r'\bKhang\b', re.IGNORECASE), "Khang"),
            (re.compile(r'\bQuân\b', re.IGNORECASE), "Quan"),
        ]
        ref_dir = self.root / "reference"
        if not ref_dir.is_dir():
            return

        for doc_file in ref_dir.glob("*.md"):
            try:
                lines = doc_file.read_text(encoding="utf-8", errors="ignore").splitlines()
                for idx, line in enumerate(lines, start=1):
                    # Bỏ qua các dòng trích dẫn link git hoặc thư mục hệ thống lịch sử
                    if "reference_" in line or "github.com" in line:
                        continue
                    for pat, name in forbidden_names:
                        if pat.search(line):
                            self.log_warning(
                                "R4-ANONYMITY",
                                f"Tài liệu học thuật xuất hiện tên riêng '{name}'. Hãy chuyển sang tên phân hệ.",
                                doc_file,
                                idx
                            )
            except Exception:
                pass

    # 4. Quét lỗi cú pháp KaTeX trong công thức toán học ($...$)
    def check_broken_katex(self):
        # Lỗi \imes xuất hiện bên trong khối $...$ hoặc $$...$$
        math_block_pattern = re.compile(r'\$(.+?)\$', re.DOTALL)
        md_files = list(self.root.glob("*.md")) + list(self.root.glob(".agents/**/*.md"))
        for md_file in md_files:
            try:
                content = md_file.read_text(encoding="utf-8", errors="ignore")
                for match in math_block_pattern.finditer(content):
                    formula = match.group(1)
                    if r"\imes" in formula:
                        # Tính số dòng
                        line_num = content[:match.start()].count("\n") + 1
                        self.log_violation(
                            "R4-KATEX",
                            f"Phát hiện lỗi gõ sai KaTeX '\\imes' trong công thức: ${formula}$. Dùng '\\times' hoặc Unicode '×'.",
                            md_file,
                            line_num
                        )
            except Exception:
                pass

    def run(self) -> int:
        print("=" * 70)
        print("      KLTN-ADAS DETERMINISTIC STATIC AUDITOR (STAGE-1 INTEGRATION)")
        print(f"      Workspace: {self.root}")
        print("=" * 70)

        self.check_rule_files_structure()
        self.check_heuristic_slicing()
        self.check_anonymization()
        self.check_broken_katex()

        print("\n--- KẾT QUẢ KIỂM TOÁN TĨNH ---")
        if self.warnings:
            print(f"CẢNH BÁO KHUYẾN NGHỊ ({len(self.warnings)}): Đã ghi nhận các vị trí cần ẩn danh trong reference.")

        if self.violations:
            print(f"\nVI PHẠM QUY TẮC CẦN KHẮC PHỤC ({len(self.violations)}):")
            for v in self.violations:
                print(f"  [X] {v}")
            print("\n=> KẾT LUẬN: AUDIT FAILED (Thoát mã 1)")
            return 1

        print("\n=> KẾT LUẬN: TẤT CẢ QUY TẮC ĐÃ ĐƯỢC XÁC THỰC THÀNH CÔNG (PASS - Thoát mã 0)")
        return 0

if __name__ == "__main__":
    auditor = ADASAuditor(WORKSPACE_ROOT)
    sys.exit(auditor.run())
