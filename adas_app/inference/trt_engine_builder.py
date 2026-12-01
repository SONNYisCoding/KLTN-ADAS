"""
`adas_app/inference/trt_engine_builder.py` — Hardware Detection, SM-Locked Cache & TensorRT Runner
==================================================================================================
Implements Section 2.2 & Section 7.3 of:
`/KLTN-ADAS/reference/DAC_TA_KIEN_TRUC_TANG_TOC_ONNX_TENSORRT_DA_NEN_TANG.md`

Supports:
  - TensorRT `8.x`, `10.x`, and `11.x` (`STRONGLY_TYPED` + dedicated non-default CUDA stream).
  - Both PyTorch-CUDA zero-copy tensors (`infer_gpu_tensor`) AND pure-NumPy standalone execution
    via lightweight `ctypes` `cudart` bindings (`_CudaRtLite`) on NVIDIA Jetson Orin Nano /
    Windows RTX even when PyTorch is not installed.
  - Hardware-keyed `.engine` filenames: `{model_id}_{prec}_{HxW}_{sm}_trt{ver}_{sha8}.engine`.
"""

from __future__ import annotations

import ctypes
import ctypes.util
import platform
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

from adas_app.inference.onnx_exporter import sha256_short

try:
    import torch
except ImportError:  # pragma: no cover
    torch = None  # type: ignore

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


