#!/usr/bin/env python3
"""
kaggle_probe_k0.py — Cell thăm dò thực nghiệm K0 trên Kaggle GPU (Tesla T4)
===========================================================================
Mục tiêu (chạy độc lập trong 1 Cell duy nhất trên Kaggle, ~2–4 phút):
1. Kiểm kê môi trường thực tế: Python, PyTorch, CUDA, cuDNN, các phiên bản wheel
   `tensorrt` (10.x vs 11.x) và `onnxruntime-gpu` khả dụng cho Python hiện hành.
2. Thăm dò Phân hệ 1 (`best.pt` YOLOv10s):
   - Đối chiếu 6 khung KITTI thật (gồm khung người đi xe đạp kích hoạt FCW CAUTION ở Seq 0000)
     giữa chuẩn v5.2 (`YOLO.predict`) với:
     + Nhánh `one2one` (`end2end=True`, vuông 640x640 & chữ nhật 224x640)
     + Nhánh `one2many + NMS` (`nms=True`, vuông 640x640)
   - Đo tốc độ thực tế trên TensorRT Native (`STRONGLY_TYPED`) và ORT-CUDA (`HEURISTIC`).
3. Thăm dò Phân hệ 3 (`DepthAnythingV2 ViT-S` 154x518):
   - Đo sai số thực tế (`MAE`, `P99`, `NaN`) trên 6 khung KITTI thật và tốc độ suy luận giữa
     PyTorch AMP v5.2, TensorRT Native (FP16-Mixed / FP16-SafeMatMul / FP32) và ORT-CUDA (`HEURISTIC`).
4. Thăm dò Phân hệ 2 (`StandaloneUFLDv2 R18` 320x1600):
   - Xuất trực tiếp đồ thị Mixed-FP16 (giữ `LayerNorm(4000)` ở FP32, giảm ~50% dung lượng tệp .onnx),
     kiểm tra sai lệch tọa độ vạch sơn (`mean_dx_px`, `p99_dx_px`) và tốc độ trên TensorRT / ORT-CUDA.
"""

import gc
import inspect
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
import torch
import torch.nn as nn
import torchvision.models as tv_models

print("=" * 92)
print("🔬 [K0 PROBE] BẮT ĐẦU THĂM DÒ THỰC NGHIỆM MÔI TRƯỜNG & HẬU CẦN TĂNG TỐC KAGGLE")
print("=" * 92)

PROBE_SUMMARY: Dict[str, Any] = {"env": {}, "det": {}, "depth": {}, "lane": {}}
WORK_DIR = Path("/kaggle/working/k0_probe") if os.path.exists("/kaggle") else Path("./scratch_k0_probe")
if WORK_DIR.exists():
    shutil.rmtree(WORK_DIR, ignore_errors=True)
WORK_DIR.mkdir(parents=True, exist_ok=True)


# ==============================================================================
# 1. KIỂM KÊ MÔI TRƯỜNG, WHEEL PYPI & CÀI ĐẶT GÓI TĂNG TỐC
# ==============================================================================
def run_cmd_capture(cmd: List[str], timeout_s: int = 25) -> str:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_s)
        out = (r.stdout or "") + ("\n" + r.stderr if r.stderr else "")
        return out.strip()
    except Exception as exc:
        return f"ERR: {exc}"


has_cuda = torch.cuda.is_available()
gpu_name = torch.cuda.get_device_name(0) if has_cuda else "CPU"
sm_cap = torch.cuda.get_device_capability(0) if has_cuda else (0, 0)
free_b0, total_b0 = torch.cuda.mem_get_info(0) if has_cuda else (0, 0)

PROBE_SUMMARY["env"] = {
    "python": sys.version.split()[0],
    "torch": torch.__version__,
    "torch_cuda": torch.version.cuda,
    "cudnn": torch.backends.cudnn.version() if has_cuda else None,
    "gpu": gpu_name,
    "sm": f"{sm_cap[0]}.{sm_cap[1]}",
    "total_vram_mb": round(total_b0 / (1024 ** 2), 1),
}
print("[K0.1] Môi trường cơ sở:", json.dumps(PROBE_SUMMARY["env"], ensure_ascii=False))

for pkg_q in ("tensorrt", "tensorrt-cu12", "tensorrt-cu13", "onnxruntime-gpu"):
    idx_out = run_cmd_capture([sys.executable, "-m", "pip", "index", "versions", pkg_q], timeout_s=20)
    first_line = next((ln for ln in idx_out.splitlines() if "Available versions:" in ln or "LATEST:" in ln or "ERROR:" in ln), idx_out[:180])
    print(f"  • PyPI [{pkg_q:<15}]: {first_line[:180]}")
    PROBE_SUMMARY["env"][f"pypi_{pkg_q}"] = first_line[:240]

for mod_name, pip_name in [
    ("onnx", "onnx"),
    ("onnxruntime", "onnxruntime-gpu"),
    ("tensorrt", "tensorrt"),
    ("ultralytics", "ultralytics"),
]:
    try:
        __import__(mod_name)
    except ImportError:
        print(f"  ⏳ Đang cài đặt {pip_name}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", pip_name])

import onnx
import onnxruntime as ort
import tensorrt as trt
import ultralytics
from ultralytics import YOLO

PROBE_SUMMARY["env"].update({
    "onnx": onnx.__version__,
    "ort": ort.__version__,
    "ort_providers": ort.get_available_providers(),
    "tensorrt": trt.__version__,
    "ultralytics": ultralytics.__version__,
    "trt_has_strongly_typed": bool(hasattr(trt, "NetworkDefinitionCreationFlag") and hasattr(trt.NetworkDefinitionCreationFlag, "STRONGLY_TYPED")),
    "trt_has_weak_fp16": bool(hasattr(trt, "BuilderFlag") and hasattr(trt.BuilderFlag, "FP16")),
})
print("[K0.1] Runtime đã nạp:", json.dumps({k: PROBE_SUMMARY["env"][k] for k in ("onnx", "ort", "ort_providers", "tensorrt", "ultralytics", "trt_has_strongly_typed", "trt_has_weak_fp16")}, ensure_ascii=False))


