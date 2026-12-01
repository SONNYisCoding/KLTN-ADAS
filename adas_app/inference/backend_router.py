"""
`adas_app/inference/backend_router.py` — Multi-Backend Auto-Router, Preprocessing & Parity Gates
================================================================================================
Implements `ONNXRuntimeRunner` (`CUDA HEURISTIC` / `DirectML DirectX 12` / `CPU`),
`UnifiedInferenceBackend`, preprocessing/decoding contracts, and numerical parity gates
specified in `/KLTN-ADAS/reference/DAC_TA_KIEN_TRUC_TANG_TOC_ONNX_TENSORRT_DA_NEN_TANG.md`.

Hardware routing matrix:
  1. NVIDIA RTX (Windows/Linux) & NVIDIA Jetson Orin Nano:
     - `YOLOv10s`: TensorRT Native Mixed-FP16 -> ORT-CUDA (`HEURISTIC`)
     - `DepthAnythingV2`: ORT-CUDA Mixed-FP16 (`HEURISTIC`, `6.97 ms`, `MAE=0.021 m`)
       -> TensorRT Native FP32 (`11.15 ms`, `MAE=0.025 m`, zero RefineNet drift)
     - `StandaloneUFLDv2`: `trt_max_gemm_out_dim = 32768` skips in-process `trt.Builder`
       for `91224`-dim Gemm -> ORT-CUDA (`HEURISTIC`) / DirectML / CPU / PyTorch.
  2. Windows DirectX 12 GPU (e.g. GTX 950M Maxwell, Intel Iris Xe, AMD Radeon):
     - Automatically routes to `DmlExecutionProvider` (`enable_mem_pattern=False`,
       `ORT_SEQUENTIAL`) with seamless `CPUExecutionProvider` fallback.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Set, Tuple

import cv2
import numpy as np

from adas_app.inference.onnx_exporter import (
    UFLDv2DirectMixedFP16Wrapper,
    convert_onnx_fp32_to_mixed_fp16,
    export_torch_module_to_onnx,
    export_yolov10_one2one_onnx,
    inspect_onnx_io_contract,
    onnx_exceeds_trt_gemm_guard,
    sha256_full,
    sha256_short,
    upcast_onnx_mixed_fp16_to_fp32,
    verify_onnx_sha256sums,
    write_onnx_sha256sums,
)
from adas_app.inference.trt_engine_builder import (
    TensorRTNativeRunner,
    build_engine_cache_path,
    detect_gpu_sm_arch,
    detect_host_hardware_profile,
    detect_jetson_board_model,
    detect_trt_version_tag,
    enumerate_dxgi_gpus,
    get_cuda_vram_usage_mb,
    get_trt_shared_logger,
    preferred_dml_device_ids,
)

try:
    import torch
except ImportError:  # pragma: no cover
    torch = None  # type: ignore

try:
    import onnxruntime as ort
except ImportError:
    ort = None  # type: ignore


# Standard BDD100K 10-class taxonomy trained in `yolov10s_custom_640.onnx` (`best.pt`)
BDD10_CLASS_MAP: Dict[int, str] = {
    0: "person",
    1: "rider",
    2: "car",
    3: "truck",
    4: "bus",
    5: "train",
    6: "motorcycle",
    7: "bicycle",
    8: "traffic light",
    9: "traffic sign",
}
BDD10_ALLOWED_SET: Set[str] = set(BDD10_CLASS_MAP.values())
BDD10_VEHICLE_SET: Set[str] = {"car", "truck", "bus", "train", "motorcycle"}

_IMAGENET_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(1, 3, 1, 1)
_IMAGENET_INV_STD = (1.0 / np.array([0.229, 0.224, 0.225], dtype=np.float32)).reshape(1, 3, 1, 1)


def verify_depth_numerical_parity(
    ref_maps: Sequence[np.ndarray],
    cand_maps: Sequence[np.ndarray],
    mae_thresh_m: float = 0.04,
    p99_thresh_m: float = 0.15,
    max_eval_z_m: float = 40.0,
) -> Tuple[bool, Dict[str, float]]:
    """Depth Numerical Parity Gate: `0` NaN/Inf, `MAE <= 0.04 m`, `P99 |dZ| <= 0.15 m` for `Z <= 40 m`."""
    if not ref_maps or len(ref_maps) != len(cand_maps):
        return False, {"mae_m": 999.0, "p99_m": 999.0, "has_nan": 1.0}

    errs: List[np.ndarray] = []
    for ref_d, cand_d in zip(ref_maps, cand_maps):
        if cand_d is None or (not np.isfinite(cand_d).all()):
            return False, {"mae_m": 999.0, "p99_m": 999.0, "has_nan": 1.0}
        if ref_d.shape != cand_d.shape:
            return False, {"mae_m": 999.0, "p99_m": 999.0, "has_nan": 0.0}
        mask = np.isfinite(ref_d) & (ref_d >= 1.0) & (ref_d <= float(max_eval_z_m))
        if np.any(mask):
            errs.append(np.abs(cand_d[mask].astype(np.float64) - ref_d[mask].astype(np.float64)))

    if not errs:
        return True, {"mae_m": 0.0, "p99_m": 0.0, "has_nan": 0.0}
    all_err = np.concatenate(errs)
    mae_v = float(np.mean(all_err))
    p99_v = float(np.percentile(all_err, 99))
    passed = (mae_v <= float(mae_thresh_m)) and (p99_v <= float(p99_thresh_m))
    return passed, {"mae_m": round(mae_v, 5), "p99_m": round(p99_v, 5), "has_nan": 0.0}


def measure_runner_latency_ms(fn: Callable[[], Any], warmup: int = 5, iters: int = 15) -> float:
    """Measure median synchronized execution latency (ms) for Speed Gate comparison."""
    for _ in range(max(1, int(warmup))):
        _ = fn()
    if torch is not None and torch.cuda.is_available():
        torch.cuda.synchronize()
    samples: List[float] = []
    for _ in range(max(3, int(iters))):
        if torch is not None and torch.cuda.is_available():
            torch.cuda.synchronize()
        t0 = time.perf_counter()
        _ = fn()
        if torch is not None and torch.cuda.is_available():
            torch.cuda.synchronize()
        samples.append((time.perf_counter() - t0) * 1000.0)
    return float(np.median(np.asarray(samples, dtype=np.float64)))


def compute_letterbox_params(
    orig_h: int, orig_w: int, target_size: int = 640, target_h: Optional[int] = None
) -> Tuple[float, int, int, int, int]:
    """Compute exact YOLO letterbox geometry `(scale, new_w, new_h, pad_left, pad_top)`."""
    tw = int(target_size)
    th = int(target_h) if target_h is not None else int(target_size)
    scale = min(float(tw) / float(orig_w), float(th) / float(orig_h))
    new_w = int(round(orig_w * scale))
    new_h = int(round(orig_h * scale))
    pad_left = (tw - new_w) // 2
    pad_top = (th - new_h) // 2
    return scale, new_w, new_h, pad_left, pad_top


def compute_rect_input_hw(orig_h: int, orig_w: int, target_size: int = 640, stride: int = 32) -> Tuple[int, int]:
    """Minimal stride-aligned rectangular network input (e.g. `375x1242 -> 224x640`)."""
    scale = min(float(target_size) / float(orig_w), float(target_size) / float(orig_h))
    new_w = int(round(orig_w * scale))
    new_h = int(round(orig_h * scale))
    s = int(stride)
    return int(-(-new_h // s) * s), int(-(-new_w // s) * s)


def preprocess_yolo_letterbox_nchw(
    frame_bgr: np.ndarray,
    target_w: int = 640,
    target_h: int = 640,
    pad_val: int = 114,
) -> Tuple[np.ndarray, float, int, int]:
    """Convert `frame_bgr (H, W, 3) uint8` into `[1, 3, target_h, target_w] float32` RGB `[0, 1]` NCHW."""
    orig_h, orig_w = frame_bgr.shape[:2]
    scale, new_w, new_h, pad_left, pad_top = compute_letterbox_params(orig_h, orig_w, target_w, target_h=target_h)
    resized_bgr = cv2.resize(frame_bgr, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
    canvas = np.full((target_h, target_w, 3), int(pad_val), dtype=np.uint8)
    canvas[pad_top : pad_top + new_h, pad_left : pad_left + new_w] = resized_bgr
    rgb = canvas[:, :, ::-1].transpose(2, 0, 1)
    nchw = np.ascontiguousarray(rgb, dtype=np.float32) * (1.0 / 255.0)
    return nchw[None, ...], scale, pad_left, pad_top


def preprocess_imagenet_nchw(
    frame_bgr: np.ndarray,
    out_hw: Tuple[int, int],
    y_top: int = 0,
    y_bottom: Optional[int] = None,
) -> np.ndarray:
    """Crop `[y_top:y_bottom]` (`Active Driving ROI Band`), resize to `out_hw = (H_out, W_out)`,
    and normalize with ImageNet `mean / std` into `[1, 3, H_out, W_out] float32` RGB."""
    h_img = frame_bgr.shape[0]
    yt = max(0, min(int(y_top), h_img - 8))
    yb = h_img if y_bottom is None else max(yt + 8, min(int(y_bottom), h_img))
    band = frame_bgr[yt:yb]
    out_h, out_w = int(out_hw[0]), int(out_hw[1])
    resized_bgr = cv2.resize(band, (out_w, out_h), interpolation=cv2.INTER_LINEAR)
    rgb = resized_bgr[:, :, ::-1].transpose(2, 0, 1)
    nchw = np.ascontiguousarray(rgb, dtype=np.float32)[None, ...] * (1.0 / 255.0)
    return np.ascontiguousarray((nchw - _IMAGENET_MEAN) * _IMAGENET_INV_STD, dtype=np.float32)


def decode_yolov10_one2one_output(
    out_arr: np.ndarray,
    orig_h: int,
    orig_w: int,
    scale: float,
    pad_left: int,
    pad_top: int,
    conf_thresh: float,
    class_names: Optional[Dict[int, str]] = None,
    allowed_classes: Optional[Set[str]] = None,
    vehicle_classes: Optional[Set[str]] = None,
) -> List[Dict[str, Any]]:
    """Decode static YOLOv10 `one2one [1, 300, 6]` Zero-NMS output into detection dicts (Fail-Fast on wrong shape)."""
    arr = out_arr[0] if out_arr.ndim == 3 else out_arr
    if arr.ndim != 2 or arr.shape[1] != 6:
        raise RuntimeError(
            f"[YOLOv10 Decode FAIL-FAST] Output shape {out_arr.shape} violates one2one [1, 300, 6] contract!"
        )
    if arr.size == 0:
        return []
    keep = arr[:, 4] >= float(conf_thresh)
    if not np.any(keep):
        return []
    sub = arr[keep]
    inv_s = 1.0 / max(scale, 1e-6)
    x1 = np.clip((sub[:, 0] - float(pad_left)) * inv_s, 0.0, float(orig_w - 1))
    y1 = np.clip((sub[:, 1] - float(pad_top)) * inv_s, 0.0, float(orig_h - 1))
    x2 = np.clip((sub[:, 2] - float(pad_left)) * inv_s, 0.0, float(orig_w - 1))
    y2 = np.clip((sub[:, 3] - float(pad_top)) * inv_s, 0.0, float(orig_h - 1))
    confs = sub[:, 4]
    cls_ids = np.rint(sub[:, 5]).astype(int)

    cmap = class_names if class_names is not None else BDD10_CLASS_MAP
    allow_set = allowed_classes if allowed_classes is not None else BDD10_ALLOWED_SET
    veh_set = vehicle_classes if vehicle_classes is not None else BDD10_VEHICLE_SET

    dets: List[Dict[str, Any]] = []
    for i in range(len(sub)):
        cid = int(cls_ids[i])
        cname = cmap.get(cid, str(cid))
        clow = cname.lower()
        if clow in allow_set and x2[i] > x1[i] + 1.0 and y2[i] > y1[i] + 1.0:
            dets.append(
                {
                    "class_id": cid,
                    "class": cname,
                    "bbox": [float(x1[i]), float(y1[i]), float(x2[i]), float(y2[i])],
                    "confidence": float(confs[i]),
                    "is_vehicle": clow in veh_set,
                    "is_collision_target": clow not in {"traffic light", "traffic sign"},
                }
            )
    return dets


class ONNXRuntimeRunner:
    """Cross-platform ONNX Runtime runner supporting:
      - `CUDAExecutionProvider` (`cudnn_conv_algo_search="HEURISTIC"` + zero-copy GPU IO-Binding)
      - `DmlExecutionProvider` (DirectX 12 GPU for GTX 950M / Intel / AMD with `enable_mem_pattern=False`)
      - `CPUExecutionProvider` (portable deterministic fallback)."""

    def __init__(
        self,
        onnx_path: Path,
        provider_priority: Sequence[str] = ("CUDAExecutionProvider", "DmlExecutionProvider", "CPUExecutionProvider"),
        conv_algo_search: str = "HEURISTIC",
        intra_op_threads: int = 0,
        dml_device_id: int = 0,
    ) -> None:
        if ort is None:
            raise RuntimeError("onnxruntime is not installed.")
        self.onnx_path = Path(onnx_path)
        if not self.onnx_path.is_file():
            raise FileNotFoundError(f"ONNX model not found: {self.onnx_path}")
        self.dml_device_id = int(dml_device_id)

        avail = set(ort.get_available_providers())
        chosen: List[Any] = []
        wants_dml = False
        for p in provider_priority:
            if p == "CUDAExecutionProvider" and p in avail:
                chosen.append(
                    (
                        "CUDAExecutionProvider",
                        {
                            "device_id": 0,
                            "cudnn_conv_algo_search": str(conv_algo_search),
                            "do_copy_in_default_stream": True,
                        },
                    )
                )
            elif p == "DmlExecutionProvider" and p in avail:
                chosen.append(("DmlExecutionProvider", {"device_id": self.dml_device_id}))
                wants_dml = True
            elif p in avail:
                chosen.append(p)
        if not chosen:
            chosen = ["CPUExecutionProvider"]

        opts = ort.SessionOptions()
        opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        if intra_op_threads > 0:
            opts.intra_op_num_threads = int(intra_op_threads)
        if wants_dml:
            # Required by Microsoft DirectML EP specification to prevent buffer aliasing errors
            opts.enable_mem_pattern = False
            opts.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL

        self.session = ort.InferenceSession(str(self.onnx_path), sess_options=opts, providers=chosen)
        self.active_provider: str = self.session.get_providers()[0]
        in_meta = self.session.get_inputs()[0]
        out_meta = self.session.get_outputs()[0]
        self.input_name: str = in_meta.name
        self.output_name: str = out_meta.name
        self.in_shape = tuple(in_meta.shape)
        self.out_shape = tuple(out_meta.shape)
        self.in_is_fp16: bool = "float16" in str(in_meta.type)
        self.out_is_fp16: bool = "float16" in str(out_meta.type)
        self._zero_copy: bool = all(isinstance(d, int) and d > 0 for d in self.out_shape)

    def infer(self, input_array: Any) -> np.ndarray:
        """Standalone NumPy inference (`np.ndarray -> np.ndarray`)."""
        if torch is not None and hasattr(input_array, "detach"):
            if input_array.is_cuda and self.active_provider == "CUDAExecutionProvider":
                return self.infer_gpu_tensor(input_array).detach().cpu().numpy()
            arr = input_array.detach().cpu().numpy()
        else:
            arr = np.asarray(input_array)

        target_dt = np.float16 if self.in_is_fp16 else np.float32
        arr_c = np.ascontiguousarray(arr, dtype=target_dt)
        out_np = self.session.run([self.output_name], {self.input_name: arr_c})[0]
        return np.asarray(out_np)

    def infer_gpu_tensor(self, input_tensor: Any) -> Any:
        """Zero-copy GPU IO-Binding when `input_tensor` is a CUDA `torch.Tensor`; falls back to `.infer()`."""
        if torch is not None and self.active_provider == "CUDAExecutionProvider" and hasattr(input_tensor, "is_cuda") and input_tensor.is_cuda:
            in_dt = torch.float16 if self.in_is_fp16 else torch.float32
            inp = input_tensor.to(dtype=in_dt).contiguous()
            io_b = self.session.io_binding()
            io_b.bind_input(
                name=self.input_name,
                device_type="cuda",
                device_id=0,
                element_type=np.float16 if self.in_is_fp16 else np.float32,
                shape=tuple(inp.shape),
                buffer_ptr=int(inp.data_ptr()),
            )
            torch.cuda.current_stream(inp.device).synchronize()
            if self._zero_copy:
                out_t = torch.empty(
                    self.out_shape,
                    device=inp.device,
                    dtype=torch.float16 if self.out_is_fp16 else torch.float32,
                )
                io_b.bind_output(
                    name=self.output_name,
                    device_type="cuda",
                    device_id=0,
                    element_type=np.float16 if self.out_is_fp16 else np.float32,
                    shape=self.out_shape,
                    buffer_ptr=int(out_t.data_ptr()),
                )
                self.session.run_with_iobinding(io_b)
                return out_t
            io_b.bind_output(self.output_name, device_type="cuda", device_id=0)
            self.session.run_with_iobinding(io_b)
            out_ort = io_b.get_outputs()[0]
            return torch.from_numpy(out_ort.numpy()).to(inp.device)

        out_np = self.infer(input_tensor)
        if torch is not None and hasattr(input_tensor, "device"):
            return torch.from_numpy(out_np).to(input_tensor.device)
        return out_np


class UnifiedInferenceBackend:
    """Auto-Backend Router across TensorRT, ORT-CUDA (`HEURISTIC`), ORT-DirectML (DirectX 12), ORT-CPU, and PyTorch."""

    @staticmethod
    def probe_environment() -> Dict[str, Any]:
        return detect_host_hardware_profile()

    @staticmethod
    def build_runner(
        model_id: str,
        onnx_path: Optional[Path],
        input_hw: Tuple[int, int],
        accel_cfg: Optional[Dict[str, Any]] = None,
        cache_dir: Optional[Path] = None,
        protect_norm_layers: bool = True,
        device: str = "cuda",
        notes: Optional[List[str]] = None,
        priority_override: Optional[Sequence[str]] = None,
        trt_onnx_override: Optional[Path] = None,
        allow_cpu_onnx_fallback: bool = False,
        on_build_progress: Optional[Callable[[str], None]] = None,
    ) -> Tuple[Optional[Any], str]:
        cfg = accel_cfg or {}
        default_prio = (
            ["onnx_cuda", "tensorrt", "onnx_directml", "pytorch_fp16"]
            if model_id.startswith("depth_anything") and priority_override is None and "backend_priority" not in cfg
            else ["tensorrt", "onnx_cuda", "onnx_directml", "pytorch_fp16"]
        )
        priorities = list(priority_override if priority_override is not None else cfg.get("backend_priority", default_prio))
        if allow_cpu_onnx_fallback and "onnx_cpu" not in priorities:
            priorities.append("onnx_cpu")

        precision_mode = str(cfg.get("precision_mode", "fp16_mixed"))
        workspace_mb = int(cfg.get("trt_workspace_mb", 1024))
        max_gemm_dim = int(cfg.get("trt_max_gemm_out_dim", 32768))
        conv_algo = str(cfg.get("ort_conv_algo_search", "HEURISTIC"))
        c_dir = Path(cache_dir) if cache_dir is not None else Path("engine_cache")

        def _note(msg: str) -> None:
            if notes is not None:
                notes.append(msg)
            print(f"  [UnifiedBackend] {msg}")

        if onnx_path is None or (not Path(onnx_path).is_file()):
            _note(f"{model_id}: ONNX file missing -> keeping PyTorch fallback")
            return None, "pytorch_fp16"

        onnx_path = Path(onnx_path)
        hw = detect_host_hardware_profile()
        wants_cuda = str(device).startswith("cuda") or str(device) == "auto"

        for cand in priorities:
            if cand == "tensorrt":
                if not wants_cuda or not hw["has_tensorrt"]:
                    continue
                trt_src = Path(trt_onnx_override) if (trt_onnx_override is not None and Path(trt_onnx_override).is_file()) else onnx_path
                too_wide, wide_dim = onnx_exceeds_trt_gemm_guard(trt_src, max_gemm_dim=max_gemm_dim)
                if too_wide:
                    _note(
                        f"{model_id}: skipping in-process trt.Builder (Gemm dim {wide_dim} > {max_gemm_dim}) -> routing to ORT/DirectML"
                    )
                    continue

                # Protect DepthAnythingV2 RefineNet against TensorRT FP16 accumulation drift (K0.4 verified)
                trt_prec = precision_mode
                if model_id.startswith("depth_anything") and trt_onnx_override is None:
                    fp32_cand = c_dir / f"{onnx_path.stem}_fp32_trt.onnx"
                    upcasted = upcast_onnx_mixed_fp16_to_fp32(onnx_path, fp32_cand)
                    if upcasted is not None:
                        trt_src = upcasted
                        trt_prec = "fp32"

                try:
                    eng_path = build_engine_cache_path(c_dir, model_id, trt_prec, input_hw, trt_src)
                    runner = TensorRTNativeRunner(
                        onnx_path=trt_src,
                        engine_path=eng_path,
                        precision_mode=trt_prec,
                        workspace_mb=workspace_mb,
                        protect_norm_layers=protect_norm_layers,
                        device="cuda" if str(device) == "auto" else device,
                        on_build_progress=on_build_progress,
                    )
                    return runner, f"tensorrt_{trt_prec}"
                except Exception as exc:
                    _note(f"TensorRT fallback ({model_id}): {type(exc).__name__}: {exc}")

            elif cand == "onnx_cuda":
                if not wants_cuda or not hw["has_ort_cuda"]:
                    continue
                try:
                    runner = ONNXRuntimeRunner(
                        onnx_path,
                        ("CUDAExecutionProvider", "CPUExecutionProvider"),
                        conv_algo_search=conv_algo,
                    )
                    if runner.active_provider == "CUDAExecutionProvider":
                        return runner, "onnx_cuda"
                except Exception as exc:
                    _note(f"ORT-CUDA fallback ({model_id}): {type(exc).__name__}: {exc}")

            elif cand == "onnx_directml":
                if not hw["has_ort_directml"]:
                    continue
                dxgi_map = {int(g["device_id"]): str(g.get("name", f"DXGI#{g['device_id']}")) for g in hw.get("dxgi_gpus", [])}
                if "dml_device_id" in cfg and cfg["dml_device_id"] is not None:
                    dml_dev_ids = [int(cfg["dml_device_id"])]
                else:
                    dml_dev_ids = list(hw.get("dml_device_order") or [0, 1])

                def _smoke_verify_dml(r_cand: ONNXRuntimeRunner) -> bool:
                    in_sh = [
                        int(d) if isinstance(d, int) and d > 0 else (1 if idx == 0 else (3 if idx == 1 else int(input_hw[idx - 2])))
                        for idx, d in enumerate(r_cand.in_shape)
                    ]
                    if len(in_sh) != 4:
                        in_sh = [1, 3, int(input_hw[0]), int(input_hw[1])]
                    out_chk = r_cand.infer(np.zeros(tuple(in_sh), dtype=np.float32))
                    return bool(out_chk.size > 0 and np.isfinite(out_chk).all())

                dml_fp32_cached: Optional[Path] = None
                for dev_id in dml_dev_ids:
                    dev_label = dxgi_map.get(dev_id, f"DXGI#{dev_id}")
                    need_fp32_retry = False
                    try:
                        runner = ONNXRuntimeRunner(
                            onnx_path,
                            ("DmlExecutionProvider", "CPUExecutionProvider"),
                            conv_algo_search=conv_algo,
                            dml_device_id=dev_id,
                        )
                        if runner.active_provider == "DmlExecutionProvider":
                            if _smoke_verify_dml(runner):
                                _note(f"ORT-DirectML active ({model_id}): device_id={dev_id} ({dev_label}) [Mixed-FP16]")
                                return runner, "onnx_directml"
                            need_fp32_retry = True
                            _note(f"ORT-DirectML Mixed-FP16 non-finite output on device_id={dev_id} ({dev_label}); retrying FP32")
                        else:
                            # D3D12 device creation itself failed on dev_id (e.g. DXGI_ERROR_UNSUPPORTED 0x887A0004 on DX11 iGPU);
                            # promoting weights to FP32 cannot enable D3D12 on this adapter, so advance to next device_id immediately.
                            _note(
                                f"ORT-DirectML unsupported on device_id={dev_id} ({dev_label}): "
                                f"D3D12 feature level rejected -> {runner.active_provider}"
                            )
                    except Exception as exc:
                        err_s = str(exc)
                        if "887A0004" not in err_s.upper():
                            need_fp32_retry = True
                        _note(f"ORT-DirectML Mixed-FP16 error ({model_id}, device_id={dev_id} {dev_label}): {type(exc).__name__}: {exc}")

                    if not need_fp32_retry:
                        continue

                    # Fallback for legacy Maxwell GM107 (GTX 950M FL 11_0) / older DX12 GPUs lacking native FP16 shaders:
                    # losslessly upcast Mixed-FP16 ONNX graph to cached FP32 ONNX and retry DirectML on this device.
                    try:
                        if dml_fp32_cached is None:
                            fp32_target = c_dir / f"{onnx_path.stem}_dml_fp32.onnx"
                            if fp32_target.is_file() and fp32_target.stat().st_size > 1024:
                                dml_fp32_cached = fp32_target
                            else:
                                dml_fp32_cached = upcast_onnx_mixed_fp16_to_fp32(onnx_path, fp32_target)
                        if dml_fp32_cached is not None and dml_fp32_cached.is_file():
                            runner_fp32 = ONNXRuntimeRunner(
                                dml_fp32_cached,
                                ("DmlExecutionProvider", "CPUExecutionProvider"),
                                conv_algo_search=conv_algo,
                                dml_device_id=dev_id,
                            )
                            if runner_fp32.active_provider == "DmlExecutionProvider" and _smoke_verify_dml(runner_fp32):
                                _note(f"ORT-DirectML active ({model_id}): device_id={dev_id} ({dev_label}) [FP32-promoted]")
                                return runner_fp32, "onnx_directml"
                    except Exception as exc_fp32:
                        _note(f"ORT-DirectML FP32 fallback ({model_id}, device_id={dev_id} {dev_label}): {type(exc_fp32).__name__}: {exc_fp32}")

            elif cand == "onnx_cpu":
                if ort is None:
                    continue
                try:
                    runner = ONNXRuntimeRunner(onnx_path, ("CPUExecutionProvider",), conv_algo_search=conv_algo)
                    return runner, "onnx_cpu"
                except Exception as exc:
                    _note(f"ORT-CPU fallback ({model_id}): {type(exc).__name__}: {exc}")

            elif cand == "pytorch_fp16":
                if not allow_cpu_onnx_fallback:
                    return None, "pytorch_fp16"

        return None, "pytorch_fp16"

    @staticmethod
    def build_app_runner(
        model_id: str,
        onnx_path: Path,
        input_hw: Tuple[int, int],
        accel_cfg: Optional[Dict[str, Any]] = None,
        cache_dir: Optional[Path] = None,
        notes: Optional[List[str]] = None,
        on_build_progress: Optional[Callable[[str], None]] = None,
    ) -> Tuple[Any, str]:
        """Standalone live-application runner factory: guarantees a concrete ONNX/TensorRT runner
        (`TensorRT -> ORT-CUDA -> ORT-DirectML -> ORT-CPU`) or raises Fail-Fast `RuntimeError`."""
        onnx_path = Path(onnx_path)
        if not onnx_path.is_file():
            raise FileNotFoundError(f"[UnifiedInferenceBackend FAIL-FAST] Missing ONNX model for {model_id}: {onnx_path}")

        cfg = dict(accel_cfg or {})
        base_prio = list(cfg.get("backend_priority", ["tensorrt", "onnx_cuda", "onnx_directml"]))
        if model_id.startswith("depth_anything") and base_prio[:2] == ["tensorrt", "onnx_cuda"]:
            # K0.4 empirically verified: ORT-CUDA Mixed-FP16 (6.97ms, MAE=0.021m) > TRT FP32 (11.15ms)
            base_prio[0], base_prio[1] = "onnx_cuda", "tensorrt"
        prio = [b for b in base_prio if b != "pytorch_fp16"] + ["onnx_cpu"]

        runner, backend_tag = UnifiedInferenceBackend.build_runner(
            model_id=model_id,
            onnx_path=onnx_path,
            input_hw=input_hw,
            accel_cfg=cfg,
            cache_dir=cache_dir,
            protect_norm_layers=not model_id.startswith("yolov10"),
            device="auto",
            notes=notes,
            priority_override=prio,
            allow_cpu_onnx_fallback=True,
            on_build_progress=on_build_progress,
        )
        if runner is None:
            raise RuntimeError(f"[UnifiedInferenceBackend FAIL-FAST] Could not initialize any runner for {model_id}")
        return runner, backend_tag


__all__ = [
    "BDD10_ALLOWED_SET",
    "BDD10_CLASS_MAP",
    "BDD10_VEHICLE_SET",
    "ONNXRuntimeRunner",
    "TensorRTNativeRunner",
    "UFLDv2DirectMixedFP16Wrapper",
    "UnifiedInferenceBackend",
    "build_engine_cache_path",
    "compute_letterbox_params",
    "compute_rect_input_hw",
    "convert_onnx_fp32_to_mixed_fp16",
    "decode_yolov10_one2one_output",
    "detect_gpu_sm_arch",
    "detect_host_hardware_profile",
    "detect_jetson_board_model",
    "detect_trt_version_tag",
    "enumerate_dxgi_gpus",
    "export_torch_module_to_onnx",
    "export_yolov10_one2one_onnx",
    "get_cuda_vram_usage_mb",
    "get_trt_shared_logger",
    "inspect_onnx_io_contract",
    "measure_runner_latency_ms",
    "onnx_exceeds_trt_gemm_guard",
    "preferred_dml_device_ids",
    "preprocess_imagenet_nchw",
    "preprocess_yolo_letterbox_nchw",
    "sha256_full",
    "sha256_short",
    "upcast_onnx_mixed_fp16_to_fp32",
    "verify_depth_numerical_parity",
    "verify_onnx_sha256sums",
    "write_onnx_sha256sums",
]