class _CudaRtLite:
    """Minimal `ctypes` CUDA Runtime (`cudart`) wrapper enabling TensorRT execution & VRAM telemetry without PyTorch."""

    _MEMCPY_HTOD = 1
    _MEMCPY_DTOH = 2
    _ATTR_CC_MAJOR = 75
    _ATTR_CC_MINOR = 76

    def __init__(self) -> None:
        self._lib: Any = None
        self._load_library()

    def _load_library(self) -> None:
        candidates = []
        if platform.system().lower() == "windows":
            candidates.extend(["cudart64_12.dll", "cudart64_13.dll", "cudart64_110.dll"])
            found = ctypes.util.find_library("cudart64_12") or ctypes.util.find_library("cudart")
            if found:
                candidates.append(found)
        else:
            candidates.extend(
                [
                    "libcudart.so",
                    "libcudart.so.12",
                    "libcudart.so.11.0",
                    "/usr/local/cuda/lib64/libcudart.so",
                    "/usr/lib/aarch64-linux-gnu/libcudart.so",
                ]
            )
            found = ctypes.util.find_library("cudart")
            if found:
                candidates.append(found)

        for name in candidates:
            try:
                lib = ctypes.CDLL(name)
                lib.cudaGetDeviceCount.argtypes = [ctypes.POINTER(ctypes.c_int)]
                lib.cudaGetDeviceCount.restype = ctypes.c_int
                cnt = ctypes.c_int(0)
                if lib.cudaGetDeviceCount(ctypes.byref(cnt)) == 0 and cnt.value > 0:
                    self._configure_signatures(lib)
                    self._lib = lib
                    return
            except Exception:
                continue

    @staticmethod
    def _configure_signatures(lib: Any) -> None:
        lib.cudaDeviceGetAttribute.argtypes = [ctypes.POINTER(ctypes.c_int), ctypes.c_int, ctypes.c_int]
        lib.cudaDeviceGetAttribute.restype = ctypes.c_int
        lib.cudaMemGetInfo.argtypes = [ctypes.POINTER(ctypes.c_size_t), ctypes.POINTER(ctypes.c_size_t)]
        lib.cudaMemGetInfo.restype = ctypes.c_int
        lib.cudaMalloc.argtypes = [ctypes.POINTER(ctypes.c_void_p), ctypes.c_size_t]
        lib.cudaMalloc.restype = ctypes.c_int
        lib.cudaFree.argtypes = [ctypes.c_void_p]
        lib.cudaFree.restype = ctypes.c_int
        lib.cudaStreamCreate.argtypes = [ctypes.POINTER(ctypes.c_void_p)]
        lib.cudaStreamCreate.restype = ctypes.c_int
        lib.cudaStreamDestroy.argtypes = [ctypes.c_void_p]
        lib.cudaStreamDestroy.restype = ctypes.c_int
        lib.cudaStreamSynchronize.argtypes = [ctypes.c_void_p]
        lib.cudaStreamSynchronize.restype = ctypes.c_int
        lib.cudaMemcpyAsync.argtypes = [
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.c_size_t,
            ctypes.c_int,
            ctypes.c_void_p,
        ]
        lib.cudaMemcpyAsync.restype = ctypes.c_int

    @property
    def available(self) -> bool:
        return self._lib is not None

    def get_compute_capability(self, device_id: int = 0) -> Optional[Tuple[int, int]]:
        if self._lib is None:
            return None
        maj, minr = ctypes.c_int(0), ctypes.c_int(0)
        r1 = self._lib.cudaDeviceGetAttribute(ctypes.byref(maj), self._ATTR_CC_MAJOR, int(device_id))
        r2 = self._lib.cudaDeviceGetAttribute(ctypes.byref(minr), self._ATTR_CC_MINOR, int(device_id))
        if r1 == 0 and r2 == 0 and maj.value > 0:
            return int(maj.value), int(minr.value)
        return None

    def get_mem_info_mb(self) -> Optional[Tuple[float, float]]:
        if self._lib is None:
            return None
        free_b, total_b = ctypes.c_size_t(0), ctypes.c_size_t(0)
        if self._lib.cudaMemGetInfo(ctypes.byref(free_b), ctypes.byref(total_b)) == 0 and total_b.value > 0:
            used_mb = (total_b.value - free_b.value) / (1024.0 * 1024.0)
            tot_mb = total_b.value / (1024.0 * 1024.0)
            return round(used_mb, 2), round(tot_mb, 2)
        return None

    def malloc(self, nbytes: int) -> int:
        ptr = ctypes.c_void_p(0)
        rc = self._lib.cudaMalloc(ctypes.byref(ptr), ctypes.c_size_t(nbytes))
        if rc != 0 or not ptr.value:
            raise RuntimeError(f"cudaMalloc({nbytes} bytes) failed with code {rc}")
        return int(ptr.value)

    def free(self, ptr: int) -> None:
        if self._lib is not None and ptr:
            self._lib.cudaFree(ctypes.c_void_p(ptr))

    def stream_create(self) -> int:
        st = ctypes.c_void_p(0)
        rc = self._lib.cudaStreamCreate(ctypes.byref(st))
        if rc != 0:
            raise RuntimeError(f"cudaStreamCreate failed with code {rc}")
        return int(st.value or 0)

    def stream_destroy(self, stream_ptr: int) -> None:
        if self._lib is not None and stream_ptr:
            self._lib.cudaStreamDestroy(ctypes.c_void_p(stream_ptr))

    def stream_sync(self, stream_ptr: int) -> None:
        rc = self._lib.cudaStreamSynchronize(ctypes.c_void_p(stream_ptr))
        if rc != 0:
            raise RuntimeError(f"cudaStreamSynchronize failed with code {rc}")

    def memcpy_htod_async(self, dst_dev: int, src_host_ptr: int, nbytes: int, stream_ptr: int) -> None:
        rc = self._lib.cudaMemcpyAsync(
            ctypes.c_void_p(dst_dev),
            ctypes.c_void_p(src_host_ptr),
            ctypes.c_size_t(nbytes),
            self._MEMCPY_HTOD,
            ctypes.c_void_p(stream_ptr),
        )
        if rc != 0:
            raise RuntimeError(f"cudaMemcpyAsync HtoD failed with code {rc}")

    def memcpy_dtoh_async(self, dst_host_ptr: int, src_dev: int, nbytes: int, stream_ptr: int) -> None:
        rc = self._lib.cudaMemcpyAsync(
            ctypes.c_void_p(dst_host_ptr),
            ctypes.c_void_p(src_dev),
            ctypes.c_size_t(nbytes),
            self._MEMCPY_DTOH,
            ctypes.c_void_p(stream_ptr),
        )
        if rc != 0:
            raise RuntimeError(f"cudaMemcpyAsync DtoH failed with code {rc}")