# ==============================================================================
# 2. ĐỊNH VỊ TRỌNG SỐ & 6 KHUNG HÌNH KITTI THẬT (CÓ NGƯỜI ĐI XE ĐẠP SEQ 0000)
# ==============================================================================
def find_first(cands: List[Path]) -> Optional[Path]:
    for p in cands:
        if p.exists():
            return p.resolve()
    return None


det_pt = find_first([
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-trained-artifacts/yolov10s_confirm_seed17/weights/best.pt"),
    Path("/kaggle/input/kltn-adas-trained-artifacts/yolov10s_confirm_seed17/weights/best.pt"),
])
depth_pth = find_first([
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models/kltn-adas-baseline-models/depth_anything_v2_metric_vkitti_vits.pth"),
    Path("/kaggle/input/kltn-adas-baseline-models/kltn-adas-baseline-models/depth_anything_v2_metric_vkitti_vits.pth"),
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models/depth_anything_v2_metric_vkitti_vits.pth"),
    Path("/kaggle/input/kltn-adas-baseline-models/depth_anything_v2_metric_vkitti_vits.pth"),
])
lane_pth = find_first([
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models/kltn-adas-baseline-models/culane_res18.pth"),
    Path("/kaggle/input/kltn-adas-baseline-models/kltn-adas-baseline-models/culane_res18.pth"),
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-baseline-models/culane_res18.pth"),
    Path("/kaggle/input/kltn-adas-baseline-models/culane_res18.pth"),
])
depth_repo = find_first([
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-depth-anything-v2-source/Depth-Anything-V2"),
    Path("/kaggle/input/kltn-adas-depth-anything-v2-source/Depth-Anything-V2"),
])
if depth_repo is not None:
    m_dir = depth_repo / "metric_depth"
    sys.path.insert(0, str((m_dir if m_dir.exists() else depth_repo).resolve()))

kitti_root = find_first([
    Path("/kaggle/input/datasets/sonnyiscoding/kltn-adas-integration-data/canonical/KITTI/Tracking/training/image_02"),
    Path("/kaggle/input/kltn-adas-integration-data/canonical/KITTI/Tracking/training/image_02"),
])
if not all([det_pt, depth_pth, lane_pth, kitti_root]):
    raise FileNotFoundError(f"Thiếu dataset đầu vào: det={det_pt}, depth={depth_pth}, lane={lane_pth}, kitti={kitti_root}")

PROBE_FRAME_SPECS = [
    ("0000", 0),    # Đầu chuỗi 0000
    ("0000", 30),   # Khung kích hoạt FCW CAUTION (cyclist/rider trong làn) ở v5.2
    ("0000", 37),   # Khung kích hoạt FCW CAUTION liên tiếp ở v5.2
    ("0001", 100),  # Vào cua Seq 0001
    ("0001", 242),  # Thoát cua Seq 0001
    ("0002", 30),   # Đứng yên Seq 0002
]
KITTI_SAMPLES: List[Tuple[str, np.ndarray]] = []
for seq_id, f_idx in PROBE_FRAME_SPECS:
    img_p = kitti_root / seq_id / f"{f_idx:06d}.png"
    if not img_p.is_file():
        img_p = kitti_root / seq_id / f"{f_idx:06d}.jpg"
    bgr = cv2.imread(str(img_p))
    if bgr is None:
        raise RuntimeError(f"Không đọc được ảnh KITTI: {img_p}")
    KITTI_SAMPLES.append((f"{seq_id}_{f_idx:06d}", bgr))
print(f"[K0.2] Đã nạp {len(KITTI_SAMPLES)} khung KITTI thực tế ({KITTI_SAMPLES[0][1].shape[1]}x{KITTI_SAMPLES[0][1].shape[0]}): {[x[0] for x in KITTI_SAMPLES]}")


# ==============================================================================
# 3. TIỆN ÍCH CHUNG: CHUYỂN MIXED-FP16 ONNX, CHẠY ĐO TENSORRT 10/11 & ORT-CUDA
# ==============================================================================
def vram_used_mb() -> float:
    if not torch.cuda.is_available():
        return 0.0
    free_b, total_b = torch.cuda.mem_get_info(0)
    return round((total_b - free_b) / (1024 ** 2), 1)


def export_onnx_fp32(model: nn.Module, dummy_in: torch.Tensor, out_path: Path, in_name: str = "input", out_name: str = "output") -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    kw: Dict[str, Any] = {
        "export_params": True,
        "opset_version": 17,
        "do_constant_folding": True,
        "input_names": [in_name],
        "output_names": [out_name],
    }
    if "dynamo" in inspect.signature(torch.onnx.export).parameters:
        kw["dynamo"] = False
    with torch.inference_mode():
        torch.onnx.export(model.eval(), dummy_in, str(out_path), **kw)
    return out_path


def convert_onnx_to_mixed_fp16(fp32_path: Path, fp16_path: Path, extra_block_ops: Tuple[str, ...] = ()) -> Path:
    from onnxruntime.transformers.float16 import DEFAULT_OP_BLOCK_LIST, convert_float_to_float16
    m = onnx.load(str(fp32_path))
    block_ops = sorted(set(DEFAULT_OP_BLOCK_LIST) | {"LayerNormalization", "Softmax", "ReduceMean", "Pow", "Sqrt", "Resize"} | set(extra_block_ops))
    m_fp16 = convert_float_to_float16(m, keep_io_types=True, op_block_list=block_ops)
    onnx.save(m_fp16, str(fp16_path))
    return fp16_path


