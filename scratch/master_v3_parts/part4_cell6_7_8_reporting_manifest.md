### CELL 6: Báo Cáo Định Lượng & Biểu Đồ Phân Rã Độ Trễ Thực Đo 100% (Zero Hardcode)
```python
# ==============================================================================
# CELL 6: BÁO CÁO ĐỊNH LƯỢNG & BIỂU ĐỒ PHÂN RÃ ĐỘ TRỄ TỪ KẾT QUẢ THỰC ĐO 100%
# ==============================================================================
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

print("=" * 90)
print(f"📊 [CELL 6] TỔNG HỢP CHỈ SỐ THỰC ĐO 100% — KỊCH BẢN {ACTIVE_CASE} ({len(replay_records)} FRAMES)")
print("=" * 90)

if not replay_records:
    raise RuntimeError("[CELL 6 FAIL-FAST] Không có bản ghi replay_records nào từ Cell 5 để tổng hợp!")

# 1. Thống kê độ trễ bóc tách 6 thành phần từ dữ liệu thực đo (tuyệt đối không hardcode)
comp_keys = ["det", "byt", "dep", "ttc", "lan", "fus", "total_ai"]
latency_stats = {}
for k in comp_keys:
    vals = [float(r["timing_ms"][k]) for r in replay_records]
    latency_stats[k] = {
        "mean_ms": round(float(np.mean(vals)), 3),
        "p95_ms": round(float(np.percentile(vals, 95)), 3),
        "max_ms": round(float(np.max(vals)), 3)
    }

# 2. Thống kê sự kiện an toàn (FCW ISO 15623, LDW ISO 17361 & Ngữ cảnh 1+3 -> 2)
n_frames = len(replay_records)
n_fcw_crit = sum(1 for r in replay_records if r["fcw"]["risk_level"] == "CRITICAL_BRAKE")
n_fcw_caut = sum(1 for r in replay_records if r["fcw"]["risk_level"] == "CAUTION")
n_ldw_warn = sum(1 for r in replay_records if r["ldw"]["alert"])
n_ldw_stby = sum(1 for r in replay_records if r["ldw"]["status"] == "STANDBY")
n_inter = sum(1 for r in replay_records if r["road_context"]["is_intersection_open"])
n_narrow = sum(1 for r in replay_records if r["road_context"]["is_narrow_street"])
abs_offsets = [abs(float(r["ldw"]["lateral_offset_meters"])) for r in replay_records]
mean_abs_offset_m = round(float(np.mean(abs_offsets)), 3) if abs_offsets else 0.0

# Đánh giá đạt/chưa đạt ngân sách thời gian thực động hoàn toàn từ số liệu thực đo
realtime_budget_pass = bool(latency_stats["total_ai"]["mean_ms"] <= 35.0)
SUMMARY_METRICS = {
    "active_case": ACTIVE_CASE,
    "fusion_mode": CURRENT_CONFIG["fusion_mode"],
    "dry_run": bool(DRY_RUN),
    "total_frames": n_frames,
    "mean_ai_latency_ms": latency_stats["total_ai"]["mean_ms"],
    "p95_ai_latency_ms": latency_stats["total_ai"]["p95_ms"],
    "mean_ai_fps": round(1000.0 / max(0.001, latency_stats["total_ai"]["mean_ms"]), 2),
    "peak_vram_mb": round(float(PEAK_VRAM_MB), 2),
    "realtime_budget_le_35ms": realtime_budget_pass,
    "latency_breakdown_ms": latency_stats,
    "safety_events": {
        "fcw_critical_frames": n_fcw_crit,
        "fcw_caution_frames": n_fcw_caut,
        "ldw_warning_frames": n_ldw_warn,
        "ldw_standby_frames": n_ldw_stby,
        "mean_abs_lateral_offset_m": mean_abs_offset_m,
        "intersection_open_frames": n_inter,
        "narrow_corridor_frames": n_narrow
    }
}

SUMMARY_JSON_PATH = RUN_DIR / f"summary_metrics_{ACTIVE_CASE.lower()}.json"
SUMMARY_JSON_PATH.write_text(json.dumps(SUMMARY_METRICS, indent=2, ensure_ascii=False), encoding="utf-8")

# 3. Xuất bảng CSV độ trễ từng khung hình phục vụ phân tích thống kê & báo cáo KLTN
CSV_PATH = RUN_DIR / f"per_frame_latency_{ACTIVE_CASE.lower()}.csv"
with open(CSV_PATH, "w", newline="", encoding="utf-8") as fc:
    writer = csv.writer(fc)
    writer.writerow(["frame_id", "sequence", "det_ms", "byt_ms", "dep_ms", "ttc_ms", "lan_ms", "fus_ms", "total_ai_ms", "fcw_risk", "ldw_status", "free_space_m"])
    for r in replay_records:
        t = r["timing_ms"]
        writer.writerow([
            r["frame_id"], r["sequence"], t["det"], t["byt"], t["dep"], t["ttc"], t["lan"], t["fus"], t["total_ai"],
            r["fcw"]["risk_level"], r["ldw"]["status"], r["road_context"]["free_space_width_m"]
        ])

# 4. Vẽ biểu đồ phân rã độ trễ thực đo (Mean vs P95)
CHART_PATH = RUN_DIR / "visualizations" / f"latency_breakdown_{ACTIVE_CASE.lower()}.png"
labels = ["Det", "ByT", "Depth", "TTC", "Lane", "Fusion"]
means = [latency_stats[k]["mean_ms"] for k in ["det", "byt", "dep", "ttc", "lan", "fus"]]
p95s = [latency_stats[k]["p95_ms"] for k in ["det", "byt", "dep", "ttc", "lan", "fus"]]

fig, ax = plt.subplots(figsize=(9, 4.5), dpi=130)
x_idx = np.arange(len(labels))
w_bar = 0.36
ax.bar(x_idx - w_bar / 2, means, w_bar, label="Mean (ms)", color="#2563eb")
ax.bar(x_idx + w_bar / 2, p95s, w_bar, label="P95 (ms)", color="#f59e0b")
ax.set_xticks(x_idx)
ax.set_xticklabels(labels)
ax.set_ylabel("Latency (ms)")
ax.set_title(f"Measured Subsystem Latency Breakdown — {ACTIVE_CASE} (Total Mean: {SUMMARY_METRICS['mean_ai_latency_ms']:.2f} ms | {SUMMARY_METRICS['mean_ai_fps']:.1f} FPS)")
ax.grid(axis="y", linestyle="--", alpha=0.4)
ax.legend()
plt.tight_layout()
plt.savefig(CHART_PATH)
plt.close(fig)

print(f"  • AI E2E Mean / P95   : {SUMMARY_METRICS['mean_ai_latency_ms']:.2f} ms / {SUMMARY_METRICS['p95_ai_latency_ms']:.2f} ms ({SUMMARY_METRICS['mean_ai_fps']:.1f} FPS)")
print(f"  • Peak GPU VRAM       : {SUMMARY_METRICS['peak_vram_mb']:.1f} MB | Ngân sách <= 35ms: {'ĐẠT' if realtime_budget_pass else 'CHƯA ĐẠT'}")
print(f"  • Phân rã Mean (ms)   : Det={means[0]:.2f} | ByT={means[1]:.2f} | Dep={means[2]:.2f} | TTC={means[3]:.2f} | Lan={means[4]:.2f} | Fus={means[5]:.2f}")
print(f"  • Sự kiện An toàn     : FCW_CRIT={n_fcw_crit} | FCW_CAUT={n_fcw_caut} | LDW_WARN={n_ldw_warn} | LDW_STANDBY={n_ldw_stby}")
print(f"  • Ngữ cảnh 1+3 -> 2   : Giao lộ mở rộng={n_inter} frames | Hành lang co ngót={n_narrow} frames | Mean |Offset|={mean_abs_offset_m:.3f}m")
print(f"🎉 [CELL 6 SUCCESS] Đã xuất báo cáo JSON, CSV và biểu đồ tại: {CHART_PATH.name}")
```