_CUDART = _CudaRtLite()


def detect_jetson_board_model() -> Optional[str]:
    """Detect NVIDIA Jetson board name (e.g. `'NVIDIA Jetson Orin Nano Developer Kit'`) on Linux aarch64."""
    dt_model = Path("/proc/device-tree/model")
    if dt_model.is_file():
        try:
            txt = dt_model.read_bytes().replace(b"\x00", b"").decode("utf-8", errors="ignore").strip()
            if "jetson" in txt.lower() or "orin" in txt.lower() or "tegra" in txt.lower():
                return txt
        except Exception:
            pass
    if Path("/etc/nv_tegra_release").is_file():
        return "NVIDIA Jetson (nv_tegra)"
    return None


def detect_gpu_sm_arch() -> str:
    """Return GPU SM tag such as `'sm75'`, `'sm86'`, `'sm87'`, or `'cpu'`."""
    if torch is not None and torch.cuda.is_available():
        major, minor = torch.cuda.get_device_capability(0)
        return f"sm{major}{minor}"
    cc = _CUDART.get_compute_capability(0)
    if cc is not None:
        return f"sm{cc[0]}{cc[1]}"
    j_model = detect_jetson_board_model()
    if j_model and "orin" in j_model.lower():
        return "sm87"
    return "cpu"


def detect_trt_version_tag() -> str:
    """Return compact TensorRT version tag such as `'1150'` or `'1030'`."""
    if trt is not None and hasattr(trt, "__version__"):
        digits = "".join(ch for ch in str(trt.__version__) if ch.isdigit())
        return (digits + "0000")[:4]
    return "0000"


def get_cuda_vram_usage_mb() -> Tuple[float, float]:
    """Return `(used_mb, total_mb)` across all CUDA runtimes (`torch`, `TensorRT`, `ORT-CUDA`), or `(0.0, 0.0)`."""
    if torch is not None and torch.cuda.is_available():
        try:
            free_b, total_b = torch.cuda.mem_get_info(0)
            return round((total_b - free_b) / (1024.0 * 1024.0), 2), round(total_b / (1024.0 * 1024.0), 2)
        except Exception:
            pass
    info = _CUDART.get_mem_info_mb()
    if info is not None:
        return info
    return 0.0, 0.0