def trt_dtype_to_torch(dt: Any) -> torch.dtype:
    if dt == trt.DataType.HALF:
        return torch.float16
    if dt == trt.DataType.INT32:
        return torch.int32
    if dt == trt.DataType.INT64:
        return torch.int64
    return torch.float32


class ProbeTRTRunner:
    """Runner TensorRT tương thích đồng thời TRT 10.x (Jetson/Win) và TRT 11.x (Kaggle STRONGLY_TYPED)."""
    def __init__(self, onnx_path: Path, workspace_mb: int = 1024) -> None:
        self.logger = trt.Logger(trt.Logger.WARNING)
        builder = trt.Builder(self.logger)
        flags = 0
        if hasattr(trt, "NetworkDefinitionCreationFlag"):
            if hasattr(trt.NetworkDefinitionCreationFlag, "STRONGLY_TYPED"):
                flags = 1 << int(trt.NetworkDefinitionCreationFlag.STRONGLY_TYPED)
            elif hasattr(trt.NetworkDefinitionCreationFlag, "EXPLICIT_BATCH"):
                flags = 1 << int(trt.NetworkDefinitionCreationFlag.EXPLICIT_BATCH)
        network = builder.create_network(flags)
        parser = trt.OnnxParser(network, self.logger)
        if not parser.parse_from_file(str(onnx_path)):
            errs = [str(parser.get_error(i)) for i in range(parser.num_errors)]
            raise RuntimeError("TRT OnnxParser failed: " + " | ".join(errs))
        cfg = builder.create_builder_config()
        cfg.set_memory_pool_limit(trt.MemoryPoolType.WORKSPACE, int(workspace_mb) * (1 << 20))
        plan = builder.build_serialized_network(network, cfg)
        if plan is None:
            raise RuntimeError("TRT build_serialized_network returned None")
        self.runtime = trt.Runtime(self.logger)
        self.engine = self.runtime.deserialize_cuda_engine(plan)
        self.context = self.engine.create_execution_context()
        self.in_name = ""
        self.out_names: List[str] = []
        for i in range(self.engine.num_io_tensors):
            tn = self.engine.get_tensor_name(i)
            if self.engine.get_tensor_mode(tn) == trt.TensorIOMode.INPUT:
                self.in_name = tn
                self.in_dtype = trt_dtype_to_torch(self.engine.get_tensor_dtype(tn))
            else:
                self.out_names.append(tn)
        self.out_name = self.out_names[0]
        self.out_shape = tuple(int(d) for d in self.engine.get_tensor_shape(self.out_name))
        self.out_dtype = trt_dtype_to_torch(self.engine.get_tensor_dtype(self.out_name))

    def infer(self, x_gpu: torch.Tensor) -> torch.Tensor:
        inp = x_gpu.to(dtype=self.in_dtype).contiguous()
        out_t = torch.empty(self.out_shape, device=inp.device, dtype=self.out_dtype)
        self.context.set_tensor_address(self.in_name, int(inp.data_ptr()))
        self.context.set_tensor_address(self.out_name, int(out_t.data_ptr()))
        ok = self.context.execute_async_v3(int(torch.cuda.current_stream().cuda_stream))
        if not ok:
            raise RuntimeError("TRT execute_async_v3 returned False")
        return out_t


class ProbeORTRunner:
    """Runner ORT-CUDA với tuỳ chọn cudnn_conv_algo_search tách biệt & IO-Binding zero-copy."""
    def __init__(self, onnx_path: Path, algo_search: str = "HEURISTIC") -> None:
        opts = ort.SessionOptions()
        opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        providers = [
            ("CUDAExecutionProvider", {
                "device_id": 0,
                "cudnn_conv_algo_search": algo_search,
                "do_copy_in_default_stream": True,
            }),
            "CPUExecutionProvider",
        ]
        self.session = ort.InferenceSession(str(onnx_path), sess_options=opts, providers=providers)
        self.active_ep = self.session.get_providers()[0]
        in_meta = self.session.get_inputs()[0]
        out_meta = self.session.get_outputs()[0]
        self.in_name = in_meta.name
        self.out_name = out_meta.name
        self.in_fp16 = "float16" in str(in_meta.type)
        self.out_fp16 = "float16" in str(out_meta.type)
        self.out_shape = tuple(out_meta.shape)
        self.static_out = all(isinstance(d, int) and d > 0 for d in self.out_shape)

    def infer(self, x_gpu: torch.Tensor) -> torch.Tensor:
        in_dt_t = torch.float16 if self.in_fp16 else torch.float32
        in_dt_np = np.float16 if self.in_fp16 else np.float32
        inp = x_gpu.to(dtype=in_dt_t).contiguous()
        io_b = self.session.io_binding()
        io_b.bind_input(self.in_name, "cuda", 0, in_dt_np, tuple(inp.shape), int(inp.data_ptr()))
        torch.cuda.current_stream().synchronize()
        if self.static_out:
            out_dt_t = torch.float16 if self.out_fp16 else torch.float32
            out_dt_np = np.float16 if self.out_fp16 else np.float32
            out_t = torch.empty(self.out_shape, device=inp.device, dtype=out_dt_t)
            io_b.bind_output(self.out_name, "cuda", 0, out_dt_np, self.out_shape, int(out_t.data_ptr()))
            self.session.run_with_iobinding(io_b)
            return out_t
        io_b.bind_output(self.out_name, "cuda", 0)
        self.session.run_with_iobinding(io_b)
        return torch.from_numpy(io_b.get_outputs()[0].numpy()).to(inp.device)


