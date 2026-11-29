#!/usr/bin/env python3
"""
unified_inference_backend.py — Write-Once ONNX + Auto-Backend Runtime (v5.4 K0-Verified)
========================================================================================
Implements the multi-platform acceleration layer specified in:
`/KLTN-ADAS/reference/DAC_TA_KIEN_TRUC_TANG_TOC_ONNX_TENSORRT_DA_NEN_TANG.md`
and empirically calibrated via `kaggle_probe_k0.log` on NVIDIA Tesla T4 (SM 7.5,
Python 3.13, PyTorch 2.11+cu130, cuDNN 9.27, ONNX Runtime 1.32, TensorRT 11.5):

1. Portable Mixed-Precision ONNX Export (Opset 17, `dynamo=False`, Strongly-Typed FP16
   with FP32 preservation on `LayerNormalization`, `Softmax`, `ReduceMean`, `Pow`,
   `Sqrt`, and `Resize`).
2. Hardware-keyed `.engine` Cache Management (`{model_id}_{prec}_{HxW}_{sm}_trt{ver}_{sha8}.engine`).
3. `TensorRTNativeRunner` compatible across TensorRT 8.x, 10.x, and 11.x (`STRONGLY_TYPED`,
   shared singleton logger, dedicated non-default CUDA stream for `execute_async_v3`).
4. `ONNXRuntimeRunner` with configurable `cudnn_conv_algo_search="HEURISTIC"` (avoiding
   cuDNN 9 `DEFAULT` Fallback mode) and zero-copy GPU IO-Binding.
5. `trt_max_gemm_out_dim` safety guard (preventing `trt.Builder` C++ hang/OOM on gigantic
   FC layers such as UFLDv2's `2048 -> 91224` matrix) + Real-Frame Parity & Speed Gates.
"""

from __future__ import annotations

import hashlib
import inspect
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

try:
    import torch
    import torch.nn as nn
except ImportError:  # pragma: no cover
    torch = None  # type: ignore
    nn = None  # type: ignore

try:
    import onnx as _onnx_mod
except ImportError:
    _onnx_mod = None  # type: ignore

try:
    import tensorrt as trt
except ImportError:
    trt = None  # type: ignore

try:
    import onnxruntime as ort
except ImportError:
    ort = None  # type: ignore


_TRT_SHARED_LOGGER: Any = None


def get_trt_shared_logger() -> Any:
    """Return a singleton TensorRT logger to prevent duplicate-logger warnings across engines."""
    global _TRT_SHARED_LOGGER
    if _TRT_SHARED_LOGGER is None and trt is not None:
        _TRT_SHARED_LOGGER = trt.Logger(trt.Logger.WARNING)
    return _TRT_SHARED_LOGGER


def sha256_short(filepath: Path, length: int = 8) -> str:
    """Compute leading hex characters of a file's SHA-256 digest (1 MB streaming)."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while True:
            chunk = f.read(1048576)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()[:length]


def detect_gpu_sm_arch() -> str:
    """Return GPU SM tag such as 'sm75', 'sm86', 'sm87', or 'cpu'."""
    if torch is not None and torch.cuda.is_available():
        major, minor = torch.cuda.get_device_capability(0)
        return f"sm{major}{minor}"
    return "cpu"


def detect_trt_version_tag() -> str:
    """Return compact TensorRT version tag such as '1150' or '1030'."""
    if trt is not None and hasattr(trt, "__version__"):
        digits = "".join(ch for ch in str(trt.__version__) if ch.isdigit())
        return (digits + "0000")[:4]
    return "0000"


def build_engine_cache_path(
    cache_dir: Path,
    model_id: str,
    precision_mode: str,
    input_hw: Tuple[int, int],
    onnx_path: Path,
) -> Path:
    """Deterministic hardware-locked TensorRT `.engine` cache path."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    h, w = int(input_hw[0]), int(input_hw[1])
    sm_tag = detect_gpu_sm_arch()
    trt_tag = detect_trt_version_tag()
    sha8 = sha256_short(onnx_path, 8) if onnx_path.is_file() else "00000000"
    prec_clean = precision_mode.replace("_", "")
    fname = f"{model_id}_{prec_clean}_{h}x{w}_{sm_tag}_trt{trt_tag}_{sha8}.engine"
    return cache_dir / fname