def enumerate_dxgi_gpus() -> List[Dict[str, Any]]:
    """Enumerate physical Windows DirectX (`DXGI 1.1`) hardware adapters in exact `DmlExecutionProvider` ordinal order.
    Filters out `DXGI_ADAPTER_FLAG_SOFTWARE` (`Microsoft Basic Render Driver`) and reports discrete vs integrated GPUs."""
    if platform.system().lower() != "windows" or not hasattr(ctypes, "windll"):
        return []
    try:
        from ctypes import wintypes

        class _LUID(ctypes.Structure):
            _fields_ = [("LowPart", wintypes.DWORD), ("HighPart", wintypes.LONG)]

        class _DXGI_ADAPTER_DESC1(ctypes.Structure):
            _fields_ = [
                ("Description", wintypes.WCHAR * 128),
                ("VendorId", wintypes.UINT),
                ("DeviceId", wintypes.UINT),
                ("SubSysId", wintypes.UINT),
                ("Revision", wintypes.UINT),
                ("DedicatedVideoMemory", ctypes.c_size_t),
                ("DedicatedSystemMemory", ctypes.c_size_t),
                ("SharedSystemMemory", ctypes.c_size_t),
                ("AdapterLuid", _LUID),
                ("Flags", wintypes.UINT),
            ]

        class _GUID(ctypes.Structure):
            _fields_ = [
                ("Data1", wintypes.DWORD),
                ("Data2", wintypes.WORD),
                ("Data3", wintypes.WORD),
                ("Data4", ctypes.c_ubyte * 8),
            ]

        # IID_IDXGIFactory1 = {770aae78-f26f-4dba-a829-253c83d1b387}
        iid_factory1 = _GUID(
            0x770AAE78,
            0xF26F,
            0x4DBA,
            (ctypes.c_ubyte * 8)(0xA8, 0x29, 0x25, 0x3C, 0x83, 0xD1, 0xB3, 0x87),
        )
        dxgi = ctypes.windll.dxgi  # type: ignore[attr-defined]
        factory = ctypes.c_void_p()
        if dxgi.CreateDXGIFactory1(ctypes.byref(iid_factory1), ctypes.byref(factory)) != 0 or not factory.value:
            return []

        vtbl = ctypes.cast(ctypes.cast(factory, ctypes.POINTER(ctypes.c_void_p))[0], ctypes.POINTER(ctypes.c_void_p))
        enum_adapters1 = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, wintypes.UINT, ctypes.POINTER(ctypes.c_void_p))(vtbl[12])
        release_factory = ctypes.WINFUNCTYPE(wintypes.ULONG, ctypes.c_void_p)(vtbl[2])

        gpus: List[Dict[str, Any]] = []
        try:
            idx = 0
            while idx < 16:
                adapter = ctypes.c_void_p()
                if enum_adapters1(factory, idx, ctypes.byref(adapter)) != 0 or not adapter.value:
                    break
                avtbl = ctypes.cast(ctypes.cast(adapter, ctypes.POINTER(ctypes.c_void_p))[0], ctypes.POINTER(ctypes.c_void_p))
                get_desc1 = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, ctypes.POINTER(_DXGI_ADAPTER_DESC1))(avtbl[10])
                release_adapter = ctypes.WINFUNCTYPE(wintypes.ULONG, ctypes.c_void_p)(avtbl[2])
                try:
                    desc = _DXGI_ADAPTER_DESC1()
                    if get_desc1(adapter, ctypes.byref(desc)) == 0:
                        flags = int(desc.Flags)
                        name_str = str(desc.Description).strip()
                        is_software = (flags & 0x2) != 0 or int(desc.VendorId) == 0x1414
                        if not is_software and name_str:
                            vram_mb = round(float(desc.DedicatedVideoMemory) / (1024.0 * 1024.0), 1)
                            shared_mb = round(float(desc.SharedSystemMemory) / (1024.0 * 1024.0), 1)
                            vendor_id = int(desc.VendorId)
                            is_discrete = vendor_id in (0x10DE, 0x1002) or vram_mb >= 1024.0
                            gpus.append(
                                {
                                    "device_id": idx,
                                    "name": name_str,
                                    "vendor_id": f"0x{vendor_id:04x}",
                                    "vram_total_mb": vram_mb,
                                    "shared_mb": shared_mb,
                                    "is_discrete": is_discrete,
                                }
                            )
                finally:
                    release_adapter(adapter)
                idx += 1
        finally:
            release_factory(factory)
        return gpus
    except Exception:
        return []


def preferred_dml_device_ids(dxgi_gpus: Optional[List[Dict[str, Any]]] = None) -> List[int]:
    """Return DirectML `device_id` probe order prioritizing discrete NVIDIA/AMD GPUs (e.g. Optimus `device_id=1` GTX 950M)
    ahead of older integrated Intel GPUs (`device_id=0`)."""
    gpus = dxgi_gpus if dxgi_gpus is not None else enumerate_dxgi_gpus()
    if not gpus:
        return [0, 1]
    ranked = sorted(
        gpus,
        key=lambda g: (1 if g.get("is_discrete") else 0, float(g.get("vram_total_mb", 0.0)), -int(g.get("device_id", 0))),
        reverse=True,
    )
    return [int(g["device_id"]) for g in ranked]