def bench_callable(fn, warmup: int = 12, iters: int = 35) -> Dict[str, float]:
    for _ in range(warmup):
        _ = fn()
    torch.cuda.synchronize()
    times_ms: List[float] = []
    for _ in range(iters):
        torch.cuda.synchronize()
        t0 = time.perf_counter()
        _ = fn()
        torch.cuda.synchronize()
        times_ms.append((time.perf_counter() - t0) * 1000.0)
    arr = np.array(times_ms, dtype=np.float64)
    return {
        "median_ms": round(float(np.median(arr)), 3),
        "mean_ms": round(float(np.mean(arr)), 3),
        "p95_ms": round(float(np.percentile(arr, 95)), 3),
        "vram_mb": vram_used_mb(),
    }


# ==============================================================================
# 4. THĂM DÒ PHÂN HỆ 1: YOLOv10s (best.pt — one2one vs one2many+NMS, 640 vs 224x640)
# ==============================================================================
print("\n" + "-" * 92)
print("🚗 [K0.3] THĂM DÒ PHÂN HỆ 1: YOLOv10s (best.pt)")
print("-" * 92)

BDD10_SET = {"pedestrian", "rider", "car", "truck", "bus", "train", "motorcycle", "bicycle", "traffic light", "traffic sign"}


def box_iou_one_to_many(box: np.ndarray, boxes: np.ndarray) -> np.ndarray:
    if len(boxes) == 0:
        return np.zeros((0,), dtype=np.float32)
    ix1 = np.maximum(box[0], boxes[:, 0])
    iy1 = np.maximum(box[1], boxes[:, 1])
    ix2 = np.minimum(box[2], boxes[:, 2])
    iy2 = np.minimum(box[3], boxes[:, 3])
    inter = np.maximum(0.0, ix2 - ix1) * np.maximum(0.0, iy2 - iy1)
    a1 = max(0.0, (box[2] - box[0]) * (box[3] - box[1]))
    a2 = np.maximum(0.0, (boxes[:, 2] - boxes[:, 0]) * (boxes[:, 3] - boxes[:, 1]))
    return inter / np.maximum(1e-6, a1 + a2 - inter)


def letterbox_gpu(bgr: np.ndarray, out_h: int, out_w: int) -> Tuple[torch.Tensor, float, int, int]:
    h, w = bgr.shape[:2]
    scale = min(float(out_w) / float(w), float(out_h) / float(h))
    nw, nh = int(round(w * scale)), int(round(h * scale))
    pl, pt = (out_w - nw) // 2, (out_h - nh) // 2
    t_bgr = torch.from_numpy(bgr).to("cuda", non_blocking=True)
    t_rgb = t_bgr[..., [2, 1, 0]].permute(2, 0, 1).unsqueeze(0).float() / 255.0
    t_res = nn.functional.interpolate(t_rgb, size=(nh, nw), mode="bilinear", align_corners=False)
    canvas = torch.full((1, 3, out_h, out_w), 114.0 / 255.0, device="cuda", dtype=torch.float32)
    canvas[:, :, pt:pt + nh, pl:pl + nw] = t_res
    return canvas, scale, pl, pt


def decode_top300(arr_300x6: np.ndarray, orig_h: int, orig_w: int, scale: float, pl: int, pt: int, names: Dict[int, str], conf_th: float = 0.25) -> List[Dict[str, Any]]:
    a = arr_300x6[0] if arr_300x6.ndim == 3 else arr_300x6
    keep = a[:, 4] >= conf_th
    sub = a[keep]
    inv_s = 1.0 / max(scale, 1e-6)
    out = []
    for row in sub:
        cid = int(round(float(row[5])))
        cname = names.get(cid, str(cid)).lower()
        x1 = float(np.clip((row[0] - pl) * inv_s, 0, orig_w - 1))
        y1 = float(np.clip((row[1] - pt) * inv_s, 0, orig_h - 1))
        x2 = float(np.clip((row[2] - pl) * inv_s, 0, orig_w - 1))
        y2 = float(np.clip((row[3] - pt) * inv_s, 0, orig_h - 1))
        if cname in BDD10_SET and x2 > x1 + 1.0 and y2 > y1 + 1.0:
            out.append({"cls": cname, "conf": round(float(row[4]), 4), "bbox": [x1, y1, x2, y2]})
    return out


