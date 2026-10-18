import zipfile
import json
import os
import hashlib
import sys
from pathlib import Path

def main():
    if sys.platform == "win32":
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

    zip_path = Path(r"e:\KLTN_ADAS_ARTIFACT\artifacts_khang_independent_pipeline.zip")
    print("=== 1. TỔNG QUAN TỆP NÉN BÀN GIAO ===")
    sz = zip_path.stat().st_size
    print(f"Path: {zip_path}")
    print(f"Size: {sz:,} bytes ({sz / 1024 / 1024:.2f} MB)")

    with open(zip_path, "rb") as f:
        h = hashlib.sha256(f.read()).hexdigest()
    print(f"SHA256: {h}")

    with zipfile.ZipFile(zip_path, "r") as zf:
        infolist = zf.infolist()
        print(f"\n=== 2. DANH MỤC CÁC TỆP TIN TRONG GÓI BÀN GIAO ({len(infolist)} files) ===")
        for info in infolist:
            print(f"  • {info.filename:<48} | Size: {info.file_size:>10,} bytes | Comp: {info.compress_size:>10,} bytes")

        print("\n=== 3. NỘI DUNG RUN_MANIFEST.JSON ===")
        if "run_manifest.json" in zf.namelist():
            manifest = json.loads(zf.read("run_manifest.json").decode("utf-8"))
            print(json.dumps(manifest, indent=2, ensure_ascii=False))

        print("\n=== 4. NỘI DUNG PIPELINE_REPLAY_SUMMARY.JSON ===")
        if "pipeline_replay_summary.json" in zf.namelist():
            rep_sum = json.loads(zf.read("pipeline_replay_summary.json").decode("utf-8"))
            print(json.dumps(rep_sum, indent=2, ensure_ascii=False))

        print("\n=== 5. NỘI DUNG DEPTH_STANDALONE_SUMMARY.JSON ===")
        if "depth_standalone_summary.json" in zf.namelist():
            dep_sum = json.loads(zf.read("depth_standalone_summary.json").decode("utf-8"))
            print(json.dumps(dep_sum, indent=2, ensure_ascii=False))

        print("\n=== 6. NỘI DUNG KITTI_DEPTH_TTC_QUANTITATIVE_BENCHMARK.JSON ===")
        if "kitti_depth_ttc_quantitative_benchmark.json" in zf.namelist():
            kitti_quant = json.loads(zf.read("kitti_depth_ttc_quantitative_benchmark.json").decode("utf-8"))
            print(json.dumps(kitti_quant, indent=2, ensure_ascii=False))

        print("\n=== 7. NỘI DUNG ORACLE_VS_PREDICTED_BENCHMARK.JSON ===")
        if "oracle_vs_predicted_benchmark.json" in zf.namelist():
            oracle_sum = json.loads(zf.read("oracle_vs_predicted_benchmark.json").decode("utf-8"))
            print(json.dumps(oracle_sum, indent=2, ensure_ascii=False))

        print("\n=== 8. MẪU DÒNG CCD_STRESS_TEST_REPORT.CSV ===")
        if "ccd_stress_test_report.csv" in zf.namelist():
            csv_lines = zf.read("ccd_stress_test_report.csv").decode("utf-8").strip().split("\n")
            print(f"Total lines: {len(csv_lines)}")
            for l in csv_lines[:5]:
                print("  ", l)

        print("\n=== 9. MẪU DÒNG PIPELINE_REPLAY_FRAMES.CSV / JSONL ===")
        if "pipeline_replay_frames.csv" in zf.namelist():
            csv_lines = zf.read("pipeline_replay_frames.csv").decode("utf-8").strip().split("\n")
            print(f"Total CSV frame records: {len(csv_lines)-1}")
            for l in csv_lines[:4]:
                print("  ", l)

        print("\n=== 10. KIỂM TRA FILE VIDEO KHANG_INDEPENDENT_PIPELINE_DEMO.MP4 ===")
        if "khang_independent_pipeline_demo.mp4" in zf.namelist():
            vid_info = zf.getinfo("khang_independent_pipeline_demo.mp4")
            print(f"Video file exists! Size: {vid_info.file_size:,} bytes ({vid_info.file_size / 1024 / 1024:.2f} MB)")

if __name__ == "__main__":
    main()
