1. Khi Build App (Máy Local Windows / Máy Tính Nhúng Jetson), Cần Mang Gì Từ Master Pipeline Sang?

App chạy thời gian thực sẽ không mang cả Notebook sang, mà chỉ trích xuất đúng 3 nhóm tài sản lõi từ THIET_KE_MASTER_INTEGRATED_PIPELINE_4_CASES.md:

3 Tệp Trọng Số Chốt Của CASE_4:
Phân hệ 1: best.pt (~16 MB) — hoặc xuất sang TensorRT .engine FP16.
Phân hệ 2: culane_res18.pth (825 MB) — hoặc xuất sang ONNX/TensorRT FP16.
Phân hệ 3: depth_anything_v2_metric_vkitti_vits.pth (99.2 MB) — hoặc xuất sang ONNX/TensorRT FP16.
Mã Nguồn Lõi Suy Luận & Hợp Nhất (Tách thành Package Python sạch từ Cell 1, 3, 4 và khối vẽ HUD của Cell 5):
config/adas_config.yaml (từ ADAS_CONFIG ở Cell 1 — để chỉnh thông số camera f_u, f_v, c_u, c_v, h_cam theo camera thực tế gắn trên xe/laptop).
core/detection_adapter.py: DetectionTrackingAdapter + bytetrack_pareto_030.yaml.
core/lane_adapter.py: StandaloneUFLDv2 + trọn bộ hàm Hệ 5 làn của Phân hệ 2.
core/depth_ttc_adapter.py: DepthTTCAdapter (ROI 4 phía, LiDAR Calib, Kalman CV 2x2, Optical Looming) + thư mục mã nguồn depth_anything_v2/ (dpt.py, dinov2.py, dinov2_layers/).
core/fusion_pipeline.py: ObjectMaskedRoadGeometryAnalyzer, LeadVehicleAnomalyGate, check_3point_ground_patch_in_lane, MasterIntegratedPipeline.
ui/hud_renderer.py: Khối vẽ Hệ 5 làn, BBox và HUD Banner 2 tầng (nhận trực tiếp luồng Webcam / Video / RTSP thay vì đọc ảnh KITTI).