try:
    yolo_ref = YOLO(str(det_pt))
    cls_names = dict(yolo_ref.names)
    head_mod = yolo_ref.model.model[-1]
    PROBE_SUMMARY["det"]["head_type"] = type(head_mod).__name__
    PROBE_SUMMARY["det"]["saved_end2end_attr"] = getattr(head_mod, "_end2end", getattr(head_mod, "end2end", None))
    print(f"  • Checkpoint head: {type(head_mod).__name__} | _end2end lưu sẵn = {PROBE_SUMMARY['det']['saved_end2end_attr']}")

    ref_dets_by_fid: Dict[str, List[Dict[str, Any]]] = {}
    for fid, bgr in KITTI_SAMPLES:
        res = yolo_ref.predict(source=bgr, imgsz=640, conf=0.25, iou=0.45, device="cuda", verbose=False)[0]
        boxes = res.boxes
        items = []
        if boxes is not None and len(boxes) > 0:
            xyxy = boxes.xyxy.cpu().numpy()
            confs = boxes.conf.cpu().numpy()
            cids = boxes.cls.cpu().numpy().astype(int)
            for i in range(len(xyxy)):
                cn = cls_names.get(int(cids[i]), str(cids[i])).lower()
                if cn in BDD10_SET:
                    items.append({"cls": cn, "conf": round(float(confs[i]), 4), "bbox": xyxy[i].tolist()})
        ref_dets_by_fid[fid] = items

    PROBE_SUMMARY["det"]["pytorch_v52_fp32"] = {
        "counts_per_frame": {k: len(v) for k, v in ref_dets_by_fid.items()},
        "f0030_vru": [d for d in ref_dets_by_fid["0000_000030"] if d["cls"] in ("rider", "bicycle", "pedestrian")],
        "speed": bench_callable(lambda: yolo_ref.predict(source=KITTI_SAMPLES[1][1], imgsz=640, conf=0.25, iou=0.45, device="cuda", verbose=False)),
    }
    PROBE_SUMMARY["det"]["pytorch_predict_fp16"] = {
        "speed": bench_callable(lambda: yolo_ref.predict(source=KITTI_SAMPLES[1][1], imgsz=640, conf=0.25, iou=0.45, half=True, device="cuda", verbose=False)),
    }
    print("  • PyTorch v5.2 ref:", json.dumps(PROBE_SUMMARY["det"]["pytorch_v52_fp32"], ensure_ascii=False))
    print("  • PyTorch predict(half=True):", json.dumps(PROBE_SUMMARY["det"]["pytorch_predict_fp16"], ensure_ascii=False))
    del yolo_ref
    gc.collect()
    torch.cuda.empty_cache()

    for tag, force_e2e, use_nms, hw in [
        ("one2one_640x640", True, False, (640, 640)),
        ("one2one_224x640", True, False, (224, 640)),
        ("one2many_nms_640x640", False, True, (640, 640)),
    ]:
        sub_dir = WORK_DIR / f"det_{tag}"
        sub_dir.mkdir(parents=True, exist_ok=True)
        tmp_pt = sub_dir / "best.pt"
        shutil.copy2(str(det_pt), str(tmp_pt))
        info: Dict[str, Any] = {}
        try:
            ym = YOLO(str(tmp_pt))
            if force_e2e:
                ym.model.model[-1].end2end = True
                if hasattr(ym.model.model[-1], "_end2end"):
                    ym.model.model[-1]._end2end = True
            exp_kw: Dict[str, Any] = {"format": "onnx", "imgsz": list(hw), "opset": 17, "simplify": False, "dynamic": False}
            if force_e2e:
                exp_kw["end2end"] = True
            if use_nms:
                exp_kw["nms"] = True
            onnx_fp32 = Path(ym.export(**exp_kw))
            del ym
            gc.collect()
            torch.cuda.empty_cache()

            om = onnx.load(str(onnx_fp32))
            out_dims = [[d.dim_value or d.dim_param for d in o.type.tensor_type.shape.dim] for o in om.graph.output]
            info["onnx_fp32_mb"] = round(onnx_fp32.stat().st_size / (1024 ** 2), 2)
            info["output_shapes"] = out_dims
            print(f"  • [{tag}] Xuất ONNX FP32 ({info['onnx_fp32_mb']} MB) -> output_shapes={out_dims}")

            onnx_fp16 = sub_dir / f"{tag}_fp16mixed.onnx"
            convert_onnx_to_mixed_fp16(onnx_fp32, onnx_fp16)
            info["onnx_fp16_mb"] = round(onnx_fp16.stat().st_size / (1024 ** 2), 2)

            def eval_det_parity(runner_infer) -> Dict[str, Any]:
                tot_ref, tot_cand, matched_50, matched_85 = 0, 0, 0, 0
                f30_vru = []
                for fid, bgr in KITTI_SAMPLES:
                    x_in, sc, pl, pt = letterbox_gpu(bgr, hw[0], hw[1])
                    out_np = runner_infer(x_in).float().cpu().numpy()
                    cdets = decode_top300(out_np, bgr.shape[0], bgr.shape[1], sc, pl, pt, cls_names, 0.25)
                    if fid == "0000_000030":
                        f30_vru = [d for d in cdets if d["cls"] in ("rider", "bicycle", "pedestrian")]
                    rdets = ref_dets_by_fid[fid]
                    tot_ref += len(rdets)
                    tot_cand += len(cdets)
                    c_boxes = np.array([d["bbox"] for d in cdets], dtype=np.float32) if cdets else np.zeros((0, 4), dtype=np.float32)
                    for rd in rdets:
                        ious = box_iou_one_to_many(np.array(rd["bbox"], dtype=np.float32), c_boxes)
                        same_cls = [j for j, cd in enumerate(cdets) if cd["cls"] == rd["cls"]]
                        best_iou = max([float(ious[j]) for j in same_cls], default=0.0)
                        if best_iou >= 0.50:
                            matched_50 += 1
                        if best_iou >= 0.85:
                            matched_85 += 1
                return {
                    "ref_boxes": tot_ref,
                    "cand_boxes": tot_cand,
                    "recall_iou50": round(matched_50 / max(1, tot_ref), 3),
                    "recall_iou85": round(matched_85 / max(1, tot_ref), 3),
                    "f0030_vru": f30_vru,
                }

            x_bench, _, _, _ = letterbox_gpu(KITTI_SAMPLES[1][1], hw[0], hw[1])
            try:
                trt_r = ProbeTRTRunner(onnx_fp16, workspace_mb=1024)
                info["trt_fp16"] = {
                    "parity": eval_det_parity(trt_r.infer),
                    "speed": bench_callable(lambda: letterbox_gpu(KITTI_SAMPLES[1][1], hw[0], hw[1])[0] if False else trt_r.infer(x_bench)),
                }
                del trt_r
                gc.collect()
                torch.cuda.empty_cache()
            except Exception as e_trt:
                info["trt_fp16"] = {"error": f"{type(e_trt).__name__}: {e_trt}"}

            try:
                ort_r = ProbeORTRunner(onnx_fp16, algo_search="HEURISTIC")
                info["ort_fp16_heuristic"] = {
                    "ep": ort_r.active_ep,
                    "parity": eval_det_parity(ort_r.infer),
                    "speed": bench_callable(lambda: ort_r.infer(x_bench)),
                }
                del ort_r
                gc.collect()
                torch.cuda.empty_cache()
            except Exception as e_ort:
                info["ort_fp16_heuristic"] = {"error": f"{type(e_ort).__name__}: {e_ort}"}

            print(f"  • [{tag}] Kết quả:", json.dumps(info, ensure_ascii=False))
        except Exception as exc_tag:
            info["error"] = f"{type(exc_tag).__name__}: {exc_tag}"
            print(f"  ⚠️ [{tag}] Lỗi: {info['error']}")
        PROBE_SUMMARY["det"][tag] = info
