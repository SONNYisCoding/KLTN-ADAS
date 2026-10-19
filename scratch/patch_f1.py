from pathlib import Path

target = Path(r"e:\KLTN-ADAS\reference_quan\THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md")
lines = target.read_text(encoding="utf-8").splitlines(keepends=True)

for i, l in enumerate(lines):
    if "F1-Score Line IoU" in l:
        print(f"Found at line {i+1}: {repr(l)}")
        lines[i] = (
            '    f1_disp = ufld_f1_report if isinstance(ufld_f1_report, str) else f"{ufld_f1:.2f}%"\n'
            '    print(f"    - F1-Score Line IoU: {f1_disp}.")\n'
        )
        break

target.write_text("".join(lines), encoding="utf-8")
print("DONE")
