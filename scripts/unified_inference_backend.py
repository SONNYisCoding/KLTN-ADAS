#!/usr/bin/env python3
"""
Unified Cross-Platform Inference Backend (Write-Once ONNX + TensorRT Mixed-Precision / ORT Auto-Router)
=======================================================================================================
Shared inference acceleration module for KLTN-ADAS across:
  1. Kaggle Tesla T4 GPU (SM 7.5 — TensorRT FP16 Mixed-Precision / ONNX Runtime CUDA -> <= 35 ms)
  2. Windows 10/11 x64 (NVIDIA RTX TensorRT/CUDA or Intel/AMD iGPU DirectML)
  3. NVIDIA Jetson Orin Nano / NX / AGX (Linux aarch64 — JetPack Native TensorRT)

Key engineering guarantees:
  - Hardware-safe .engine cache keying: {model_id}_{precision}_{H}x{W}_{gpu_sm}_trt{ver}_{onnx_sha8}.engine
  - ViT-S FP16 overflow protection: keeps LayerNorm / Softmax / Reduce / Pow / Sqrt / Resize in FP32
  - Depth Numerical Parity Gate: verifies 0 NaN/Inf and MAE <= 0.04 m vs PyTorch FP32 reference
  - Automatic graceful fallback: TensorRT Native -> ONNX Runtime CUDA -> ONNX DirectML -> PyTorch AMP.
"""

from __future__ import annotations

import hashlib
import inspect
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple
import numpy as np

try:
    import torch
except ImportError:
    torch = None  # type: ignore

try:
    import tensorrt as trt
except ImportError:
    trt = None  # type: ignore

try:
    import onnxruntime as ort
except ImportError:
    ort = None  # type: ignore


def sha256_short(path: Path, n_chars: int = 8) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1048576)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()[:n_chars]


def get_gpu_sm_tag() -> str:
    if torch is not None and torch.cuda.is_available():
        maj, min_v = torch.cuda.get_device_capability(0)
        return f"sm{maj}{min_v}"
    return "cpu"


def build_engine_cache_path(
    cache_dir: Path,
    model_id: str,
    precision_mode: str,
    input_hw: Tuple[int, int],
    onnx_path: Path,
) -> Path:
    cache_dir.mkdir(parents=True, exist_ok=True)
    sm_tag = get_gpu_sm_tag()
    trt_ver = str(getattr(trt, "__version__", "0")).replace(".", "")[:4] if trt is not None else "0000"
    sha8 = sha256_short(onnx_path, 8) if onnx_path.is_file() else "00000000"
    h_in, w_in = int(input_hw[0]), int(input_hw[1])
    fname = f"{model_id}_{precision_mode}_{h_in}x{w_in}_{sm_tag}_trt{trt_ver}_{sha8}.engine"
    return cache_dir / fname


def export_torch_module_to_onnx(
    model: Any,
    dummy_input: Any,
    onnx_path: Path,
    input_name: str = "input",
    output_name: str = "output",
    opset_version: int = 17,
) -> Path:
    """Export a PyTorch module cleanly in FP32 to static ONNX (Opset 17, dynamo=False for PyTorch 2.6+ compat)."""
    onnx_path.parent.mkdir(parents=True, exist_ok=True)
    if onnx_path.is_file() and onnx_path.stat().st_size > 1024:
        return onnx_path
    model_cpu_or_dev = model.eval()
    exp_kwargs: Dict[str, Any] = {
        "export_params": True,
        "opset_version": int(opset_version),
        "do_constant_folding": True,
        "input_names": [input_name],
        "output_names": [output_name],
    }
    if "dynamo" in inspect.signature(torch.onnx.export).parameters:
        exp_kwargs["dynamo"] = False
    with torch.no_grad():
        torch.onnx.export(
            model_cpu_or_dev,
            dummy_input,
            str(onnx_path),
            **exp_kwargs,
        )
    return onnx_path