---

### CELL 7: Xuất Chứng Thực Tái Lập (`run_manifest.json` 16 Trường) & Niêm Phong `SHA256SUMS.txt`
```python
# ==============================================================================
# CELL 7: XUẤT RUN_MANIFEST.JSON (CONTRACT V1.0.0) & NIÊM PHONG SHA256SUMS.TXT
# ==============================================================================
from datetime import datetime, timezone

print("=" * 90)
print(f"🔐 [CELL 7] TẠO CHỨNG THỰC TÁI LẬP RUN_MANIFEST V1.0.0 & NIÊM PHONG SHA-256 ({ACTIVE_CASE})")
print("=" * 90)


def calculate_sha256(filepath: Path) -> str:
    """Tính mã băm SHA-256 chuẩn 64 ký tự cho tệp bất kỳ theo buffer 1 MB."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while True:
            chunk = f.read(1048576)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


# 1. Băm kiểm chứng các tệp trọng số đã dùng
model_provenance = {}
for sub_k, m_path in ACTIVE_MODEL_PATHS.items():
    if m_path and m_path.is_file():
        model_provenance[sub_k] = {
            "path": str(m_path),
            "size_mb": round(m_path.stat().st_size / (1024 ** 2), 2),
            "sha256": calculate_sha256(m_path)
        }
    else:
        model_provenance[sub_k] = {"path": str(m_path), "size_mb": 0.0, "sha256": None}

# 2. Khởi tạo RunManifest v1.0.0 đầy đủ 16 trường siêu dữ liệu bắt buộc
deliverable_files = sorted([
    p for p in [JSONL_PATH, SUMMARY_JSON_PATH, CSV_PATH, CHART_PATH, FINAL_MP4_PATH]
    if p is not None and p.is_file()
])

RUN_MANIFEST = {
    "schema_version": "1.0.0",
    "pipeline_version": "master_integrated_v3.0_cascaded_synergistic",
    "run_id": f"master_{ACTIVE_CASE.lower()}_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}",
    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "active_case": ACTIVE_CASE,
    "case_description": CURRENT_CONFIG["desc"],
    "fusion_mode": CURRENT_CONFIG["fusion_mode"],
    "dry_run": bool(DRY_RUN),
    "global_seed": int(GLOBAL_SEED),
    "sequences": list(ACTIVE_SEQUENCES),
    "total_frames_evaluated": int(SUMMARY_METRICS["total_frames"]),
    "hardware_device": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU",
    "peak_vram_mb": SUMMARY_METRICS["peak_vram_mb"],
    "mean_ai_latency_ms": SUMMARY_METRICS["mean_ai_latency_ms"],
    "mean_ai_fps": SUMMARY_METRICS["mean_ai_fps"],
    "model_provenance": model_provenance,
    "deliverables": [str(p.relative_to(RUN_DIR).as_posix()) for p in deliverable_files]
}

MANIFEST_PATH = RUN_DIR / "run_manifest.json"
MANIFEST_PATH.write_text(json.dumps(RUN_MANIFEST, indent=2, ensure_ascii=False), encoding="utf-8")

# 3. Sinh bảng mã băm SHA256SUMS.txt niêm phong toàn vẹn toàn bộ deliverables + run_manifest.json
SHA_PATH = RUN_DIR / "SHA256SUMS.txt"
sha_lines = []
for f_p in deliverable_files + [MANIFEST_PATH]:
    rel = f_p.relative_to(RUN_DIR).as_posix()
    sha_lines.append(f"{calculate_sha256(f_p)}  {rel}\n")
SHA_PATH.write_text("".join(sha_lines), encoding="utf-8")

print(f"  • Đã xuất RunManifest v1.0.0 : {MANIFEST_PATH.name} ({len(RUN_MANIFEST)} trường)")
print(f"  • Đã niêm phong SHA256SUMS   : {SHA_PATH.name} ({len(sha_lines)} tệp tin)")
print("🎉 [CELL 7 SUCCESS] Toàn bộ kết quả thực nghiệm đã được chứng thực tái lập 100%!")
```