except Exception as exc_det:
    PROBE_SUMMARY["det"]["fatal"] = f"{type(exc_det).__name__}: {exc_det}"
    print("  ❌ [K0.3 LỖI]:", PROBE_SUMMARY["det"]["fatal"])


# ==============================================================================
# 5. THĂM DÒ PHÂN HỆ 3: DepthAnythingV2 ViT-S (154x518 — Parity & Tốc độ)
# ==============================================================================
print("\n" + "-" * 92)
print("🌊 [K0.4] THĂM DÒ PHÂN HỆ 3: DepthAnythingV2 ViT-S (154x518)")
print("-" * 92)

try:
    from depth_anything_v2.dpt import DepthAnythingV2

    dep_model = DepthAnythingV2(encoder="vits", features=64, out_channels=[48, 96, 192, 384], max_depth=80.0)
    dep_model.load_state_dict(torch.load(str(depth_pth), map_location="cpu"))
    dep_model = dep_model.to("cuda").eval()

    mean_g = torch.tensor([0.485, 0.456, 0.406], device="cuda", dtype=torch.float32).view(1, 3, 1, 1)
    std_g = torch.tensor([0.229, 0.224, 0.225], device="cuda", dtype=torch.float32).view(1, 3, 1, 1)

    def prep_depth(bgr: np.ndarray) -> torch.Tensor:
        t = torch.from_numpy(bgr).to("cuda", non_blocking=True)[..., [2, 1, 0]].permute(2, 0, 1).unsqueeze(0).float()
        r = nn.functional.interpolate(t, size=(154, 518), mode="bilinear", align_corners=False)
        return (r / 255.0 - mean_g) / std_g

    dep_inputs = [prep_depth(bgr) for _, bgr in KITTI_SAMPLES]
    ref_depths: List[np.ndarray] = []
    with torch.inference_mode(), torch.amp.autocast(device_type="cuda", dtype=torch.float16):
        for xin in dep_inputs:
            ref_depths.append(dep_model(xin).squeeze().float().cpu().numpy())

    PROBE_SUMMARY["depth"]["pytorch_v52_amp"] = bench_callable(
        lambda: dep_model(dep_inputs[1]) if False else torch.amp.autocast(device_type="cuda", dtype=torch.float16).__enter__()
    ) if False else None

    def _run_dep_amp():
        with torch.inference_mode(), torch.amp.autocast(device_type="cuda", dtype=torch.float16):
            return dep_model(dep_inputs[1])

    PROBE_SUMMARY["depth"]["pytorch_v52_amp"] = bench_callable(_run_dep_amp)
    print("  • PyTorch v5.2 AMP:", json.dumps(PROBE_SUMMARY["depth"]["pytorch_v52_amp"], ensure_ascii=False))

    dep_fp32_onnx = WORK_DIR / "depth_154x518_fp32.onnx"
    export_onnx_fp32(dep_model, dep_inputs[0], dep_fp32_onnx, "pixel_values", "predicted_depth")
    del dep_model
    gc.collect()
    torch.cuda.empty_cache()

    dep_fp16_std = WORK_DIR / "depth_154x518_fp16_std.onnx"
    convert_onnx_to_mixed_fp16(dep_fp32_onnx, dep_fp16_std, extra_block_ops=())
    dep_fp16_safemm = WORK_DIR / "depth_154x518_fp16_safemm.onnx"
    convert_onnx_to_mixed_fp16(dep_fp32_onnx, dep_fp16_safemm, extra_block_ops=("MatMul",))

    def eval_dep_parity(runner_infer) -> Dict[str, float]:
        errs = []
        has_nan = 0
        for xin, rmap in zip(dep_inputs, ref_depths):
            cmap = runner_infer(xin).squeeze().float().cpu().numpy()
            if not np.all(np.isfinite(cmap)):
                has_nan = 1
                continue
            mask = (rmap > 0.5) & (rmap <= 40.0)
            errs.append(np.abs(rmap[mask] - cmap[mask]))
        if has_nan or not errs:
            return {"mae_m": 999.0, "p99_m": 999.0, "has_nan": 1.0}
        cat = np.concatenate(errs)
        return {"mae_m": round(float(np.mean(cat)), 5), "p99_m": round(float(np.percentile(cat, 99)), 5), "has_nan": 0.0}

    for d_tag, d_path in [
        ("fp16_mixed_std", dep_fp16_std),
        ("fp16_mixed_safemm", dep_fp16_safemm),
        ("fp32", dep_fp32_onnx),
    ]:
        entry: Dict[str, Any] = {"size_mb": round(d_path.stat().st_size / (1024 ** 2), 2)}
        try:
            tr = ProbeTRTRunner(d_path, workspace_mb=1024)
            entry["trt"] = {"parity": eval_dep_parity(tr.infer), "speed": bench_callable(lambda: tr.infer(dep_inputs[1]))}
            del tr
            gc.collect()
            torch.cuda.empty_cache()
        except Exception as e_t:
            entry["trt"] = {"error": f"{type(e_t).__name__}: {e_t}"}

        try:
            orr = ProbeORTRunner(d_path, algo_search="HEURISTIC")
            entry["ort_heuristic"] = {"parity": eval_dep_parity(orr.infer), "speed": bench_callable(lambda: orr.infer(dep_inputs[1]))}
            del orr
            gc.collect()
            torch.cuda.empty_cache()
        except Exception as e_o:
            entry["ort_heuristic"] = {"error": f"{type(e_o).__name__}: {e_o}"}

        PROBE_SUMMARY["depth"][d_tag] = entry
        print(f"  • [{d_tag}]:", json.dumps(entry, ensure_ascii=False))