def verify_depth_numerical_parity(
    ref_maps: Sequence[np.ndarray],
    cand_maps: Sequence[np.ndarray],
    mae_thresh_m: float = 0.04,
    p99_thresh_m: float = 0.15,
    max_eval_z_m: float = 40.0,
) -> Tuple[bool, Dict[str, float]]:
    """Verify 0 NaN/Inf and numerical parity between accelerated engine and PyTorch FP32 reference."""
    errs = []
    for ref_d, cand_d in zip(ref_maps, cand_maps):
        if cand_d is None or (not np.isfinite(cand_d).all()):
            return False, {"mae_m": 999.0, "p99_m": 999.0, "has_nan": 1.0}
        if ref_d.shape != cand_d.shape:
            return False, {"mae_m": 999.0, "p99_m": 999.0, "shape_mismatch": 1.0}
        mask = np.isfinite(ref_d) & (ref_d >= 1.0) & (ref_d <= float(max_eval_z_m))
        if np.any(mask):
            errs.append(np.abs(cand_d[mask].astype(np.float64) - ref_d[mask].astype(np.float64)))
    if not errs:
        return True, {"mae_m": 0.0, "p99_m": 0.0, "has_nan": 0.0}
    all_e = np.concatenate(errs)
    mae_v = float(np.mean(all_e))
    p99_v = float(np.percentile(all_e, 99))
    passed = (mae_v <= float(mae_thresh_m)) and (p99_v <= float(p99_thresh_m))
    return passed, {"mae_m": round(mae_v, 5), "p99_m": round(p99_v, 5), "has_nan": 0.0}


def compute_letterbox_params(
    orig_h: int, orig_w: int, target_size: int = 640, target_h: Optional[int] = None
) -> Tuple[float, int, int, int, int]:
    """Compute exact YOLO letterbox geometry (scale, new_w, new_h, pad_left, pad_top).
    target_size is the network width; target_h (optional) enables rectangular inputs such as 224x640."""
    tw = int(target_size)
    th = int(target_h) if target_h is not None else int(target_size)
    scale = min(float(tw) / float(orig_w), float(th) / float(orig_h))
    new_w = int(round(orig_w * scale))
    new_h = int(round(orig_h * scale))
    pad_left = (tw - new_w) // 2
    pad_top = (th - new_h) // 2
    return scale, new_w, new_h, pad_left, pad_top