def detect_host_hardware_profile() -> Dict[str, Any]:
    """Structured cross-platform hardware & inference runtime profile for Windows x64 and NVIDIA Jetson."""
    ort_providers = list(ort.get_available_providers()) if ort is not None else []
    jetson_model = detect_jetson_board_model()
    sm_arch = detect_gpu_sm_arch()
    has_torch_cuda = bool(torch is not None and torch.cuda.is_available())
    has_cuda = has_torch_cuda or _CUDART.available or ("CUDAExecutionProvider" in ort_providers)
    used_mb, total_mb = get_cuda_vram_usage_mb()
    dxgi_gpus = enumerate_dxgi_gpus()
    dml_order = preferred_dml_device_ids(dxgi_gpus)

    primary_gpu_name = jetson_model or ""
    if not primary_gpu_name and has_torch_cuda and torch is not None:
        try:
            primary_gpu_name = str(torch.cuda.get_device_name(0))
        except Exception:
            primary_gpu_name = ""
    if not primary_gpu_name and dxgi_gpus:
        best_id = dml_order[0] if dml_order else int(dxgi_gpus[0]["device_id"])
        best_gpu = next((g for g in dxgi_gpus if int(g["device_id"]) == best_id), dxgi_gpus[0])
        primary_gpu_name = str(best_gpu.get("name", ""))
        if total_mb <= 0.0:
            total_mb = float(best_gpu.get("vram_total_mb", 0.0))

    return {
        "os": platform.system().lower(),
        "arch": platform.machine().lower(),
        "is_jetson": jetson_model is not None,
        "jetson_model": jetson_model or "",
        "primary_gpu_name": primary_gpu_name,
        "dxgi_gpus": dxgi_gpus,
        "dml_device_order": dml_order,
        "gpu_sm_arch": sm_arch,
        "has_cuda_runtime": has_cuda,
        "has_torch_cuda": has_torch_cuda,
        "has_tensorrt": trt is not None and (has_torch_cuda or _CUDART.available),
        "trt_version": str(getattr(trt, "__version__", "")) if trt is not None else "",
        "ort_version": str(getattr(ort, "__version__", "")) if ort is not None else "",
        "ort_providers": ort_providers,
        "has_ort_cuda": "CUDAExecutionProvider" in ort_providers,
        "has_ort_directml": "DmlExecutionProvider" in ort_providers,
        "vram_used_mb": used_mb,
        "vram_total_mb": total_mb,
    }


def build_engine_cache_path(
    cache_dir: Path,
    model_id: str,
    precision_mode: str,
    input_hw: Tuple[int, int],
    onnx_path: Path,
) -> Path:
    """Deterministic hardware-locked TensorRT `.engine` cache path."""
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    h, w = int(input_hw[0]), int(input_hw[1])
    sm_tag = detect_gpu_sm_arch()
    trt_tag = detect_trt_version_tag()
    sha8 = sha256_short(onnx_path, 8) if Path(onnx_path).is_file() else "00000000"
    prec_clean = precision_mode.replace("_", "")
    fname = f"{model_id}_{prec_clean}_{h}x{w}_{sm_tag}_trt{trt_tag}_{sha8}.engine"
    return cache_dir / fname