except Exception as exc_dep:
    PROBE_SUMMARY["depth"]["fatal"] = f"{type(exc_dep).__name__}: {exc_dep}"
    print("  ❌ [K0.4 LỖI]:", PROBE_SUMMARY["depth"]["fatal"])


# ==============================================================================
# 6. THĂM DÒ PHÂN HỆ 2: StandaloneUFLDv2 R18 (320x1600 — Mixed-FP16 394MB)
# ==============================================================================
print("\n" + "-" * 92)
print("🛣️ [K0.5] THĂM DÒ PHÂN HỆ 2: StandaloneUFLDv2 ResNet-18 (320x1600)")
print("-" * 92)


class StandaloneUFLDv2Probe(nn.Module):
    def __init__(self) -> None:
        super().__init__()
        rn = tv_models.resnet18(weights=None)
        self.conv1, self.bn1, self.relu, self.maxpool = rn.conv1, rn.bn1, rn.relu, rn.maxpool
        self.layer1, self.layer2, self.layer3, self.layer4 = rn.layer1, rn.layer2, rn.layer3, rn.layer4
        self.total_dim = (200 * 72 + 100 * 81 + 2 * 72 + 2 * 81) * 4
        self.pool = nn.Conv2d(512, 8, kernel_size=1)
        self.cls = nn.Sequential(nn.LayerNorm(4000), nn.Linear(4000, 2048), nn.ReLU(), nn.Linear(2048, self.total_dim))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        f = self.maxpool(self.relu(self.bn1(self.conv1(x))))
        f = self.layer4(self.layer3(self.layer2(self.layer1(f))))
        p = self.pool(f)
        return self.cls(p.view(p.size(0), -1))


class UFLDv2DirectMixedFP16Wrapper(nn.Module):
    """Bọc xuất ONNX kiểu mạnh trực tiếp: Conv + Linear (747MB -> 373MB) ở FP16, giữ LayerNorm(4000) ở FP32."""
    def __init__(self, base_fp32: StandaloneUFLDv2Probe) -> None:
        super().__init__()
        self.ln_fp32 = base_fp32.cls[0].float()
        self.backbone_fp16 = nn.Sequential(
            base_fp32.conv1, base_fp32.bn1, base_fp32.relu, base_fp32.maxpool,
            base_fp32.layer1, base_fp32.layer2, base_fp32.layer3, base_fp32.layer4, base_fp32.pool,
        ).half()
        self.head_fp16 = nn.Sequential(base_fp32.cls[1], base_fp32.cls[2], base_fp32.cls[3]).half()

    def forward(self, x_fp32: torch.Tensor) -> torch.Tensor:
        feat = self.backbone_fp16(x_fp32.half())
        flat_fp32 = feat.reshape(feat.size(0), -1).float()
        ln_out = self.ln_fp32(flat_fp32).half()
        return self.head_fp16(ln_out).float()


ALL_ROW_Y = np.linspace(0.42, 1.0, 72)


def decode_ufld_quick(preds: torch.Tensor, w_orig: int, h_orig: int) -> Dict[int, List[List[float]]]:
    flat = preds.float().view(-1)
    loc_row = flat[:57600].view(200, 72, 4).cpu().numpy()
    loc_col = flat[57600:90000].view(100, 81, 4).cpu().numpy()
    prob_row = torch.softmax(flat[90000:90576].view(2, 72, 4), dim=0)[1].cpu().numpy()
    prob_col = torch.softmax(flat[90576:91224].view(2, 81, 4), dim=0)[1].cpu().numpy()
    c_anc = np.linspace(0.0, 1.0, 81)
    out: Dict[int, List[List[float]]] = {}
    for li in range(4):
        pts: List[List[float]] = []
        if li in (0, 3):
            for k in np.nonzero(prob_col[:, li] > 0.5)[0]:
                cp = loc_col[:, k, li]
                im = int(np.argmax(cp))
                lo, hi = max(0, im - 4), min(100, im + 5)
                se = np.exp(cp[lo:hi] - np.max(cp[lo:hi]))
                pos = float(np.dot(se / np.sum(se), np.arange(lo, hi, dtype=np.float32)))
                yp = (pos / 99.0) * h_orig
                if yp >= 215.0:
                    pts.append([float(c_anc[k]) * w_orig, yp])
        if len(pts) < 16:
            pts = []
            for k in np.nonzero(prob_row[:, li] > 0.5)[0]:
                yp = float(ALL_ROW_Y[k]) * h_orig
                if yp < 215.0:
                    continue
                rp = loc_row[:, k, li]
                im = int(np.argmax(rp))
                lo, hi = max(0, im - 4), min(200, im + 5)
                se = np.exp(rp[lo:hi] - np.max(rp[lo:hi]))
                pos = float(np.dot(se / np.sum(se), np.arange(lo, hi, dtype=np.float32)))
                pts.append([(pos / 199.0) * w_orig, yp])
        if len(pts) >= 4:
            pts.sort(key=lambda p: p[1])
            out[li] = pts
    return out


