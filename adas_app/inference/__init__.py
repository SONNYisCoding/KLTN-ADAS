"""
`adas_app.inference` — Cross-Platform Acceleration Layer (`TensorRT` / `ORT-CUDA` / `DirectML` / `CPU`) & Standalone ByteTrack.
"""

from __future__ import annotations

from adas_app.inference.backend_router import (
    BDD10_ALLOWED_SET,
    BDD10_CLASS_MAP,
    BDD10_VEHICLE_SET,
    ONNXRuntimeRunner,
    UnifiedInferenceBackend,
    compute_letterbox_params,
    compute_rect_input_hw,
    decode_yolov10_one2one_output,
    measure_runner_latency_ms,
    preprocess_imagenet_nchw,
    preprocess_yolo_letterbox_nchw,
    verify_depth_numerical_parity,
)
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
from adas_app.inference.standalone_bytetrack import StandaloneByteTracker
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

__all__ = [
    "BDD10_ALLOWED_SET",
    "BDD10_CLASS_MAP",
    "BDD10_VEHICLE_SET",
    "ONNXRuntimeRunner",
    "StandaloneByteTracker",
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