def export_torch_module_to_onnx(
    model: Any,
    dummy_input: Any,
    onnx_path: Path,
    input_name: str = "input",
    output_name: str = "output",
    opset_version: int = 17,
) -> Optional[Path]:
    """Export a PyTorch module cleanly to static ONNX (Opset 17, dynamo=False, atomic write)."""
    if torch is None:
        return None
    onnx_path.parent.mkdir(parents=True, exist_ok=True)
    if onnx_path.is_file() and onnx_path.stat().st_size > 1024:
        return onnx_path

    tmp_onnx = onnx_path.with_suffix(".onnx.tmp")
    exp_kwargs: Dict[str, Any] = {
        "export_params": True,
        "opset_version": int(opset_version),
        "do_constant_folding": True,
        "input_names": [input_name],
        "output_names": [output_name],
    }
    if "dynamo" in inspect.signature(torch.onnx.export).parameters:
        exp_kwargs["dynamo"] = False
    try:
        with torch.inference_mode():
            torch.onnx.export(model.eval(), dummy_input, str(tmp_onnx), **exp_kwargs)
        if tmp_onnx.is_file() and tmp_onnx.stat().st_size > 1024:
            tmp_onnx.replace(onnx_path)
            return onnx_path
    except Exception as exc:
        print(f"  [ONNX Export ⚠️] Không xuất được {onnx_path.name} ({type(exc).__name__}: {exc})")
        if tmp_onnx.exists():
            tmp_onnx.unlink(missing_ok=True)
    return None


def convert_onnx_fp32_to_mixed_fp16(
    fp32_onnx_path: Path,
    fp16_onnx_path: Path,
    extra_block_ops: Sequence[str] = (),
) -> Optional[Path]:
    """Convert an FP32 ONNX graph into a Strongly-Typed Mixed-FP16 ONNX graph (keeping I/O
    and sensitive normalization/softmax/resize operators in FP32)."""
    if fp16_onnx_path.is_file() and fp16_onnx_path.stat().st_size > 1024:
        return fp16_onnx_path
    if _onnx_mod is None or (not fp32_onnx_path.is_file()):
        return None
    try:
        from onnxruntime.transformers.float16 import DEFAULT_OP_BLOCK_LIST, convert_float_to_float16

        model_fp32 = _onnx_mod.load(str(fp32_onnx_path))
        block_ops = sorted(
            set(DEFAULT_OP_BLOCK_LIST)
            | {"LayerNormalization", "Softmax", "ReduceMean", "Pow", "Sqrt", "Resize"}
            | set(extra_block_ops)
        )
        model_fp16 = convert_float_to_float16(model_fp32, keep_io_types=True, op_block_list=block_ops)
        fp16_onnx_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_p = fp16_onnx_path.with_suffix(".onnx.tmp")
        _onnx_mod.save(model_fp16, str(tmp_p))
        if tmp_p.is_file() and tmp_p.stat().st_size > 1024:
            tmp_p.replace(fp16_onnx_path)
            return fp16_onnx_path
    except Exception as exc:
        print(f"  [ONNX Mixed-FP16 ⚠️] Bỏ qua chuyển FP16 cho {fp32_onnx_path.name}: {exc}")
    return None


def onnx_exceeds_trt_gemm_guard(onnx_path: Path, max_gemm_dim: int = 32768) -> Tuple[bool, int]:
    """Inspect ONNX initializers to detect gigantic 2D Gemm/MatMul matrices (e.g. UFLDv2 91224x2048)
    that cause in-process `trt.Builder` tactic compilation to OOM/hang."""
    if _onnx_mod is None or (not onnx_path.is_file()) or max_gemm_dim <= 0:
        return False, 0
    try:
        m = _onnx_mod.load(str(onnx_path), load_external_data=False)
        largest_2d = 0
        for init in m.graph.initializer:
            if len(init.dims) == 2:
                d_max = int(max(init.dims))
                if d_max > largest_2d:
                    largest_2d = d_max
        return (largest_2d > int(max_gemm_dim)), largest_2d
    except Exception:
        return False, 0


def verify_depth_numerical_parity(
    ref_maps: Sequence[np.ndarray],
    cand_maps: Sequence[np.ndarray],
    mae_thresh_m: float = 0.04,
    p99_thresh_m: float = 0.15,
    max_eval_z_m: float = 40.0,
) -> Tuple[bool, Dict[str, float]]:
    """Depth Numerical Parity Gate: 0 NaN/Inf, MAE <= 0.04 m, P99 |dZ| <= 0.15 m for Z <= 40 m."""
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
    """Measure median synchronized GPU execution latency (ms) for Speed Gate comparison."""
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
    """Compute exact YOLO letterbox geometry (scale, new_w, new_h, pad_left, pad_top)."""
    tw = int(target_size)
    th = int(target_h) if target_h is not None else int(target_size)
    scale = min(float(tw) / float(orig_w), float(th) / float(orig_h))
    new_w = int(round(orig_w * scale))
    new_h = int(round(orig_h * scale))
    pad_left = (tw - new_w) // 2
    pad_top = (th - new_h) // 2
    return scale, new_w, new_h, pad_left, pad_top