class TensorRTNativeRunner:
    """Hardware-native TensorRT runner compatible with TRT `8.x / 10.x / 11.x` (`STRONGLY_TYPED`).
    Supports both PyTorch GPU tensors (`infer_gpu_tensor`) and pure NumPy arrays (`infer`) via `cudart`."""

    def __init__(
        self,
        onnx_path: Path,
        engine_path: Path,
        precision_mode: str = "fp16_mixed",
        workspace_mb: int = 1024,
        protect_norm_layers: bool = True,
        device: str = "cuda",
        on_build_progress: Optional[Callable[[str], None]] = None,
    ) -> None:
        self._use_torch_cuda = bool(torch is not None and str(device).startswith("cuda") and torch.cuda.is_available())
        if trt is None or (not self._use_torch_cuda and not _CUDART.available):
            raise RuntimeError("TensorRT and a CUDA runtime (PyTorch CUDA or libcudart/cudart64) are required.")

        self.device = device
        self.onnx_path = Path(onnx_path)
        self.engine_path = Path(engine_path)
        self.logger = get_trt_shared_logger()
        self._torch_stream = torch.cuda.Stream(device=device) if self._use_torch_cuda else None
        self._cudart_stream: int = 0 if self._use_torch_cuda else _CUDART.stream_create()
        self._dev_in_ptr: int = 0
        self._dev_in_nbytes: int = 0
        self._dev_out_ptr: int = 0
        self._dev_out_nbytes: int = 0

        if self.engine_path.is_file() and self.engine_path.stat().st_size > 1024:
            if on_build_progress is not None:
                on_build_progress(f"Loading cached TensorRT engine: {self.engine_path.name}")
            self.engine = self._load_engine(self.engine_path)
        else:
            if on_build_progress is not None:
                on_build_progress(f"Compiling TensorRT engine from {self.onnx_path.name} (first run on this GPU)...")
            self.engine = self._build_and_cache(
                self.onnx_path, self.engine_path, precision_mode, workspace_mb, protect_norm_layers
            )

        if self.engine is None:
            raise RuntimeError(f"Failed to deserialize/build TensorRT engine for {self.onnx_path.name}")
        self.context = self.engine.create_execution_context()
        self._is_trt10 = hasattr(self.engine, "num_io_tensors")
        self.input_name, self.in_np_dtype, self.output_name, self.output_shape, self.out_np_dtype = self._inspect_io()

    def close(self) -> None:
        if self._dev_in_ptr:
            _CUDART.free(self._dev_in_ptr)
            self._dev_in_ptr = 0
        if self._dev_out_ptr:
            _CUDART.free(self._dev_out_ptr)
            self._dev_out_ptr = 0
        if self._cudart_stream:
            _CUDART.stream_destroy(self._cudart_stream)
            self._cudart_stream = 0

    def __del__(self) -> None:  # pragma: no cover
        try:
            self.close()
        except Exception:
            pass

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
        in_dt = np.float32
        out_shape: Tuple[int, ...] = ()
        out_dt = np.float32
        if self._is_trt10:
            for i in range(self.engine.num_io_tensors):
                tname = self.engine.get_tensor_name(i)
                mode = self.engine.get_tensor_mode(tname)
                dt = self.engine.get_tensor_dtype(tname)
                if mode == trt.TensorIOMode.INPUT and not in_name:
                    in_name = tname
                    in_dt = np.float16 if dt == trt.DataType.HALF else np.float32
                elif mode == trt.TensorIOMode.OUTPUT and not out_name:
                    out_name = tname
                    out_shape = tuple(int(d) for d in self.engine.get_tensor_shape(tname))
                    out_dt = np.float16 if dt == trt.DataType.HALF else np.float32
        else:
            for i in range(self.engine.num_bindings):
                tname = self.engine.get_binding_name(i)
                dt = self.engine.get_binding_dtype(i)
                if self.engine.binding_is_input(i) and not in_name:
                    in_name = tname
                    in_dt = np.float16 if dt == trt.DataType.HALF else np.float32
                elif (not self.engine.binding_is_input(i)) and not out_name:
                    out_name = tname
                    out_shape = tuple(int(d) for d in self.engine.get_binding_shape(i))
                    out_dt = np.float16 if dt == trt.DataType.HALF else np.float32
        return in_name, in_dt, out_name, out_shape, out_dt

    def infer_gpu_tensor(self, input_tensor: Any) -> Any:
        """Zero-copy GPU tensor inference when `input_tensor` is a CUDA `torch.Tensor`."""
        if not (self._use_torch_cuda and torch is not None and hasattr(input_tensor, "is_cuda") and input_tensor.is_cuda):
            out_np = self.infer(input_tensor)
            if torch is not None and hasattr(input_tensor, "device"):
                return torch.from_numpy(out_np).to(input_tensor.device)
            return out_np

        in_t_dt = torch.float16 if self.in_np_dtype == np.float16 else torch.float32
        out_t_dt = torch.float16 if self.out_np_dtype == np.float16 else torch.float32
        inp = input_tensor.to(dtype=in_t_dt).contiguous()
        out_t = torch.empty(self.output_shape, device=inp.device, dtype=out_t_dt)
        cur_stream = torch.cuda.current_stream(inp.device)
        self._torch_stream.wait_stream(cur_stream)
        s_ptr = int(self._torch_stream.cuda_stream)
        if self._is_trt10:
            self.context.set_tensor_address(self.input_name, int(inp.data_ptr()))
            self.context.set_tensor_address(self.output_name, int(out_t.data_ptr()))
            ok = self.context.execute_async_v3(s_ptr)
        else:
            ok = self.context.execute_async_v2([int(inp.data_ptr()), int(out_t.data_ptr())], s_ptr)
        cur_stream.wait_stream(self._torch_stream)
        if not ok:
            raise RuntimeError(f"TensorRT execution failed for {self.engine_path.name}")
        return out_t

    def infer(self, input_array: Any) -> np.ndarray:
        """Standalone NumPy inference (`np.ndarray -> np.ndarray`), working with or without PyTorch."""
        if torch is not None and hasattr(input_array, "detach"):
            if input_array.is_cuda and self._use_torch_cuda:
                return self.infer_gpu_tensor(input_array).detach().cpu().numpy()
            arr = input_array.detach().cpu().numpy()
        else:
            arr = np.asarray(input_array)

        arr_c = np.ascontiguousarray(arr, dtype=self.in_np_dtype)
        if self._use_torch_cuda and torch is not None:
            t_in = torch.from_numpy(arr_c).to(device=self.device, non_blocking=False)
            t_out = self.infer_gpu_tensor(t_in)
            torch.cuda.current_stream(self.device).synchronize()
            return t_out.cpu().numpy()

        # Pure cudart execution path (Jetson / Windows without PyTorch)
        in_bytes = int(arr_c.nbytes)
        out_arr = np.empty(self.output_shape, dtype=self.out_np_dtype)
        out_bytes = int(out_arr.nbytes)

        if in_bytes > self._dev_in_nbytes:
            if self._dev_in_ptr:
                _CUDART.free(self._dev_in_ptr)
            self._dev_in_ptr = _CUDART.malloc(in_bytes)
            self._dev_in_nbytes = in_bytes
        if out_bytes > self._dev_out_nbytes:
            if self._dev_out_ptr:
                _CUDART.free(self._dev_out_ptr)
            self._dev_out_ptr = _CUDART.malloc(out_bytes)
            self._dev_out_nbytes = out_bytes

        _CUDART.memcpy_htod_async(self._dev_in_ptr, int(arr_c.ctypes.data), in_bytes, self._cudart_stream)
        if self._is_trt10:
            self.context.set_tensor_address(self.input_name, self._dev_in_ptr)
            self.context.set_tensor_address(self.output_name, self._dev_out_ptr)
            ok = self.context.execute_async_v3(self._cudart_stream)
        else:
            ok = self.context.execute_async_v2([self._dev_in_ptr, self._dev_out_ptr], self._cudart_stream)
        if not ok:
            raise RuntimeError(f"TensorRT cudart execution failed for {self.engine_path.name}")
        _CUDART.memcpy_dtoh_async(int(out_arr.ctypes.data), self._dev_out_ptr, out_bytes, self._cudart_stream)
        _CUDART.stream_sync(self._cudart_stream)
        return out_arr


__all__ = [
    "TensorRTNativeRunner",
    "build_engine_cache_path",
    "detect_gpu_sm_arch",
    "detect_host_hardware_profile",
    "detect_jetson_board_model",
    "detect_trt_version_tag",
    "enumerate_dxgi_gpus",
    "get_cuda_vram_usage_mb",
    "get_trt_shared_logger",
    "preferred_dml_device_ids",
]