def compute_rect_input_hw(orig_h: int, orig_w: int, target_size: int = 640, stride: int = 32) -> Tuple[int, int]:
    """Minimal stride-aligned rectangular network input (Ultralytics rect letterbox), e.g. 375x1242 -> 224x640."""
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
    """Decode static YOLOv10 one2one [1, 300, 6] NMS-free output into DetectionTrack dicts."""
    arr = out_arr[0] if out_arr.ndim == 3 else out_arr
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
    cls_ids = sub[:, 5].astype(int)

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
    """Zero-copy PyTorch-GPU TensorRT FP16 Mixed-Precision Engine runner (supports TRT 8.x & 10.x)."""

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
            raise RuntimeError("TensorRTNativeRunner requires tensorrt + CUDA PyTorch.")
        self.device = device
        self.logger = trt.Logger(trt.Logger.WARNING)
        if engine_path.is_file() and engine_path.stat().st_size > 1024:
            runtime = trt.Runtime(self.logger)
            self.engine = runtime.deserialize_cuda_engine(engine_path.read_bytes())
        else:
            self.engine = self._build_and_cache(onnx_path, engine_path, precision_mode, workspace_mb, protect_norm_layers)
        if self.engine is None:
            raise RuntimeError(f"Failed to load/build TensorRT engine: {engine_path.name}")
        self.context = self.engine.create_execution_context()
        self._is_v10 = hasattr(self.engine, "num_io_tensors")
        self.input_name, self.input_dtype, self.output_name, self.output_shape, self.output_dtype = self._inspect_io()

    def _build_and_cache(
        self,
        onnx_path: Path,
        engine_path: Path,
        precision_mode: str,
        workspace_mb: int,
        protect_norm_layers: bool,
    ) -> Any:
        builder = trt.Builder(self.logger)
        if hasattr(trt, "NetworkDefinitionCreationFlag") and hasattr(trt.NetworkDefinitionCreationFlag, "EXPLICIT_BATCH"):
            network = builder.create_network(1 << int(trt.NetworkDefinitionCreationFlag.EXPLICIT_BATCH))
        else:
            network = builder.create_network()
        parser = trt.OnnxParser(network, self.logger)
        if hasattr(parser, "parse_from_file"):
            ok_parse = parser.parse_from_file(str(onnx_path))
        else:
            with open(onnx_path, "rb") as f:
                ok_parse = parser.parse(f.read())
        if not ok_parse:
            errs = [str(parser.get_error(i)) for i in range(parser.num_errors)]
            raise RuntimeError(f"ONNX parse failed for {onnx_path.name}: {'; '.join(errs[:3])}")

        config = builder.create_builder_config()
        ws_bytes = int(workspace_mb) * (1024 ** 2)
        if hasattr(config, "set_memory_pool_limit"):
            config.set_memory_pool_limit(trt.MemoryPoolType.WORKSPACE, ws_bytes)
        else:
            config.max_workspace_size = ws_bytes

        if precision_mode.startswith("fp16") and builder.platform_has_fast_fp16:
            config.set_flag(trt.BuilderFlag.FP16)
            if protect_norm_layers:
                if hasattr(trt.BuilderFlag, "PREFER_PRECISION_CONSTRAINTS"):
                    config.set_flag(trt.BuilderFlag.PREFER_PRECISION_CONSTRAINTS)
                sensitive_types = {
                    getattr(trt.LayerType, name, None)
                    for name in ("NORMALIZATION", "SOFTMAX", "REDUCE", "RESIZE", "UNARY")
                }
                sensitive_types.discard(None)
                for idx in range(network.num_layers):
                    layer = network.get_layer(idx)
                    if layer.type in sensitive_types:
                        layer.precision = trt.DataType.FLOAT
                        for oi in range(layer.num_outputs):
                            if layer.get_output(oi).dtype in (trt.DataType.FLOAT, trt.DataType.HALF):
                                layer.set_output_type(oi, trt.DataType.FLOAT)

        plan = builder.build_serialized_network(network, config)
        if plan is None:
            raise RuntimeError(f"TensorRT build_serialized_network returned None for {onnx_path.name}")
        engine_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_e = engine_path.with_suffix(".engine.tmp")
        tmp_e.write_bytes(bytes(plan))
        tmp_e.replace(engine_path)
        runtime = trt.Runtime(self.logger)
        return runtime.deserialize_cuda_engine(bytes(plan))

    def _inspect_io(self) -> Tuple[str, Any, str, Tuple[int, ...], Any]:
        in_name, in_dt, out_name, out_shape, out_dt = "", torch.float32, "", (), torch.float32
        if self._is_v10:
            for i in range(self.engine.num_io_tensors):
                tname = self.engine.get_tensor_name(i)
                mode = self.engine.get_tensor_mode(tname)
                if mode == trt.TensorIOMode.INPUT and not in_name:
                    in_name = tname
                    dt_i = self.engine.get_tensor_dtype(tname)
                    in_dt = torch.float16 if dt_i == trt.DataType.HALF else torch.float32
                elif mode == trt.TensorIOMode.OUTPUT and not out_name:
                    out_name = tname
                    out_shape = tuple(int(d) for d in self.engine.get_tensor_shape(tname))
                    dt = self.engine.get_tensor_dtype(tname)
                    out_dt = torch.float16 if dt == trt.DataType.HALF else torch.float32
        else:
            for i in range(self.engine.num_bindings):
                tname = self.engine.get_binding_name(i)
                if self.engine.binding_is_input(i) and not in_name:
                    in_name = tname
                    dt_i = self.engine.get_binding_dtype(i)
                    in_dt = torch.float16 if dt_i == trt.DataType.HALF else torch.float32
                elif (not self.engine.binding_is_input(i)) and not out_name:
                    out_name = tname
                    out_shape = tuple(int(d) for d in self.engine.get_binding_shape(i))
                    dt = self.engine.get_binding_dtype(i)
                    out_dt = torch.float16 if dt == trt.DataType.HALF else torch.float32
        return in_name, in_dt, out_name, out_shape, out_dt

    def infer_gpu_tensor(self, input_tensor: Any) -> Any:
        inp = input_tensor.to(dtype=self.input_dtype).contiguous()
        out_t = torch.empty(self.output_shape, device=inp.device, dtype=self.output_dtype)
        stream_ptr = torch.cuda.current_stream().cuda_stream
        if self._is_v10:
            self.context.set_tensor_address(self.input_name, int(inp.data_ptr()))
            self.context.set_tensor_address(self.output_name, int(out_t.data_ptr()))
            self.context.execute_async_v3(stream_ptr)
        else:
            bindings = [int(inp.data_ptr()), int(out_t.data_ptr())]
            self.context.execute_async_v2(bindings, stream_ptr)
        return out_t