def compute_rect_input_hw(orig_h: int, orig_w: int, target_size: int = 640, stride: int = 32) -> Tuple[int, int]:
    """Minimal stride-aligned rectangular network input (e.g. 375x1242 -> 224x640)."""
    scale = min(float(target_size) / float(orig_w), float(target_size) / float(orig_h))
    new_w = int(round(orig_w * scale))
    new_h = int(round(orig_h * scale))
    s = int(stride)
    return int(-(-new_h // s) * s), int(-(-new_w // s) * s)


def decode_yolov10_one2one_output(
    out_arr: np.ndarray,
    orig_h: int,
    orig_w: int,
    scale: float,
    pad_left: int,
    pad_top: int,
    conf_thresh: float,
    class_names: Dict[int, str],
    allowed_classes: set,
    vehicle_classes: set,
) -> List[Dict[str, Any]]:
    """Decode static YOLOv10 one2one [1, 300, 6] Zero-NMS output into DetectionTrack dicts."""
    arr = out_arr[0] if out_arr.ndim == 3 else out_arr
    if arr.ndim != 2 or arr.shape[1] != 6:
        raise RuntimeError(
            f"[YOLOv10 Decode FAIL-FAST] Đầu ra ONNX/TRT có shape {out_arr.shape}, không khớp hợp đồng one2one [1, 300, 6]!"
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

    dets: List[Dict[str, Any]] = []
    for i in range(len(sub)):
        cid = int(cls_ids[i])
        cname = class_names.get(cid, str(cid))
        clow = cname.lower()
        if clow in allowed_classes and x2[i] > x1[i] + 1.0 and y2[i] > y1[i] + 1.0:
            dets.append({
                "class_id": cid,
                "class": cname,
                "bbox": [float(x1[i]), float(y1[i]), float(x2[i]), float(y2[i])],
                "confidence": float(confs[i]),
                "is_vehicle": clow in vehicle_classes,
                "is_collision_target": clow not in {"traffic light", "traffic sign"},
            })
    return dets


class TensorRTNativeRunner:
    """Zero-copy GPU tensor runner using TensorRT Python API (compatible with TRT 8.x, 10.x & 11.x STRONGLY_TYPED)."""

    def __init__(
        self,
        onnx_path: Path,
        engine_path: Path,
        precision_mode: str = "fp16_mixed",
        workspace_mb: int = 1024,
        protect_norm_layers: bool = True,
        device: str = "cuda",
    ) -> None:
        if trt is None or torch is None or (not torch.cuda.is_available()):
            raise RuntimeError("TensorRT or CUDA PyTorch is not available.")
        self.device = device
        self.engine_path = engine_path
        self.logger = get_trt_shared_logger()
        self._exec_stream = torch.cuda.Stream(device=device)

        if engine_path.is_file() and engine_path.stat().st_size > 1024:
            self.engine = self._load_engine(engine_path)
        else:
            self.engine = self._build_and_cache(onnx_path, engine_path, precision_mode, workspace_mb, protect_norm_layers)

        if self.engine is None:
            raise RuntimeError(f"Failed to deserialize/build TensorRT engine for {onnx_path.name}")
        self.context = self.engine.create_execution_context()
        self._is_trt10 = hasattr(self.engine, "num_io_tensors")
        self.input_name, self.input_dtype, self.output_name, self.output_shape, self.output_dtype = self._inspect_io()

    def _load_engine(self, engine_path: Path) -> Any:
        runtime = trt.Runtime(self.logger)
        return runtime.deserialize_cuda_engine(engine_path.read_bytes())

    def _build_and_cache(
        self,
        onnx_path: Path,
        engine_path: Path,
        precision_mode: str,
        workspace_mb: int,
        protect_norm_layers: bool,
    ) -> Any:
        builder = trt.Builder(self.logger)
        has_strongly_typed = hasattr(trt, "NetworkDefinitionCreationFlag") and hasattr(
            trt.NetworkDefinitionCreationFlag, "STRONGLY_TYPED"
        )
        has_weak_fp16 = hasattr(trt, "BuilderFlag") and hasattr(trt.BuilderFlag, "FP16")

        if has_strongly_typed and (not has_weak_fp16):
            flags = 1 << int(trt.NetworkDefinitionCreationFlag.STRONGLY_TYPED)
        elif hasattr(trt, "NetworkDefinitionCreationFlag") and hasattr(trt.NetworkDefinitionCreationFlag, "EXPLICIT_BATCH"):
            flags = 1 << int(trt.NetworkDefinitionCreationFlag.EXPLICIT_BATCH)
        elif has_strongly_typed:
            flags = 1 << int(trt.NetworkDefinitionCreationFlag.STRONGLY_TYPED)
        else:
            flags = 0

        network = builder.create_network(flags)
        parser = trt.OnnxParser(network, self.logger)
        if not parser.parse_from_file(str(onnx_path)):
            errs = [str(parser.get_error(i)) for i in range(parser.num_errors)]
            raise RuntimeError("ONNX parse failed: " + "; ".join(errs))

        config = builder.create_builder_config()
        ws_bytes = int(workspace_mb) * 1024 * 1024
        if hasattr(config, "set_memory_pool_limit"):
            config.set_memory_pool_limit(trt.MemoryPoolType.WORKSPACE, ws_bytes)
        else:
            config.max_workspace_size = ws_bytes

        # Weak-typing branch only for legacy TRT 8.x / 10.x when input ONNX is pure FP32
        if has_weak_fp16 and precision_mode.startswith("fp16") and getattr(builder, "platform_has_fast_fp16", False):
            in0 = network.get_input(0)
            has_fp16_nodes = any(
                network.get_layer(li).get_output(0).dtype == trt.DataType.HALF
                for li in range(min(network.num_layers, 32))
                if network.get_layer(li).num_outputs > 0
            )
            if in0 is not None and not has_fp16_nodes:
                config.set_flag(trt.BuilderFlag.FP16)
                if protect_norm_layers:
                    if hasattr(trt.BuilderFlag, "PREFER_PRECISION_CONSTRAINTS"):
                        config.set_flag(trt.BuilderFlag.PREFER_PRECISION_CONSTRAINTS)
                    sensitive_types = {
                        getattr(trt.LayerType, name, None)
                        for name in ("NORMALIZATION", "SOFTMAX", "REDUCE", "RESIZE", "UNARY")
                    }
                    sensitive_types.discard(None)
                    for i in range(network.num_layers):
                        layer = network.get_layer(i)
                        if layer.type in sensitive_types:
                            layer.precision = trt.DataType.FLOAT
                            for o_idx in range(layer.num_outputs):
                                out_t = layer.get_output(o_idx)
                                if out_t is not None and out_t.dtype in (trt.DataType.FLOAT, trt.DataType.HALF):
                                    layer.set_output_type(o_idx, trt.DataType.FLOAT)

        serialized = builder.build_serialized_network(network, config)
        if serialized is None:
            raise RuntimeError(f"TensorRT build_serialized_network returned None for {onnx_path.name}")
        engine_bytes = bytes(serialized)
        engine_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_p = engine_path.with_suffix(".engine.tmp")
        tmp_p.write_bytes(engine_bytes)
        tmp_p.replace(engine_path)
        return trt.Runtime(self.logger).deserialize_cuda_engine(engine_bytes)

    def _inspect_io(self) -> Tuple[str, Any, str, Tuple[int, ...], Any]:
        in_name, out_name = "", ""
        in_dtype = torch.float32
        out_shape: Tuple[int, ...] = ()
        out_dtype = torch.float32
        if self._is_trt10:
            for i in range(self.engine.num_io_tensors):
                tname = self.engine.get_tensor_name(i)
                mode = self.engine.get_tensor_mode(tname)
                dt = self.engine.get_tensor_dtype(tname)
                if mode == trt.TensorIOMode.INPUT and not in_name:
                    in_name = tname
                    in_dtype = torch.float16 if dt == trt.DataType.HALF else torch.float32
                elif mode == trt.TensorIOMode.OUTPUT and not out_name:
                    out_name = tname
                    out_shape = tuple(int(d) for d in self.engine.get_tensor_shape(tname))
                    out_dtype = torch.float16 if dt == trt.DataType.HALF else torch.float32
        else:
            for i in range(self.engine.num_bindings):
                tname = self.engine.get_binding_name(i)
                dt = self.engine.get_binding_dtype(i)
                if self.engine.binding_is_input(i) and not in_name:
                    in_name = tname
                    in_dtype = torch.float16 if dt == trt.DataType.HALF else torch.float32
                elif (not self.engine.binding_is_input(i)) and not out_name:
                    out_name = tname
                    out_shape = tuple(int(d) for d in self.engine.get_binding_shape(i))
                    out_dtype = torch.float16 if dt == trt.DataType.HALF else torch.float32
        return in_name, in_dtype, out_name, out_shape, out_dtype

    def infer_gpu_tensor(self, input_tensor: Any) -> Any:
        inp = input_tensor.to(dtype=self.input_dtype).contiguous()
        out_t = torch.empty(self.output_shape, device=inp.device, dtype=self.output_dtype)
        cur_stream = torch.cuda.current_stream(inp.device)
        self._exec_stream.wait_stream(cur_stream)
        s_ptr = int(self._exec_stream.cuda_stream)
        if self._is_trt10:
            self.context.set_tensor_address(self.input_name, int(inp.data_ptr()))
            self.context.set_tensor_address(self.output_name, int(out_t.data_ptr()))
            ok = self.context.execute_async_v3(s_ptr)
        else:
            ok = self.context.execute_async_v2([int(inp.data_ptr()), int(out_t.data_ptr())], s_ptr)
        cur_stream.wait_stream(self._exec_stream)
        if not ok:
            raise RuntimeError(f"TensorRT execution failed for {self.engine_path.name}")
        return out_t


class ONNXRuntimeRunner:
    """Cross-platform ONNX Runtime runner (CUDA IO-Binding zero-copy with HEURISTIC conv search / DirectML / CPU)."""

    def __init__(
        self,
        onnx_path: Path,
        provider_priority: Sequence[str] = ("CUDAExecutionProvider", "DmlExecutionProvider", "CPUExecutionProvider"),
        conv_algo_search: str = "HEURISTIC",
    ) -> None:
        if ort is None:
            raise RuntimeError("onnxruntime is not installed.")
        avail = set(ort.get_available_providers())
        chosen: List[Any] = []
        for p in provider_priority:
            if p == "CUDAExecutionProvider" and p in avail:
                chosen.append((
                    "CUDAExecutionProvider",
                    {
                        "device_id": 0,
                        "cudnn_conv_algo_search": str(conv_algo_search),
                        "do_copy_in_default_stream": True,
                    },
                ))
            elif p in avail:
                chosen.append(p)
        if not chosen:
            chosen = ["CPUExecutionProvider"]
        opts = ort.SessionOptions()
        opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        self.session = ort.InferenceSession(str(onnx_path), sess_options=opts, providers=chosen)
        self.active_provider = self.session.get_providers()[0]
        in_meta = self.session.get_inputs()[0]
        out_meta = self.session.get_outputs()[0]
        self.input_name = in_meta.name
        self.output_name = out_meta.name
        self.in_is_fp16 = "float16" in str(in_meta.type)
        self.out_is_fp16 = "float16" in str(out_meta.type)
        self.out_shape = tuple(out_meta.shape)
        self._zero_copy = all(isinstance(d, int) and d > 0 for d in self.out_shape)

    def infer_gpu_tensor(self, input_tensor: Any) -> Any:
        if torch is not None and self.active_provider == "CUDAExecutionProvider" and input_tensor.is_cuda:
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
        arr = (
            input_tensor.detach().cpu().numpy()
            if (torch is not None and hasattr(input_tensor, "detach"))
            else np.asarray(input_tensor)
        )
        out_np = self.session.run([self.output_name], {self.input_name: arr})[0]
        if torch is not None and hasattr(input_tensor, "device"):
            return torch.from_numpy(out_np).to(input_tensor.device)
        return out_np


class UnifiedInferenceBackend:
    """Auto-Backend Router with per-model ONNX overrides, Gemm OOM guard, and transparent diagnostics."""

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
    ) -> Tuple[Optional[Any], str]:
        cfg = accel_cfg or {}
        priorities = list(
            priority_override
            if priority_override is not None
            else cfg.get("backend_priority", ["tensorrt", "onnx_cuda", "onnx_directml", "pytorch_fp16"])
        )
        precision_mode = str(cfg.get("precision_mode", "fp16_mixed"))
        workspace_mb = int(cfg.get("trt_workspace_mb", 1024))
        max_gemm_dim = int(cfg.get("trt_max_gemm_out_dim", 32768))
        conv_algo = str(cfg.get("ort_conv_algo_search", "HEURISTIC"))
        c_dir = Path(cache_dir) if cache_dir is not None else Path("engine_cache")

        def _note(msg: str) -> None:
            if notes is not None:
                notes.append(msg)
            print(f"  [UnifiedBackend ℹ️] {msg}")

        if onnx_path is None or (not onnx_path.is_file()):
            _note(f"{model_id}: không có tệp ONNX -> giữ nhánh PyTorch")
            return None, "pytorch_fp16"

        has_cuda = (torch is not None) and str(device).startswith("cuda") and torch.cuda.is_available()
        ort_avail = set(ort.get_available_providers()) if ort is not None else set()

        for cand in priorities:
            if cand == "tensorrt":
                trt_src = trt_onnx_override if (trt_onnx_override is not None and trt_onnx_override.is_file()) else onnx_path
                if not has_cuda or trt is None:
                    continue
                too_wide, wide_dim = onnx_exceeds_trt_gemm_guard(trt_src, max_gemm_dim=max_gemm_dim)
                if too_wide:
                    _note(f"{model_id}: bỏ qua trt.Builder in-process (chiều Gemm {wide_dim} > {max_gemm_dim}) -> ưu tiên ORT-CUDA")
                    continue
                try:
                    eng_path = build_engine_cache_path(c_dir, model_id, precision_mode, input_hw, trt_src)
                    runner = TensorRTNativeRunner(
                        onnx_path=trt_src,
                        engine_path=eng_path,
                        precision_mode=precision_mode,
                        workspace_mb=workspace_mb,
                        protect_norm_layers=protect_norm_layers,
                        device=device,
                    )
                    return runner, f"tensorrt_{precision_mode}"
                except Exception as exc:
                    _note(f"TensorRT fallback ({model_id}): {type(exc).__name__}: {exc}")

            elif cand == "onnx_cuda":
                if not has_cuda or ("CUDAExecutionProvider" not in ort_avail):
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
                if "DmlExecutionProvider" not in ort_avail:
                    continue
                try:
                    runner = ONNXRuntimeRunner(
                        onnx_path,
                        ("DmlExecutionProvider", "CPUExecutionProvider"),
                        conv_algo_search=conv_algo,
                    )
                    if runner.active_provider == "DmlExecutionProvider":
                        return runner, "onnx_directml"
                except Exception as exc:
                    _note(f"ORT-DirectML fallback ({model_id}): {type(exc).__name__}: {exc}")

            elif cand == "pytorch_fp16":
                return None, "pytorch_fp16"

        return None, "pytorch_fp16"


if __name__ == "__main__":
    sc, nw, nh, pl, pt = compute_letterbox_params(375, 1242, 640)
    assert nw == 640 and nh == 193 and pl == 0 and pt == 223
    rh, rw = compute_rect_input_hw(375, 1242, 640, 32)
    assert (rh, rw) == (224, 640)
    _, nw2, nh2, pl2, pt2 = compute_letterbox_params(375, 1242, 640, target_h=rh)
    assert nw2 == 640 and nh2 == 193 and pl2 == 0 and pt2 == 15
    ref_z = [np.linspace(2.0, 40.0, 200, dtype=np.float32).reshape(10, 20)]
    cand_ok = [ref_z[0] + 0.015]
    cand_bad = [ref_z[0] + 0.09]
    ok1, st1 = verify_depth_numerical_parity(ref_z, cand_ok)
    ok2, _ = verify_depth_numerical_parity(ref_z, cand_bad)
    assert ok1 is True and ok2 is False
    # Fail-fast check on malformed YOLOv10 output shape (e.g. (1, 14, 8400) from v5.3)
    caught_bad_shape = False
    try:
        decode_yolov10_one2one_output(np.zeros((1, 14, 8400), dtype=np.float32), 375, 1242, sc, pl, pt, 0.25, {0: "car"}, {"car"}, {"car"})
    except RuntimeError:
        caught_bad_shape = True
    assert caught_bad_shape is True
    r_none, b_tag = UnifiedInferenceBackend.build_runner("test", None, (154, 518))
    assert r_none is None and b_tag == "pytorch_fp16"
    print(f"[UnifiedInferenceBackend v5.4 PASS] letterbox={(nw, nh, pt)} | rect={(rh, rw, pt2)} | parity={st1} | shape_guard={caught_bad_shape} | fallback={b_tag}")