---

### CELL 8: Đóng Gói Deliverables (`artifacts_master_{ACTIVE_CASE}.zip`) & Kiểm Kê Tự Động
```python
# ==============================================================================
# CELL 8: ĐÓNG GÓI DELIVERABLES THÀNH TỆP ZIP & KIỂM KÊ NGHIỆM THU CUỐI CÙNG
# ==============================================================================
import zipfile

print("=" * 90)
print(f"📦 [CELL 8] ĐÓNG GÓI DELIVERABLES & KIỂM KÊ NGHIỆM THU — {ACTIVE_CASE}")
print("=" * 90)

ZIP_PATH = WORKSPACE / f"artifacts_master_{ACTIVE_CASE.lower()}.zip"
files_to_pack = sorted([p for p in RUN_DIR.rglob("*") if p.is_file()])

if not files_to_pack:
    raise RuntimeError(f"[CELL 8 FAIL-FAST] Thư mục {RUN_DIR} không có tệp kết quả nào để đóng gói!")

with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for f_p in files_to_pack:
        arcname = f_p.relative_to(RUN_DIR).as_posix()
        zf.write(f_p, arcname=arcname)

print(f"[CELL 8] Đã đóng gói {len(files_to_pack)} tệp vào: {ZIP_PATH.resolve()}")
print(f"[CELL 8] Tổng dung lượng gói nén: {ZIP_PATH.stat().st_size / (1024 ** 2):.2f} MB\n")
print("📋 Bảng kiểm kê tệp trong gói nghiệm thu:")
for f_p in files_to_pack:
    rel = f_p.relative_to(RUN_DIR).as_posix()
    sz_kb = f_p.stat().st_size / 1024.0
    print(f"  • {rel:<55} ({sz_kb:8.1f} KB)")

print("\n🎉 [CELL 8 SUCCESS] HOÀN TẤT TOÀN BỘ MASTER INTEGRATED PIPELINE V3.0!")
```