class ONNXRuntimeRunner:
    """Cross-platform ONNX Runtime runner supporting CUDA IO-Binding (zero-copy into torch buffers), DirectML & CPU."""

    def __init__(self, onnx_path: Path, provider_priority: Sequence[str] = ("CUDAExecutionProvider", "DmlExecutionProvider", "CPUExecutionProvider")) -> None:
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
                        "cudnn_conv_algo_search": "DEFAULT",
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
            # ORT uses its own CUDA stream: make sure the torch producer kernels have finished
            torch.cuda.current_stream().synchronize()
            if self._zero_copy:
                out_t = torch.empty(self.out_shape, device=inp.device, dtype=torch.float16 if self.out_is_fp16 else torch.float32)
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
        arr = input_tensor.detach().cpu().numpy() if (torch is not None and hasattr(input_tensor, "detach")) else np.asarray(input_tensor)
        out_np = self.session.run([self.output_name], {self.input_name: arr})[0]
        if torch is not None and hasattr(input_tensor, "device"):
            return torch.from_numpy(out_np).to(input_tensor.device)
        return out_np


class CUDAGraphRunner:
    """Static-shape CUDA Graph capture of a PyTorch module.
    Replays hundreds of kernels with a single launch, removing per-op Python / kernel-launch overhead
    (the dominant cost of eager ViT-S / ResNet-18 inference on slow host CPUs). Needs no extra packages.
    NOTE: the returned tensor is a static buffer overwritten by the next replay (consume it before the next call)."""

    def __init__(
        self,
        module: Any,
        input_shape: Sequence[int],
        device: str = "cuda",
        input_dtype: Any = None,
        use_autocast: bool = False,
        warmup_iters: int = 3,
    ) -> None:
        if torch is None or (not torch.cuda.is_available()):
            raise RuntimeError("CUDAGraphRunner requires CUDA PyTorch.")
        self.module = module
        self.use_autocast = bool(use_autocast)
        dt = input_dtype if input_dtype is not None else torch.float32
        self.static_in = torch.zeros(tuple(int(d) for d in input_shape), device=device, dtype=dt)
        side = torch.cuda.Stream()
        side.wait_stream(torch.cuda.current_stream())
        with torch.no_grad(), torch.cuda.stream(side):
            for _ in range(max(1, int(warmup_iters))):
                self._forward()
        torch.cuda.current_stream().wait_stream(side)
        torch.cuda.synchronize()
        self.graph = torch.cuda.CUDAGraph()
        with torch.no_grad():
            with torch.cuda.graph(self.graph):
                self.static_out = self._forward()
        torch.cuda.synchronize()

    def _forward(self) -> Any:
        if self.use_autocast:
            with torch.autocast(device_type="cuda", dtype=torch.float16, cache_enabled=False):
                return self.module(self.static_in)
        return self.module(self.static_in)

    def infer_gpu_tensor(self, input_tensor: Any) -> Any:
        self.static_in.copy_(input_tensor)
        self.graph.replay()
        return self.static_out