try:
    lan_m = StandaloneUFLDv2Probe().to("cuda")
    st = torch.load(str(lane_pth), map_location="cpu")
    st = st.get("model", st.get("state_dict", st)) if isinstance(st, dict) else st
    lan_m.load_state_dict({k.replace("module.", "").replace("model.", ""): v for k, v in st.items()}, strict=False)
    lan_m.eval()

    mean_l = torch.tensor([0.485, 0.456, 0.406], device="cuda", dtype=torch.float32).view(1, 3, 1, 1)
    std_l = torch.tensor([0.229, 0.224, 0.225], device="cuda", dtype=torch.float32).view(1, 3, 1, 1)

    def prep_lane(bgr: np.ndarray) -> torch.Tensor:
        t = torch.from_numpy(bgr).to("cuda", non_blocking=True)[150:bgr.shape[0], :, [2, 1, 0]].permute(2, 0, 1).unsqueeze(0).float()
        r = nn.functional.interpolate(t, size=(320, 1600), mode="bilinear", align_corners=False)
        return (r / 255.0 - mean_l) / std_l

    lan_inputs = [prep_lane(bgr) for _, bgr in KITTI_SAMPLES]
    ref_lanes: List[Dict[int, List[List[float]]]] = []
    with torch.inference_mode(), torch.amp.autocast(device_type="cuda", dtype=torch.float16):
        for xin, (_, bgr) in zip(lan_inputs, KITTI_SAMPLES):
            ref_lanes.append(decode_ufld_quick(lan_m(xin), bgr.shape[1], bgr.shape[0]))

    def _run_lan_amp():
        with torch.inference_mode(), torch.amp.autocast(device_type="cuda", dtype=torch.float16):
            return lan_m(lan_inputs[1])

    PROBE_SUMMARY["lane"]["pytorch_v52_amp"] = bench_callable(_run_lan_amp)
    print("  • PyTorch v5.2 AMP:", json.dumps(PROBE_SUMMARY["lane"]["pytorch_v52_amp"], ensure_ascii=False))

    lan_mixed_wrap = UFLDv2DirectMixedFP16Wrapper(lan_m).to("cuda").eval()
    lan_fp16_onnx = WORK_DIR / "ufldv2_320x1600_direct_fp16mixed.onnx"
    t_exp0 = time.perf_counter()
    export_onnx_fp32(lan_mixed_wrap, lan_inputs[0], lan_fp16_onnx, "input", "logits")
    PROBE_SUMMARY["lane"]["direct_fp16mixed_export_s"] = round(time.perf_counter() - t_exp0, 2)
    PROBE_SUMMARY["lane"]["direct_fp16mixed_mb"] = round(lan_fp16_onnx.stat().st_size / (1024 ** 2), 2)
    del lan_mixed_wrap, lan_m
    gc.collect()
    torch.cuda.empty_cache()
    print(f"  • Đã xuất ufldv2_320x1600_direct_fp16mixed.onnx ({PROBE_SUMMARY['lane']['direct_fp16mixed_mb']} MB trong {PROBE_SUMMARY['lane']['direct_fp16mixed_export_s']}s)")

    def eval_lane_parity(runner_infer) -> Dict[str, float]:
        dxs: List[float] = []
        for xin, (_, bgr), rdict in zip(lan_inputs, KITTI_SAMPLES, ref_lanes):
            cdict = decode_ufld_quick(runner_infer(xin), bgr.shape[1], bgr.shape[0])
            for k, rpts in rdict.items():
                cpts = cdict.get(k)
                if cpts and len(cpts) == len(rpts):
                    dxs.extend(abs(a[0] - b[0]) for a, b in zip(rpts, cpts))
        if not dxs:
            return {"mean_dx_px": 999.0, "p99_dx_px": 999.0, "n_pts": 0}
        return {"mean_dx_px": round(float(np.mean(dxs)), 4), "p99_dx_px": round(float(np.percentile(dxs, 99)), 4), "n_pts": len(dxs)}

    try:
        tr_l = ProbeTRTRunner(lan_fp16_onnx, workspace_mb=1024)
        PROBE_SUMMARY["lane"]["trt_fp16mixed"] = {"parity": eval_lane_parity(tr_l.infer), "speed": bench_callable(lambda: tr_l.infer(lan_inputs[1]))}
        del tr_l
        gc.collect()
        torch.cuda.empty_cache()
    except Exception as e_tl:
        PROBE_SUMMARY["lane"]["trt_fp16mixed"] = {"error": f"{type(e_tl).__name__}: {e_tl}"}

    try:
        or_l = ProbeORTRunner(lan_fp16_onnx, algo_search="HEURISTIC")
        PROBE_SUMMARY["lane"]["ort_fp16mixed_heuristic"] = {"parity": eval_lane_parity(or_l.infer), "speed": bench_callable(lambda: or_l.infer(lan_inputs[1]))}
        del or_l
        gc.collect()
        torch.cuda.empty_cache()
    except Exception as e_ol:
        PROBE_SUMMARY["lane"]["ort_fp16mixed_heuristic"] = {"error": f"{type(e_ol).__name__}: {e_ol}"}

    print("  • Lane TRT/ORT:", json.dumps({k: PROBE_SUMMARY["lane"].get(k) for k in ("trt_fp16mixed", "ort_fp16mixed_heuristic")}, ensure_ascii=False))
except Exception as exc_lan:
    PROBE_SUMMARY["lane"]["fatal"] = f"{type(exc_lan).__name__}: {exc_lan}"
    print("  ❌ [K0.5 LỖI]:", PROBE_SUMMARY["lane"]["fatal"])

shutil.rmtree(WORK_DIR, ignore_errors=True)

print("\n" + "=" * 92)
print("=== K0_SUMMARY_JSON_BEGIN ===")
print(json.dumps(PROBE_SUMMARY, indent=2, ensure_ascii=False))
print("=== K0_SUMMARY_JSON_END ===")