class UnifiedInferenceBackend:
    """Automatic backend router: TensorRT Native -> ONNX CUDA -> ONNX DirectML -> (CUDA Graph, handled by adapters) -> PyTorch."""

    @staticmethod
    def build_runner(
        model_id: str,
        onnx_path: Optional[Path],
        input_hw: Tuple[int, int],
        accel_cfg: Dict[str, Any],
        cache_dir: Path,
        protect_norm_layers: bool = True,
        device: str = "cuda",
        notes: Optional[List[str]] = None,
    ) -> Tuple[Optional[Any], str]:
        def _note(msg: str) -> None:
            print(f"  [UnifiedBackend ⚠️] {msg}")
            if notes is not None:
                notes.append(msg)

        if onnx_path is None or (not onnx_path.is_file()):
            _note(f"{model_id}: no ONNX file available -> skip TensorRT/ORT")
            return None, "pytorch_fp16"

        priorities = list(accel_cfg.get("backend_priority", ["tensorrt", "onnx_cuda", "onnx_directml", "pytorch_fp16"]))
        prec = str(accel_cfg.get("precision_mode", "fp16_mixed"))
        ws_mb = int(accel_cfg.get("trt_workspace_mb", 1024))
        has_cuda = (torch is not None) and str(device).startswith("cuda") and torch.cuda.is_available()

        for cand in priorities:
            if cand == "tensorrt" and has_cuda and trt is not None:
                try:
                    eng_p = build_engine_cache_path(cache_dir, model_id, prec, input_hw, onnx_path)
                    runner = TensorRTNativeRunner(
                        onnx_path=onnx_path,
                        engine_path=eng_p,
                        precision_mode=prec,
                        workspace_mb=ws_mb,
                        protect_norm_layers=protect_norm_layers,
                        device=device,
                    )
                    return runner, f"tensorrt_{prec}"
                except Exception as exc:
                    _note(f"{model_id}: TensorRT fallback ({type(exc).__name__}: {exc})")
            elif cand == "tensorrt" and has_cuda and trt is None:
                _note(f"{model_id}: tensorrt module not installed")
            elif cand == "onnx_cuda" and has_cuda and ort is not None and "CUDAExecutionProvider" in ort.get_available_providers():
                try:
                    return ONNXRuntimeRunner(onnx_path, ("CUDAExecutionProvider", "CPUExecutionProvider")), "onnx_cuda"
                except Exception as exc:
                    _note(f"{model_id}: ORT-CUDA fallback ({type(exc).__name__}: {exc})")
            elif cand == "onnx_cuda" and has_cuda:
                _note(f"{model_id}: onnxruntime CUDAExecutionProvider unavailable")
            elif cand == "onnx_directml" and ort is not None and "DmlExecutionProvider" in ort.get_available_providers():
                try:
                    return ONNXRuntimeRunner(onnx_path, ("DmlExecutionProvider", "CPUExecutionProvider")), "onnx_directml"
                except Exception as exc:
                    _note(f"{model_id}: ORT-DirectML fallback ({type(exc).__name__}: {exc})")
            elif cand in ("pytorch_cudagraph", "pytorch_fp16"):
                return None, "pytorch_fp16"
        return None, "pytorch_fp16"


if __name__ == "__main__":
    # Self-test cache keying, YOLOv10 one2one letterbox decoding, Parity Gate & graceful fallback
    s, nw, nh, pl, pt = compute_letterbox_params(375, 1242, 640)
    assert nw == 640 and nh == 193 and pl == 0 and pt == 223, f"Unexpected letterbox: {(s, nw, nh, pl, pt)}"
    rh, rw = compute_rect_input_hw(375, 1242, 640, 32)
    assert (rh, rw) == (224, 640), f"Unexpected rect input: {(rh, rw)}"
    _, nw_r, nh_r, pl_r, pt_r = compute_letterbox_params(375, 1242, rw, target_h=rh)
    assert (nw_r, nh_r, pl_r, pt_r) == (640, 193, 0, 15), f"Unexpected rect letterbox: {(nw_r, nh_r, pl_r, pt_r)}"

    dummy_out = np.zeros((1, 300, 6), dtype=np.float32)
    dummy_out[0, 0] = [100.0, 260.0, 220.0, 360.0, 0.91, 2.0]
    dets = decode_yolov10_one2one_output(
        dummy_out, 375, 1242, s, pl, pt, 0.25, {2: "car"}, {"car"}, {"car"}
    )
    assert len(dets) == 1 and dets[0]["class"] == "car" and dets[0]["bbox"][0] > 190.0, f"Bad decode: {dets}"

    ref_d = np.full((154, 518), 12.5, dtype=np.float32)
    ok_good, st_good = verify_depth_numerical_parity([ref_d], [ref_d + 0.015], mae_thresh_m=0.04)
    assert ok_good and st_good["mae_m"] <= 0.02, f"Parity should pass: {st_good}"
    bad_d = ref_d.copy()
    bad_d[10, 10] = np.nan
    ok_nan, _ = verify_depth_numerical_parity([ref_d], [bad_d], mae_thresh_m=0.04)
    assert not ok_nan, "Parity gate must reject NaN!"

    notes_t: List[str] = []
    runner, bname = UnifiedInferenceBackend.build_runner("test", None, (154, 518), {}, Path("./tmp_cache"), device="cpu", notes=notes_t)
    assert runner is None and bname == "pytorch_fp16" and len(notes_t) == 1, f"Expected graceful fallback, got {bname} {notes_t}"
    print(f"[UnifiedInferenceBackend PASS] letterbox={(nw, nh, pt)} | rect={(rh, rw, pt_r)} | parity={st_good} | fallback={bname}")
