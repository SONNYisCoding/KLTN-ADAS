#!/usr/bin/env python3
"""
Slide content & layout definitions for FA26AI50 Final Defense (24 Main + 3 Backup Q&A).
Supports bilingual generation (--lang en | vi) with strict academic tone, zero personal
member names outside Slide 1 (Cover), visual-first experimental charts, >=18pt body text,
16-17pt compact tables, and full Presenter Speaker Notes on every slide.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict

from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

from build_defense_slides import (
    C_AMBER,
    C_BLUE,
    C_BORDER,
    C_CARD,
    C_CARD_DARK,
    C_CYAN,
    C_EMERALD,
    C_MUTED,
    C_PURPLE,
    C_ROSE,
    C_TEXT,
    C_WHITE,
    FONT_MONO,
    FONT_UI,
    add_blank_slide,
    add_bullet_card,
    add_header,
    add_image_frame,
    add_kpi_card,
    add_rect,
    add_styled_table,
    add_textbox,
    set_notes,
)


def _t(lang: str, en: str, vi: str) -> str:
    return vi if lang == "vi" else en


def build_all_slides(prs, media_dir: Path, lang: str = "en") -> None:
    T = lambda en, vi: _t(lang, en, vi)
    ftr = T(
        "FA26AI50 • Only-Vision Real-Time ADAS (Final Defense)",
        "FA26AI50 • Hệ thống ADAS Thời gian thực Chỉ dùng Thị giác (Bảo vệ KLTN)",
    )

    def mk_slide(tag_en: str, tag_vi: str, title_en: str, title_vi: str, page_lbl: str, accent=C_CYAN):
        s = add_blank_slide(prs)
        add_header(s, T(tag_en, tag_vi), T(title_en, title_vi), page_lbl, accent=accent, footer_left=ftr)
        return s

    # =========================================================================
    # SLIDE 1 — COVER SLIDE (Only slide containing member & supervisor names)
    # =========================================================================
    s1 = add_blank_slide(prs)
    add_rect(s1, 0, 0, 13.333, 0.10, C_CYAN, rounded=False)
    add_rect(s1, 0, 7.40, 13.333, 0.10, C_CYAN, rounded=False)

    # Logo FPT on white pill top-left
    logo_path = media_dir / "image1.png"
    if logo_path.exists():
        add_image_frame(s1, logo_path, 0.6, 0.45, 2.6, 0.95, white_bg=True, border_color=C_CYAN)

    add_textbox(
        s1, 3.45, 0.55, 9.2, 0.45,
        T("FPT UNIVERSITY • ARTIFICIAL INTELLIGENCE DEPARTMENT", "TRƯỜNG ĐẠI HỌC FPT • BỘ MÔN TRÍ TUỆ NHÂN TẠO"),
        font_pt=16, color=C_CYAN, bold=True, font_name=FONT_MONO,
    )
    add_textbox(
        s1, 3.45, 0.95, 9.2, 0.40,
        T("CAPSTONE PROJECT FINAL DEFENSE • CODE: FA26AI50", "BẢO VỆ ĐỒ ÁN TỐT NGHIỆP • MÃ ĐỀ TÀI: FA26AI50"),
        font_pt=15, color=C_MUTED, bold=True, font_name=FONT_MONO,
    )

    # Main Title Banner
    add_rect(s1, 0.6, 1.75, 12.13, 2.05, C_CARD, border_color=C_CYAN, border_pt=1.6, rounded=True)
    add_textbox(
        s1, 0.9, 1.95, 11.53, 1.25,
        T(
            "Real-Time Vision-Based Lane Detection, Object Detection,\nand Collision Warning System for Driver Assistance",
            "Hệ thống Hỗ trợ Lái xe Thời gian thực Dựa trên Thị giác Máy tính:\nNhận diện Làn đường, Vật cản và Cảnh báo Va chạm",
        ),
        font_pt=28, color=C_WHITE, bold=True, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE,
    )
    add_textbox(
        s1, 0.9, 3.22, 11.53, 0.45,
        T(
            "Decoupled Synergistic Architecture • 3D Clothoid Fusion • Edge Native App (adas_app v1.0.0)",
            "Kiến trúc Cộng hưởng Tách rời • Hợp nhất Clothoid 3D • Ứng dụng Biên (adas_app v1.0.0)",
        ),
        font_pt=15, color=C_BLUE, align=PP_ALIGN.CENTER, font_name=FONT_MONO,
    )

    # Team & Supervisors Card
    add_bullet_card(
        s1, 0.6, 4.15, 6.2, 2.55,
        T("Project Team (FA26AI50)", "Nhóm thực hiện (FA26AI50)"),
        [
            T("Nguyễn Trần Minh Quân — SE194342 (Team Leader)", "Nguyễn Trần Minh Quân — SE194342 (Nhóm trưởng)"),
            T("Nguyễn Minh Triết — SE194257 (Member)", "Nguyễn Minh Triết — SE194257 (Thành viên)"),
            T("Đỗ Khang — SE196305 (Member)", "Đỗ Khang — SE196305 (Thành viên)"),
        ],
        accent=C_CYAN, body_pt=18, title_pt=19,
    )
    add_bullet_card(
        s1, 7.05, 4.15, 5.68, 2.55,
        T("Supervisors & Venue", "Giảng viên hướng dẫn & Địa điểm"),
        [
            T("Supervisor 1: Mr. Nguyễn Xuân Huy", "GVHD 1: Thầy Nguyễn Xuân Huy"),
            T("Supervisor 2: Mr. Nguyễn Quốc Trung", "GVHD 2: Thầy Nguyễn Quốc Trung"),
            T("Location & Date: HoChiMinh, 12/2026", "Địa điểm & Thời gian: TP. Hồ Chí Minh, 12/2026"),
        ],
        accent=C_EMERALD, body_pt=18, title_pt=19,
    )
    set_notes(
        s1,
        T(
            "[Time: 30s] Good morning/afternoon to the Defense Committee and our supervisors. "
            "Today we present Capstone Project FA26AI50: a real-time, monocular vision-only Advanced Driver Assistance System "
            "combining object detection, lane perception, calibrated metric depth, 3D Clothoid fusion, and an edge-deployable desktop/embedded application.",
            "[Thời lượng: 30s] Kính chào Hội đồng phản biện và quý Thầy cô hướng dẫn. "
            "Hôm nay nhóm FA26AI50 trình bày Đồ án Tốt nghiệp về Hệ thống Hỗ trợ Lái xe Thời gian thực chỉ dùng một camera RGB đơn mục, "
            "tích hợp phát hiện vật cản, làn đường, độ sâu mét hiệu chuẩn, hợp nhất Clothoid 3D và ứng dụng triển khai thực tế adas_app v1.0.0.",
        ),
    )

    # =========================================================================
    # SLIDE 2 — PROBLEM STATEMENT & MOTIVATION
    # =========================================================================
    s2 = mk_slide(
        "PART 1 • PROBLEM STATEMENT", "PHẦN 1 • ĐẶT VẤN ĐỀ",
        "Motivation & Core Challenges in Monocular Vision ADAS",
        "Bối cảnh & 4 Thách thức Cốt lõi của ADAS Chỉ dùng Camera",
        "02 / 24", C_ROSE,
    )
    add_bullet_card(
        s2, 0.5, 1.45, 5.9, 2.6,
        T("1. Cost Barrier of Multi-Sensor ADAS", "1. Rào cản chi phí của ADAS đa cảm biến"),
        [
            T("Commercial suites: Rely on LiDAR, mmWave radar, and stereo rigs.", "Hệ thống thương mại: Phụ thuộc LiDAR, radar sóng milimet và stereo."),
            T("Accessibility gap: High BOM and calibration costs limit adoption in entry-level vehicles.", "Khoảng trống tiếp cận: Chi phí phần cứng và hiệu chuẩn cao khó phổ cập trên xe phổ thông."),
        ],
        accent=C_ROSE, body_pt=18,
    )
    add_bullet_card(
        s2, 6.65, 1.45, 6.18, 2.6,
        T("2. Missing Metric Depth in Multi-Task Networks", "2. Thiếu độ sâu mét ở mạng đa nhiệm"),
        [
            T("Panoptic networks: YOLOP / HybridNets / YOLOPv2 output 2D masks without meter distance.", "Mạng toàn cảnh: YOLOP / HybridNets / YOLOPv2 chỉ xuất mặt nạ 2D, không có khoảng cách mét."),
            T("Safety impact: ISO 15623 FCW cannot compute Time-to-Collision without physical Z and v_z.", "Hệ quả an toàn: Không thể tính TTC chuẩn ISO 15623 nếu thiếu Z và vận tốc tiếp cận."),
        ],
        accent=C_AMBER, body_pt=18,
    )
    add_bullet_card(
        s2, 0.5, 4.25, 5.9, 2.6,
        T("3. Temporal Instability & False Alarms", "3. Bất ổn định liên khung & Báo động giả"),
        [
            T("Single-frame jitter: Per-frame models suffer box flicker, curve-exit lag, and stationary drift.", "Nhiễu đơn khung: Dự đoán độc lập gây rung hộp, trễ thoát cua và trôi khi dừng xe."),
            T("Adjacent-lane false FCW: 2D box proximity triggers false alarms on curves and parked cars.", "Báo giả làn bên: Xét gần theo hộp 2D gây báo động giả trên đường cong và xe đỗ."),
        ],
        accent=C_PURPLE, body_pt=18,
    )
    add_bullet_card(
        s2, 6.65, 4.25, 6.18, 2.6,
        T("4. Hard Real-Time Edge Budget", "4. Ngân sách thời gian thực biên nghiêm ngặt"),
        [
            T("Sequential PyTorch bottleneck: Running 3 deep networks + 3D VO easily exceeds 50–80 ms.", "Nghẽn PyTorch tuần tự: Chạy 3 mạng sâu + VO 3D dễ vượt 50–80 ms/khung."),
            T("Target envelope: Must satisfy <= 35.0 ms (>= 30 FPS) and < 2.0 GB VRAM on edge GPUs.", "Ngưỡng mục tiêu: Phải đạt <= 35.0 ms (>= 30 FPS) và < 2.0 GB VRAM trên GPU biên."),
        ],
        accent=C_CYAN, body_pt=18,
    )
    set_notes(
        s2,
        T(
            "[Time: 50s] Commercial ADAS relies on expensive LiDAR and radar arrays. Replacing them with a single monocular RGB camera "
            "faces four intertwined bottlenecks: (1) hardware cost barriers, (2) panoptic multi-task networks lack physical metric depth needed for ISO 15623 TTC, "
            "(3) single-frame predictions suffer temporal instability and false FCW alarms on curved roads, and (4) running three deep models sequentially exceeds the 35 ms real-time budget.",
            "[Thời lượng: 50s] ADAS thương mại dựa vào cụm LiDAR/radar đắt tiền. Để chỉ dùng 1 camera RGB đơn mục, cần giải quyết 4 nút thắt: "
            "chi phí phần cứng, mạng đa nhiệm thiếu độ sâu mét để tính TTC chuẩn ISO 15623, bất ổn định theo thời gian gây báo động giả ở đường cong, và giới hạn độ trễ <= 35 ms cùng VRAM < 2 GB.",
        ),
    )

    # =========================================================================
    # SLIDE 3 — SOTA COMPARISON & RESEARCH GAPS (Visual-First)
    # =========================================================================
    s3 = mk_slide(
        "PART 1 • LITERATURE & RESEARCH GAPS", "PHẦN 1 • TỔNG QUAN SOTA & KHOẢNG TRỐNG",
        "State-of-the-Art Comparison & Identified Research Gaps",
        "Đối chiếu Công trình Tiên tiến (SOTA) & 4 Khoảng trống Nghiên cứu",
        "03 / 24", C_CYAN,
    )
    add_image_frame(
        s3, media_dir / "fig_sota_01_system_comparison.png",
        0.5, 1.45, 7.65, 5.4,
        caption=T(
            "Figure 3.1: System-level SOTA comparison (published literature baselines vs. measured Tesla T4 results).",
            "Hình 3.1: Đối chiếu SOTA cấp hệ thống (số liệu công bố bài báo gốc so với thực đo trên Tesla T4).",
        ),
        white_bg=True,
    )
    add_bullet_card(
        s3, 8.35, 1.45, 4.48, 5.4,
        T("Four Concrete Gaps", "4 Khoảng trống Cụ thể"),
        [
            T("Gap 1 (Modality): No open pipeline unifies Lane + Detection + Dense Metric Depth.", "Khoảng trống 1: Thiếu pipeline mở hợp nhất Làn + Vật cản + Độ sâu mét."),
            T("Gap 2 (Temporal): Benchmarks omit curve-exit lag, sign-flips, and stationary drift.", "Khoảng trống 2: Ít đo trễ thoát cua, đảo dấu và trôi tĩnh liên khung."),
            T("Gap 3 (Parity): FP16/TRT rarely enforces automated Parity & Speed Gates.", "Khoảng trống 3: Thiếu Cổng kiểm tra tương đương số học & tốc độ FP16."),
            T("Gap 4 (Edge App): Notebooks lack zero-queue-lag threading & packaging.", "Khoảng trống 4: Thiếu đa luồng không trễ và đóng gói đa nền tảng."),
        ],
        accent=C_AMBER, body_pt=18, title_pt=19,
    )
    set_notes(
        s3,
        T(
            "[Time: 50s] Comparing existing vision ADAS paradigms clarifies four concrete gaps. "
            "All-in-one models such as YOLOP, HybridNets, and YOLOPv2 achieve high FPS but provide zero metric depth. "
            "Conversely, Dist-YOLO and DECADE regress box-level distance without curved lane corridor geometry. "
            "Meanwhile, heavy foundation depth models like UniDepth require ~2.8 GB VRAM alone. This motivates our decoupled synergistic design.",
            "[Thời lượng: 50s] Biểu đồ so sánh SOTA cho thấy 4 khoảng trống rõ rệt: nhóm All-in-One (YOLOP, HybridNets, YOLOPv2) thiếu độ sâu mét; "
            "nhóm Dist-YOLO/DECADE thiếu hình học làn đường để lọc trong làn; còn các mô hình độ sâu nặng như UniDepth tốn gần 2.8 GB VRAM riêng lẻ. Đây là cơ sở cho kiến trúc đề xuất.",
        ),
    )

    # =========================================================================
    # SLIDE 4 — RESEARCH QUESTIONS & MEASURABLE OBJECTIVES
    # =========================================================================
    s4 = mk_slide(
        "PART 1 • OBJECTIVES", "PHẦN 1 • CÂU HỎI NGHIÊN CỨU & MỤC TIÊU",
        "Research Questions (RQ1–RQ4) & Quantitative Engineering Targets",
        "Câu hỏi Nghiên cứu (RQ1–RQ4) & Chỉ tiêu Kỹ thuật Định lượng",
        "04 / 24", C_BLUE,
    )
    add_styled_table(
        s4, 0.5, 1.50, 12.33, 5.25,
        headers=[
            T("ID", "Mã"),
            T("Research Question", "Câu hỏi Nghiên cứu"),
            T("Measurable Target", "Chỉ tiêu Định lượng"),
        ],
        rows=[
            [
                "RQ1",
                T(
                    "Can 3 specialized models (YOLOv10s, UFLDv2-R18, DA-V2 ViT-S) + 3D Clothoid fusion run jointly within real-time edge limits?",
                    "3 mô hình chuyên biệt (YOLOv10s, UFLDv2-R18, DA-V2 ViT-S) + hợp nhất Clothoid 3D có đạt ngân sách thời gian thực biên?",
                ),
                T("Mean <= 35.0 ms (>= 30 FPS)\nP95 <= 35.0 ms, VRAM < 2.0 GB", "TB <= 35.0 ms (>= 30 FPS)\nP95 <= 35.0 ms, VRAM < 2.0 GB"),
            ],
            [
                "RQ2",
                T(
                    "How accurately can LiDAR-calibrated monocular depth + 1D Adaptive Kalman + Optical Looming recover distance and TTC?",
                    "Độ sâu đơn mục hiệu chuẩn LiDAR + 1D Kalman + Optical Looming khôi phục khoảng cách và TTC chính xác tới mức nào?",
                ),
                T("MAE_Z <= 1.0 m (vs. 64-beam LiDAR)\nISO 15623 TTC precision <= 0.1 s", "MAE_Z <= 1.0 m (vs. LiDAR 64 tia)\nSai số TTC ISO 15623 <= 0.1 s"),
            ],
            [
                "RQ3",
                T(
                    "Can monocular KLT VO + 4-state Clothoid kinematics eliminate stationary drift, curve-exit lag, and VRU draw-over without CAN-bus?",
                    "KLT VO đơn mục + động học Clothoid 4 pha có triệt tiêu trôi tĩnh, trễ thoát cua và vẽ đè VRU mà không cần CAN-bus?",
                ),
                T("0.000 px stationary drift\n0 exit lag, 0 VRU draw-over (11 gates)", "Trôi tĩnh 0.000 px, trễ thoát cua 0\n0 vẽ đè VRU (đạt 11/11 cổng)"),
            ],
            [
                "RQ4",
                T(
                    "Can Mixed-FP16 ONNX/TensorRT routing achieve cross-platform deployment parity without numerical drift or PyTorch bloat?",
                    "Định tuyến ONNX/TensorRT Mixed-FP16 có giữ tương đương số học đa nền tảng và loại bỏ phụ thuộc nặng khi đóng gói?",
                ),
                T("Depth MAE <= 0.04 m, 0 NaN\nWin x64 (DML/RTX) + Jetson Pack", "Depth MAE <= 0.04 m, 0 NaN\nĐóng gói Win x64 + Jetson"),
            ],
        ],
        col_widths=[1.0, 7.63, 3.70],
        font_pt=16,
    )
    set_notes(
        s4,
        T(
            "[Time: 45s] To ensure objective evaluation, we formulate four measurable research questions: "
            "RQ1 targets <= 35 ms latency and < 2 GB VRAM; RQ2 targets <= 1.0 m calibrated distance error against 64-beam LiDAR; "
            "RQ3 enforces strict inter-frame kinodynamic invariants without vehicle CAN-bus sensors; and RQ4 ensures cross-platform numerical parity under Mixed-FP16 acceleration.",
            "[Thời lượng: 45s] Để đánh giá khách quan, đề tài đặt ra 4 câu hỏi nghiên cứu gắn với chỉ tiêu định lượng rõ ràng: "
            "RQ1 về độ trễ <= 35 ms và VRAM < 2 GB; RQ2 về độ chính xác khoảng cách hiệu chuẩn LiDAR và TTC; "
            "RQ3 về tính ổn định động học liên khung không cần CAN-bus; và RQ4 về tương đương số học khi triển khai đa nền tảng.",
        ),
    )

    # =========================================================================
    # SLIDE 5 — FOUR KEY TECHNICAL CONTRIBUTIONS (KPI-Driven)
    # =========================================================================
    s5 = mk_slide(
        "PART 1 • CONTRIBUTIONS", "PHẦN 1 • ĐÓNG GÓP CỐT LÕI",
        "Four Key Technical Contributions & Verified Headline Metrics",
        "4 Đóng góp Kỹ thuật Cốt lõi & Kết quả Định lượng Thực đo",
        "05 / 24", C_EMERALD,
    )
    add_kpi_card(s5, 0.5, 1.45, 2.9, 1.95, "27.24 ms", T("36.71 FPS Mean", "36.71 FPS Trung bình"), T("P95 = 32.92 ms (Tesla T4, 834f)", "P95 = 32.92 ms (Tesla T4, 834f)"), C_CYAN)
    add_kpi_card(s5, 3.64, 1.45, 2.9, 1.95, "1.70 GB", T("Peak GPU VRAM", "VRAM GPU Đỉnh"), T("1736.88 MB (< 2.0 GB limit)", "1736.88 MB (< trần 2.0 GB)"), C_EMERALD)
    add_kpi_card(s5, 6.78, 1.45, 2.9, 1.95, "0.671 m", T("Calibrated Depth MAE", "MAE Độ sâu Hiệu chuẩn"), T("AbsRel 2.35% | MAE_TTC 0.05 s", "AbsRel 2.35% | MAE_TTC 0.05 s"), C_PURPLE)
    add_kpi_card(s5, 9.93, 1.45, 2.9, 1.95, "11 / 11", T("Kinodynamic Oracle", "Cổng Động học & An toàn"), T("0.000 px drift | 0 exit lag", "0.000 px trôi tĩnh | 0 trễ cua"), C_AMBER)

    add_bullet_card(
        s5, 0.5, 3.65, 12.33, 3.2,
        T("Summary of Core Engineering Contributions", "Tổng hợp 4 Đóng góp Kỹ thuật Chính"),
        [
            T("1. Decoupled Synergistic Pipeline (1 -> 3 -> 2 -> 4): Eliminates multi-task gradient conflict while fusing 10-class NMS-free detection, hybrid-anchor lanes, and dense metric depth.", "1. Kiến trúc Cộng hưởng Tách rời (1 -> 3 -> 2 -> 4): Triệt tiêu xung đột gradient đa nhiệm khi hợp nhất phát hiện 10 lớp không NMS, làn neo lai và độ sâu mét dày đặc."),
            T("2. ClothoidDepthVOEngine v5.1: Object-masked 3D road geometry, virtual curb lane (VL2), online Auto-FOE horizon calibration, and 4-state steering phase smoothing.", "2. Lõi ClothoidDepthVOEngine v5.1: Hình học đường 3D có mặt nạ vật thể, làn ảo lề phải (VL2), tự hiệu chuẩn chân trời Auto-FOE và làm mượt 4 pha lái."),
            T("3. Automated Parity & Speed-Gated Acceleration: Mixed-FP16 ONNX/TensorRT router enforcing Depth MAE <= 0.04 m (0 NaN) and per-model backend selection.", "3. Tăng tốc có Cổng Parity & Speed Tự động: Bộ định tuyến ONNX/TensorRT Mixed-FP16 bảo đảm Depth MAE <= 0.04 m (0 NaN) và chọn backend tối ưu từng mô hình."),
            T("4. Production Edge Software (adas_app v1.0.0): 5-thread zero-queue-lag PySide6 app (EN/VI), pure-NumPy ByteTrack, 5-file SHA-256 blackbox, 3-target packaging, and CI (29/29 pytest).", "4. Phần mềm Biên Hoàn chỉnh (adas_app v1.0.0): Ứng dụng PySide6 5 luồng không trễ (EN/VI), ByteTrack thuần NumPy, hộp đen SHA-256, đóng gói 3 mục tiêu và CI (29/29 pytest)."),
        ],
        accent=C_EMERALD, body_pt=18, title_pt=19,
    )
    set_notes(
        s5,
        T(
            "[Time: 50s] Across all 834 continuous KITTI Tracking frames on an NVIDIA Tesla T4, our decoupled architecture achieves 27.24 ms mean latency (36.71 FPS), "
            "32.92 ms P95 latency, 1.70 GB peak VRAM, 0.671 m calibrated distance MAE, and passes 11 out of 11 temporal and safety gates. "
            "Beyond research scripts, the entire pipeline is packaged into a cross-platform edge application verified by automated CI.",
            "[Thời lượng: 50s] Trên đủ 834 khung hình KITTI Tracking (NVIDIA Tesla T4), hệ thống đạt độ trễ trung bình 27.24 ms (36.71 FPS), P95 32.92 ms, "
            "VRAM đỉnh 1.70 GB, sai số khoảng cách 0.671 m và vượt qua 11/11 cổng động học an toàn, đồng thời được đóng gói hoàn chỉnh thành ứng dụng adas_app v1.0.0.",
        ),
    )

    # =========================================================================
    # SLIDE 6 — PROPOSED METHODOLOGY: MASTER ARCHITECTURE (Visual-First)
    # =========================================================================
    s6 = mk_slide(
        "PART 2 • PROPOSED METHODOLOGY", "PHẦN 2 • PHƯƠNG PHÁP ĐỀ XUẤT",
        "Decoupled Synergistic Master Pipeline Architecture (1 -> 3 -> 2 -> 4)",
        "Kiến trúc Master Pipeline Cộng hưởng Tách rời (1 -> 3 -> 2 -> 4)",
        "06 / 24", C_CYAN,
    )
    add_image_frame(
        s6, media_dir / "fig_arch_01_master_pipeline.png",
        0.5, 1.42, 12.33, 5.50,
        caption=T(
            "Figure 4.1: End-to-end synergistic flow (v5.4) — dynamic detection masks feed Subsystem 3 (ROI 20% TTC) and Stage 4 (Object-Masked KLT VO & 3D Road Plane).",
            "Hình 4.1: Luồng cộng hưởng toàn tuyến (v5.4) — mặt nạ phát hiện vật thể cấp cho Phân hệ 3 (ROI 20% TTC) và Công đoạn 4 (KLT VO & Mặt phẳng đường 3D).",
        ),
        white_bg=True,
    )
    set_notes(
        s6,
        T(
            "[Time: 60s] Figure 4.1 illustrates our decoupled synergistic flow. Instead of forcing one shared backbone to compromise across conflicting losses, "
            "Stage 1 (YOLOv10s + pure-NumPy ByteTrack) generates dynamic object masks; Stage 3 (Depth Anything V2 Metric ViT-S) produces dense metric depth calibrated against LiDAR; "
            "Stage 2 (UFLDv2-R18) extracts physical lane anchors; and Stage 4 (ClothoidDepthVOEngine v5.1) fuses all three into a temporally stable 3D corridor driving ISO 15623 FCW and ISO 17361 LDW.",
            "[Thời lượng: 60s] Hình 4.1 mô tả luồng cộng hưởng tách rời v5.4. Thay vì ép một khung xương dùng chung chịu xung đột gradient, "
            "Công đoạn 1 (YOLOv10s + ByteTrack thuần NumPy) tạo mặt nạ vật thể động; Công đoạn 3 (Depth Anything V2) xuất độ sâu mét hiệu chuẩn; "
            "Công đoạn 2 (UFLDv2-R18) tách vạch làn vật lý; và Công đoạn 4 (ClothoidDepthVOEngine v5.1) hợp nhất thành hành lang 3D ổn định cho cảnh báo FCW/LDW chuẩn ISO.",
        ),
    )

    # =========================================================================
    # SLIDE 7 — BENCHMARK DATASETS & THREE PERCEPTION PILLARS
    # =========================================================================
    s7 = mk_slide(
        "PART 2 • DATA & PERCEPTION PILLARS", "PHẦN 2 • DỮ LIỆU & 3 TRỤ CỘT NHẬN THỨC",
        "Multi-Dataset Benchmark Suite & Core Perception Subsystems",
        "Bộ Dữ liệu Đánh giá Đa miền & 3 Phân hệ Nhận thức Cốt lõi",
        "07 / 24", C_BLUE,
    )
    add_styled_table(
        s7, 0.5, 1.45, 12.33, 2.75,
        headers=[
            T("Dataset", "Bộ dữ liệu"),
            T("Pipeline Role", "Vai trò"),
            T("Input Resolution", "Đầu vào"),
            T("Evaluation Scope (Zero Heuristic Slicing)", "Phạm vi (Không cắt xén heuristic)"),
        ],
        rows=[
            ["BDD100K [21]", T("Sub 1: YOLOv10s", "Phân hệ 1: YOLOv10s"), "640 x 640 letterbox", T("10 urban classes, 100 epochs, full val", "10 lớp đô thị, 100 epochs, đủ tập val")],
            ["CULane [4]", T("Sub 2: UFLDv2-R18", "Phân hệ 2: UFLDv2-R18"), "320 x 1600 (0.6 crop)", T("All 9 scenarios (Normal, Crowded, Night...)", "Đủ 9 kịch bản (Normal, Crowded, Night...)")],
            ["KITTI Depth [22]", T("Sub 3: DA-V2 ViT-S", "Phân hệ 3: DA-V2 ViT-S"), "154 x 518 (max 518)", T("1,000 images + 64-beam Velodyne LiDAR GT", "1,000 ảnh + nhãn chuẩn LiDAR 64 tia")],
            ["KITTI Tracking [22]", T("Master E2E & Oracle", "Tích hợp Master & Oracle"), "1242 x 375 @ 10 Hz", T("100% of 834 frames (Seq 0000, 0001, 0002)", "100% tập 834 khung (Seq 0000, 0001, 0002)")],
        ],
        col_widths=[2.2, 2.4, 2.5, 5.23],
        highlight_rows=[3],
        font_pt=16,
    )
    add_bullet_card(
        s7, 0.5, 4.45, 3.95, 2.40,
        T("Subsystem 1: Det & MOT", "Phân hệ 1: Vật cản & MOT"),
        [
            T("YOLOv10s: NMS-free dual assignment (7.2M params).", "YOLOv10s: Không NMS (7.2M tham số)."),
            T("StandaloneByteTracker: Pure-NumPy O(N^2 M) Hungarian.", "StandaloneByteTracker: Thuần NumPy."),
        ],
        accent=C_BLUE, body_pt=18, title_pt=18,
    )
    add_bullet_card(
        s7, 4.68, 4.45, 3.95, 2.40,
        T("Subsystem 2: Lane & LDW", "Phân hệ 2: Làn & LDW"),
        [
            T("UFLDv2-R18: Hybrid row/col anchors {0, 1, 2, 3}.", "UFLDv2-R18: Neo lai hàng/cột {0..3}."),
            T("Smoothing: B-Spline + EMA (-71.4% jitter).", "Làm mượt: B-Spline + EMA (-71.4% giật)."),
        ],
        accent=C_AMBER, body_pt=18, title_pt=18,
    )
    add_bullet_card(
        s7, 8.88, 4.45, 3.95, 2.40,
        T("Subsystem 3: Depth & TTC", "Phân hệ 3: Độ sâu & TTC"),
        [
            T("DA-V2 Metric ViT-S: 24.8M, Active Driving ROI Band.", "DA-V2 ViT-S: 24.8M, cắt ROI chủ động."),
            T("TTC: 1D Adaptive Kalman + Optical Looming.", "TTC: 1D Adaptive Kalman + Looming."),
        ],
        accent=C_PURPLE, body_pt=18, title_pt=18,
    )
    set_notes(
        s7,
        T(
            "[Time: 45s] To prevent single-dataset bias, each subsystem is validated on its canonical public benchmark without heuristic frame slicing: "
            "BDD100K for 10-class detection, CULane across all 9 scenarios for lane detection, 1,000 KITTI Depth frames with 64-beam LiDAR for metric depth, "
            "and 100% of 834 continuous KITTI Tracking frames across Sequences 0000, 0001, and 0002 for end-to-end integration.",
            "[Thời lượng: 45s] Để tránh quá khớp vào một bộ dữ liệu, từng phân hệ được kiểm định độc lập trên bộ dữ liệu chuẩn tương ứng mà không cắt xén heuristic: "
            "BDD100K 10 lớp, CULane đủ 9 kịch bản, 1,000 ảnh KITTI Depth có LiDAR 64 tia, và đủ 100% 834 khung hình liên tiếp KITTI Tracking (Seq 0000, 0001, 0002).",
        ),
    )

    # =========================================================================
    # SLIDE 8 — METRIC DEPTH CALIBRATION & 1D ADAPTIVE KALMAN TTC
    # =========================================================================
    s8 = mk_slide(
        "PART 2 • DEPTH & TTC ENGINE", "PHẦN 2 • ĐỘ SÂU MÉT & TÍNH TOÁN TTC",
        "LiDAR-Calibrated Monocular Distance & ISO 15623 TTC Estimation",
        "Hiệu chuẩn Khoảng cách Đơn mục theo LiDAR & Ước lượng TTC ISO 15623",
        "08 / 24", C_PURPLE,
    )
    add_bullet_card(
        s8, 0.5, 1.45, 6.0, 2.65,
        T("1. ROI 20% Inset & 64-Beam LiDAR OLS", "1. Cắt viền ROI 20% & Hiệu chuẩn OLS LiDAR"),
        [
            T("Border rejection: Trim 20% X, 10% top, 25% bottom to remove sky/asphalt leakage.", "Loại viền nền: Cắt 20% ngang, 10% trên, 25% dưới loại bỏ trời/mặt đường."),
            T("Linear scale model: Z_calib = s_f * (0.997823 * median(Z_ROI) + 0.059170).", "Mô hình tuyến tính: Z_calib = s_f * (0.997823 * median(Z_ROI) + 0.059170)."),
        ],
        accent=C_PURPLE, body_pt=18,
    )
    add_bullet_card(
        s8, 6.75, 1.45, 6.08, 2.65,
        T("2. 1D Adaptive Kalman + Optical Looming", "2. Bộ lọc 1D Adaptive Kalman + Optical Looming"),
        [
            T("State vector: x_k = [Z_k, v_z,k]^T with acceleration clamp |dv_z| <= 6.0 m/s^2 * dt.", "Vector trạng thái: [Z_k, v_z,k] với giới hạn gia tốc vật lý 6.0 m/s^2."),
            T("Looming fallback: TTC_loom = A_k / (dA/dt) stabilizes warnings if depth flickers; TTL = 3.0 s.", "Dự phòng Looming: TTC = A / (dA/dt) chống nhiễu độ sâu tức thời; TTL = 3.0 s."),
        ],
        accent=C_CYAN, body_pt=18,
    )
    add_styled_table(
        s8, 0.5, 4.35, 12.33, 2.45,
        headers=[
            T("ISO Standard", "Tiêu chuẩn ISO"),
            T("Safety Parameter", "Tham số An toàn"),
            T("Default", "Mặc định"),
            T("Clamped Safe Range", "Dải Khóa Biên An toàn"),
        ],
        rows=[
            ["ISO 15623 (FCW)", "fcw_ttc_critical_s (Level-2 Brake)", "1.60 s", "[0.80, 2.20] s"],
            ["ISO 15623 (FCW)", "fcw_ttc_caution_s (Level-1 Caution)", "2.70 s", "[1.80, 4.00] s (crit <= caut - 0.2 s)"],
            ["ISO 17361 (LDW)", "ldw_offset_thresh_m / persist_s", "0.70 m / 0.40 s", "[0.35, 1.20] m / [0.10, 1.50] s"],
        ],
        col_widths=[2.5, 4.4, 2.0, 3.43],
        highlight_rows=[0],
        font_pt=16,
    )
    set_notes(
        s8,
        T(
            "[Time: 45s] Raw bounding boxes often include sky or road background at their corners. "
            "Applying a 20% horizontal ROI inset and fitting Ordinary Least Squares against 64-beam Velodyne LiDAR yields alpha = 0.997823 and beta = 0.059170. "
            "Each tracked object then runs a 1D Adaptive Kalman filter with physical acceleration clamping and an Optical Looming backup, feeding hard-clamped ISO 15623 and ISO 17361 alert thresholds.",
            "[Thời lượng: 45s] Hộp giới hạn thô thường lẫn nền trời hoặc mặt đường ở các góc. "
            "Cắt viền ROI 20% kết hợp khớp OLS với LiDAR 64 tia cho hệ số alpha = 0.997823 và beta = 0.059170. "
            "Mỗi track chạy bộ lọc 1D Adaptive Kalman kèm dự phòng Optical Looming để tính TTC cấp cho các ngưỡng cảnh báo ISO 15623 và ISO 17361 đã khóa biên an toàn.",
        ),
    )

    # =========================================================================
    # SLIDE 9 — 3D KINODYNAMIC FUSION (ClothoidDepthVOEngine v5.1)
    # =========================================================================
    s9 = mk_slide(
        "PART 2 • 3D KINODYNAMIC FUSION", "PHẦN 2 • HỢP NHẤT ĐỘNG HỌC 3D",
        "ClothoidDepthVOEngine v5.1: Curve Stability, VL2 & Auto-FOE",
        "ClothoidDepthVOEngine v5.1: Ổn định Khúc cua, Làn ảo VL2 & Auto-FOE",
        "09 / 24", C_EMERALD,
    )
    add_bullet_card(
        s9, 0.5, 1.45, 6.0, 2.55,
        T("1. Object-Masked KLT VO + Clothoid x(s)", "1. KLT VO có Mặt nạ Vật thể & Quỹ đạo Clothoid"),
        [
            T("Clean background flow: Tracks KLT strictly outside vehicle/VRU boxes and above hood.", "Luồng nền sạch: Chỉ bám KLT ngoài hộp vật cản động và phía trên nắp capo."),
            T("Cubic Clothoid: x(s) = 0.5*k0*s^2 + (1/6)*gamma*s^3 recovers curved ego path without CAN-bus.", "Clothoid bậc 3: x(s) = 0.5*k0*s^2 + (1/6)*gamma*s^3 tái tạo quỹ đạo cong không cần CAN-bus."),
        ],
        accent=C_CYAN, body_pt=18,
    )
    add_bullet_card(
        s9, 6.75, 1.45, 6.08, 2.55,
        T("2. 4-State Steering Phase Machine", "2. Máy Trạng thái 4 Pha Lái"),
        [
            T("Phase-aware smoothing: STRAIGHT -> ENTERING -> APEX -> EXITING adapts filter responsiveness.", "Làm mượt theo pha: STRAIGHT -> ENTERING -> APEX -> EXITING thích nghi độ nhạy."),
            T("Zero stationary drift: Locks corridor completely (0.000 px) when ego vehicle stops.", "Khóa trôi tĩnh: Đóng băng hành lang (0.000 px) khi xe dừng đèn đỏ."),
        ],
        accent=C_EMERALD, body_pt=18,
    )
    add_bullet_card(
        s9, 0.5, 4.25, 6.0, 2.60,
        T("3. 3D Road Geometry & Virtual Lane 2 (VL2)", "3. Hình học Đường 3D & Làn ảo Lề phải (VL2)"),
        [
            T("Curb & intersection detection: Back-projects non-object road depth (curb >= 0.14 m, open >= 12 m).", "Nhận diện vỉa hè & giao lộ: Chiếu ngược độ sâu mặt đường (vỉa hè >= 0.14 m, giao lộ >= 12 m)."),
            T("Graceful fallback: Synthesizes VL2 right boundary when painted Lane 2 disappears.", "Dự phòng mượt: Tự tổng hợp làn lề phải VL2 khi vạch kẻ phải mờ/mất."),
        ],
        accent=C_AMBER, body_pt=18,
    )
    add_bullet_card(
        s9, 6.75, 4.25, 6.08, 2.60,
        T("4. Online Auto-FOE & Strict In-Lane Gating", "4. Tự hiệu chuẩn Auto-FOE & Lọc Trong làn"),
        [
            T("Online horizon calibration: Huber-weighted radial flow solves (foe_x, horizon_y) in < 0.02 ms.", "Hiệu chuẩn chân trời: Hệ phương trình Huber tìm điểm tụ (foe_x, horizon_y) trong < 0.02 ms."),
            T("VRU & lane safety: Strict ego-corridor gating eliminates adjacent-lane false FCW; 0 VRU draw-over.", "An toàn VRU: Lọc chặt hành lang xe triệt tiêu báo giả làn bên; tuyệt đối không vẽ đè VRU."),
        ],
        accent=C_ROSE, body_pt=18,
    )
    set_notes(
        s9,
        T(
            "[Time: 50s] ClothoidDepthVOEngine v5.1 resolves the temporal failures that static metrics hide. "
            "By masking out dynamic vehicles before KLT tracking, we recover clean ego velocity and yaw rate for a cubic Clothoid corridor. "
            "A 4-state phase machine prevents straight-road false bending and eliminates curve-exit lag, while 3D road geometry synthesizes Virtual Lane 2 curbs and Auto-FOE calibrates camera pitch online in under 0.02 ms.",
            "[Thời lượng: 50s] ClothoidDepthVOEngine v5.1 giải quyết các lỗi động học liên khung mà chỉ số tĩnh thường bỏ sót. "
            "Nhờ che mặt nạ vật cản động trước khi chạy KLT, hệ thống khôi phục vận tốc và góc xoay cho hành lang Clothoid bậc ba. "
            "Máy trạng thái 4 pha triệt tiêu trễ thoát cua và trôi tĩnh, trong khi hình học đường 3D tổng hợp làn ảo VL2 và Auto-FOE tự hiệu chuẩn chân trời trong chưa tới 0.02 ms.",
        ),
    )

    # =========================================================================
    # SLIDE 10 — RESULTS: SUBSYSTEM 1 (DETECTION PARETO & BYTETRACK ABLATION)
    # =========================================================================
    s10 = mk_slide(
        "PART 3 • EXPERIMENTAL RESULTS", "PHẦN 3 • KẾT QUẢ THỰC NGHIỆM",
        "Subsystem 1: Multi-Gen YOLO Pareto & ByteTrack Ablation",
        "Phân hệ 1: Đường biên Pareto YOLO & Ablation ByteTrack",
        "10 / 24", C_CYAN,
    )
    add_styled_table(
        s10, 0.5, 1.40, 12.33, 2.25,
        headers=[
            T("Model (BDD100K 100 ep)", "Mô hình (BDD100K 100 ep)"),
            "Params / GFLOPs",
            "mAP50 / 50-95",
            T("Det / Track (ms)", "Det / Track (ms)"),
            T("KITTI ID_Sw (↓)", "KITTI ID_Sw (↓)"),
        ],
        rows=[
            ["YOLOv10n", "2.3M / 6.7G", "46.53% / 25.72%", "9.14 / 12.00 ms", "101"],
            ["YOLOv8s", "11.2M / 28.6G", "53.99% / 30.40%", "10.57 / 13.83 ms", "82"],
            ["YOLO11s", "9.4M / 21.5G", "53.57% / 30.22%", "10.83 / 14.08 ms", "110"],
            ["YOLOv10s (Selected)", "7.2M / 21.6G", "53.52% / 30.22%", "9.31 / 12.38 ms", "73 (Best)"],
        ],
        col_widths=[3.1, 2.3, 2.5, 2.43, 2.0],
        highlight_rows=[3],
        font_pt=16,
    )
    add_image_frame(
        s10, media_dir / "fig_sub1_04_detection_pareto.png",
        0.5, 3.82, 6.05, 3.10,
        caption=T("Figure 6.4: Detection Pareto Frontier (-35.7% params vs. YOLOv8s).", "Hình 6.4: Đường biên Pareto (-35.7% tham số so với YOLOv8s)."),
        white_bg=True,
    )
    add_image_frame(
        s10, media_dir / "fig_sub1_05_bytetrack_ablation.png",
        6.78, 3.82, 6.05, 3.10,
        caption=T("Figure 6.5: ByteTrack ablation (low_thresh=0.30 optimal: 73 ID_Sw, 12.23 ms).", "Hình 6.5: Ablation ByteTrack (low_thresh=0.30 tối ưu: 73 ID_Sw, 12.23 ms)."),
        white_bg=True,
    )
    set_notes(
        s10,
        T(
            "[Time: 50s] Across four YOLO generations trained for 100 epochs on 10-class BDD100K, YOLOv10s matches YOLO11s at 30.22% mAP50-95 "
            "while cutting parameters by 35.7% compared to YOLOv8s (7.2M vs 11.2M) and running NMS-free at 9.31 ms. "
            "In our controlled ByteTrack ablation on 834 KITTI frames, track_low_thresh = 0.30 strictly dominates 0.10 and 0.20, achieving the fewest ID switches (73) at 81.8 FPS.",
            "[Thời lượng: 50s] Trên 4 thế hệ YOLO huấn luyện cùng cấu hình 100 epochs BDD100K 10 lớp, YOLOv10s đạt 30.22% mAP50-95 ngang YOLO11s "
            "nhưng giảm 35.7% tham số so với YOLOv8s và chạy không NMS chỉ 9.31 ms. Ablation ByteTrack trên 834 khung KITTI xác nhận ngưỡng low_thresh = 0.30 tối ưu nhất với 73 ID Switches ở 81.8 FPS.",
        ),
    )

    # =========================================================================
    # SLIDE 11 — RESULTS: SUBSYSTEM 2 (LANE DETECTION & LDW)
    # =========================================================================
    s11 = mk_slide(
        "PART 3 • EXPERIMENTAL RESULTS", "PHẦN 3 • KẾT QUẢ THỰC NGHIỆM",
        "Subsystem 2: Hybrid-Anchor Lane Detection (UFLDv2-R18) & LDW",
        "Phân hệ 2: Phát hiện Làn đường Neo lai (UFLDv2-R18) & LDW",
        "11 / 24", C_AMBER,
    )
    add_image_frame(
        s11, media_dir / "fig_sub2_01_culane_scenarios.png",
        0.5, 1.45, 6.2, 3.65,
        caption=T("Figure 6.6: CULane 9-scenario F1 evaluation (Crowded = 76.47%).", "Hình 6.6: Đánh giá F1 trên 9 kịch bản CULane (Crowded = 76.47%)."),
        white_bg=True,
    )
    add_image_frame(
        s11, media_dir / "fig_sub2_02_lane_pareto.png",
        6.9, 1.45, 5.93, 3.65,
        caption=T("Figure 6.7: Lane speed vs. F1 Pareto (UFLDv2-R18: 4.70 ms FP16).", "Hình 6.7: Pareto tốc độ vs. F1 làn đường (UFLDv2-R18: 4.70 ms FP16)."),
        white_bg=True,
    )
    add_kpi_card(s11, 0.5, 5.25, 2.95, 1.65, "4.70 ms", T("Pure GPU Latency", "Độ trễ GPU thuần"), T("~212.8 FPS (Tesla T4 FP16)", "~212.8 FPS (Tesla T4 FP16)"), C_CYAN)
    add_kpi_card(s11, 3.65, 5.25, 2.95, 1.65, "76.20%", T("CULane F1 [Ref]", "F1 CULane [Ref]"), T("71.5–76.2% local T4 val", "71.5–76.2% kiểm định T4"), C_AMBER)
    add_kpi_card(s11, 6.80, 5.25, 2.95, 1.65, "-71.4%", T("Jitter Reduction", "Giảm Độ giật Làn"), T("B-Spline + EMA (+0.08 ms)", "B-Spline + EMA (+0.08 ms)"), C_EMERALD)
    add_kpi_card(s11, 9.95, 5.25, 2.88, 1.65, "0.12 m", T("Straight Offset", "Lệch ngang Đường thẳng"), T("KITTI 834f standalone", "KITTI 834f độc lập"), C_BLUE)
    set_notes(
        s11,
        T(
            "[Time: 45s] For Subsystem 2, UFLDv2 ResNet-18 achieves 4.70 ms pure GPU latency (~212.8 FPS) in FP16 with 71.5–76.2% CULane F1 (76.47% in Crowded scenes). "
            "Adding lightweight B-Spline and EMA temporal smoothing reduces inter-frame lane jitter by 71.4% at only +0.08 ms CPU cost, leaving ample GPU budget for concurrent depth and detection.",
            "[Thời lượng: 45s] Ở Phân hệ 2, UFLDv2 ResNet-18 chạy FP16 chỉ mất 4.70 ms GPU thuần (~212.8 FPS), đạt 71.5–76.2% F1 trên CULane (kịch bản Crowded đạt 76.47%). "
            "Bổ sung làm mượt thời gian B-Spline + EMA giảm tới 71.4% độ giật liên khung chỉ với +0.08 ms CPU, chừa dư ngân sách GPU cho độ sâu và phát hiện vật cản.",
        ),
    )

    # =========================================================================
    # SLIDE 12 — RESULTS: SUBSYSTEM 3 (LIDAR CROSS-VAL & TTC MATRIX)
    # =========================================================================
    s12 = mk_slide(
        "PART 3 • EXPERIMENTAL RESULTS", "PHẦN 3 • KẾT QUẢ THỰC NGHIỆM",
        "Subsystem 3: LiDAR-Calibrated Metric Depth & 12-Combo TTC Matrix",
        "Phân hệ 3: Kiểm chứng chéo LiDAR 64 tia & Ma trận 12 tổ hợp TTC",
        "12 / 24", C_PURPLE,
    )
    add_image_frame(
        s12, media_dir / "fig_sub3_01_lidar_crossval.png",
        0.5, 1.45, 6.2, 3.65,
        caption=T("Figure 6.8: 64-beam LiDAR cross-validation (MAE_Z = 0.671 m, AbsRel = 2.35%).", "Hình 6.8: Kiểm chứng chéo LiDAR 64 tia (MAE_Z = 0.671 m, AbsRel = 2.35%)."),
        white_bg=True,
    )
    add_image_frame(
        s12, media_dir / "fig_sub3_03_ttc_matrix.png",
        6.9, 1.45, 5.93, 3.65,
        caption=T("Figure 6.10: 12-combination Depth x TTC trade-off matrix (1D Kalman optimal).", "Hình 6.10: Ma trận đánh đổi 12 tổ hợp Độ sâu x TTC (1D Kalman tối ưu)."),
        white_bg=True,
    )
    add_kpi_card(s12, 0.5, 5.25, 2.95, 1.65, "86.9 MB", T("Standalone VRAM", "VRAM Độc lập"), T("~32x lighter than UniDepth", "Nhẹ hơn ~32x UniDepth (2.8GB)"), C_EMERALD)
    add_kpi_card(s12, 3.65, 5.25, 2.95, 1.65, "0.671 m", T("Calibrated MAE_Z", "MAE_Z Hiệu chuẩn"), T("RMSE = 1.229 m (KITTI 834f)", "RMSE = 1.229 m (KITTI 834f)"), C_PURPLE)
    add_kpi_card(s12, 6.80, 5.25, 2.95, 1.65, "0.30 m/s", T("Velocity MAE_vz", "Sai số Vận tốc"), T("1D Adaptive Kalman filter", "Bộ lọc 1D Adaptive Kalman"), C_CYAN)
    add_kpi_card(s12, 9.95, 5.25, 2.88, 1.65, "0.05 s", T("TTC MAE", "Sai số TTC"), T("Meets ISO 15623 precision", "Đạt chuẩn chính xác ISO 15623"), C_AMBER)
    set_notes(
        s12,
        T(
            "[Time: 45s] On 1,000 KITTI Depth frames, Depth Anything V2 Metric ViT-S uses only 86.9 MB standalone VRAM — roughly 32x lighter than UniDepth. "
            "After 64-beam LiDAR OLS calibration on the 834-frame benchmark, distance error drops to 0.671 m MAE (2.35% AbsRel), "
            "and our 12-combination Depth-by-TTC study confirms 1D Adaptive Kalman + Optical Looming achieves 0.30 m/s velocity MAE and 0.05 s TTC MAE.",
            "[Thời lượng: 45s] Trên 1,000 ảnh KITTI Depth, Depth Anything V2 ViT-S chỉ tốn 86.9 MB VRAM độc lập — nhẹ hơn khoảng 32 lần so với UniDepth. "
            "Sau hiệu chuẩn OLS theo LiDAR 64 tia trên 834 khung hình, sai số khoảng cách giảm xuống 0.671 m MAE (AbsRel 2.35%), "
            "và thực nghiệm 12 tổ hợp TTC xác nhận 1D Adaptive Kalman + Looming đạt MAE vận tốc 0.30 m/s và MAE TTC 0.05 s.",
        ),
    )

    # =========================================================================
    # SLIDE 13 — INFERENCE OPTIMIZATION: BEFORE VS AFTER & 6-STAGE LATENCY
    # =========================================================================
    s13 = mk_slide(
        "PART 3 • INFERENCE OPTIMIZATION", "PHẦN 3 • TỐI ƯU HÓA SUY LUẬN",
        "Before vs. After ONNX/TensorRT & 6-Stage Latency (Pipeline v5.4)",
        "So sánh Trước vs. Sau ONNX/TensorRT & Độ trễ 6 Công đoạn (v5.4)",
        "13 / 24", C_CYAN,
    )
    add_styled_table(
        s13, 0.5, 1.40, 12.33, 2.25,
        headers=[
            T("Subsystem Model", "Mô hình Phân hệ"),
            T("PyTorch FP16", "PyTorch FP16"),
            T("Accelerated", "Sau tối ưu"),
            T("Speedup", "Tăng tốc"),
            T("Parity & Gate Decision", "Tương đương & Quyết định Cổng"),
        ],
        rows=[
            ["YOLOv10s", "11.36 ms", "5.04 ms (TRT)", "2.25x", T("Recall@50 = 94.64% -> PROMOTED", "Recall@50 = 94.64% -> CHỌN TRT")],
            ["DA-V2 Metric ViT-S", "23.15 ms", "10.12 ms (ORT)", "2.29x", T("MAE = 0.0217 m, 0 NaN -> PROMOTED", "MAE = 0.0217 m, 0 NaN -> CHỌN ORT")],
            ["UFLDv2 ResNet-18", "6.78 ms", "10.40 ms (ORT)", "0.65x", T("Speed Gate KEPT PyTorch (-3.62 ms)", "Speed Gate GIỮ PyTorch (-3.62 ms)")],
        ],
        col_widths=[2.5, 1.75, 2.05, 1.35, 4.68],
        highlight_rows=[0, 1],
        font_pt=16,
    )
    add_image_frame(
        s13, media_dir / "fig_exp_01_latency_v54.png",
        0.5, 3.82, 7.65, 3.12,
        caption=T("Figure 6.12: Per-stage latency across 834 KITTI frames (Tesla T4, Pipeline_test_v5.4).", "Hình 6.12: Phân rã độ trễ 6 công đoạn trên 834 khung KITTI (Tesla T4, v5.4)."),
        white_bg=True,
    )
    add_bullet_card(
        s13, 8.35, 3.82, 4.48, 3.12,
        T("End-to-End Budget (834f)", "Ngân sách Toàn tuyến (834f)"),
        [
            T("Mean AI: 27.24 ms (36.71 FPS).", "AI Trung bình: 27.24 ms (36.71 FPS)."),
            T("P95 AI: 32.92 ms (<= 35 ms PASS).", "AI P95: 32.92 ms (<= 35 ms ĐẠT)."),
            T("Peak VRAM: 1736.88 MB (~1.70 GB).", "VRAM Đỉnh: 1736.88 MB (~1.70 GB)."),
            T("Speed Gate: Saved 3.62 ms on UFLDv2.", "Cổng tốc độ: Tiết kiệm 3.62 ms UFLDv2."),
        ],
        accent=C_EMERALD, body_pt=18, title_pt=18,
    )
    set_notes(
        s13,
        T(
            "[Time: 55s] This slide directly answers the Council's inference optimization benchmark question. "
            "Exporting Mixed-FP16 ONNX models accelerated YOLOv10s by 2.25x on TensorRT (94.64% Recall@IoU50) and Depth Anything V2 by 2.29x on ORT-CUDA (0.0217 m MAE, 0 NaN). "
            "Crucially, our automated Speed Gate detected that ORT-CUDA added dispatch overhead to lightweight UFLDv2-R18 on Tesla T4 and retained PyTorch FP16, saving 3.62 ms per frame. "
            "End-to-end across all 834 frames, mean AI latency is 27.24 ms (36.71 FPS) with P95 at 32.92 ms and 1.70 GB peak VRAM.",
            "[Thời lượng: 55s] Bảng này đối chiếu trực tiếp Trước và Sau tối ưu suy luận. "
            "YOLOv10s tăng tốc 2.25x trên TensorRT (Recall@50 94.64%) và Depth Anything V2 tăng tốc 2.29x trên ORT-CUDA (MAE 0.0217 m, 0 NaN). "
            "Đặc biệt, Cổng Tốc độ tự động phát hiện ONNX-CUDA chậm hơn PyTorch FP16 trên UFLDv2-R18 nên giữ PyTorch FP16, tiết kiệm 3.62 ms/khung. "
            "Toàn tuyến 834 khung đạt 27.24 ms trung bình (36.71 FPS), P95 32.92 ms và VRAM đỉnh 1.70 GB.",
        ),
    )

    # =========================================================================
    # SLIDE 14 — UNIFIED 11-GATE KINODYNAMIC ORACLE (834 FRAMES)
    # =========================================================================
    s14 = mk_slide(
        "PART 3 • TEMPORAL & SAFETY VERIFICATION", "PHẦN 3 • KIỂM CHỨNG ĐỘNG HỌC & AN TOÀN",
        "Unified 11-Gate Kinodynamic & Safety Oracle (ALL_PASS = True)",
        "Bộ Đối chứng 11 Cổng Động học & An toàn Hợp nhất (ALL_PASS = True)",
        "14 / 24", C_EMERALD,
    )
    add_styled_table(
        s14, 0.5, 1.45, 6.55, 5.40,
        headers=[
            T("Gate", "Cổng"),
            T("Temporal / Safety Metric", "Chỉ số Động học / An toàn"),
            T("Measured", "Thực đo"),
            T("Status", "KQ"),
        ],
        rows=[
            ["SAFETY", T("Stationary Drift (Seq 0002)", "Trôi tĩnh (Seq 0002)"), "0.000 px", "PASS"],
            ["SAFETY", T("VRU Draw-Over / Desync", "Vẽ đè VRU / Lệch HUD"), "0 / 0", "PASS"],
            ["H1 / H3", T("Hood Drift / BBox Penetr.", "Trôi capo / Xuyên hộp"), "0.44 px / 0", "PASS"],
            ["H4 / H5", T("Far Ego >40m / Unwind Err", "Gán xa >40m / Lỗi trả lái"), "0 / 4.4 px", "PASS"],
            ["G1", T("Max |dX|@18m / Sign Flips", "Nhảy |dX|@18m / Đảo dấu"), "1.18 m / 0", "PASS"],
            ["G2", T("BEV ADE (Seq 0001 / 0000)", "BEV ADE (Seq 0001 / 0000)"), "0.51 / 0.70 m", "PASS"],
            ["G3 / G4", T("False Bend / Exit Lag", "Cong giả / Trễ thoát cua"), "3.18% / 0 f", "PASS"],
            ["G5 / G6", T("Free-Space / Clothoid VO", "Không gian trống / VO"), "97.1% / 5.57 ms", "PASS"],
        ],
        col_widths=[1.15, 2.85, 1.65, 0.90],
        highlight_rows=[0, 1, 6],
        font_pt=16,
    )
    add_image_frame(
        s14, media_dir / "fig_exp_02_clothoid_curve_exit.jpg",
        7.25, 1.45, 5.58, 3.60,
        caption=T("Figure 6.13: Curve-exit unwind verification (Seq 0001 f0242, G4 = 0, H5 = 4.4 px).", "Hình 6.13: Kiểm chứng thoát cua (Seq 0001 f0242, G4 = 0, H5 = 4.4 px)."),
        white_bg=False, border_color=C_EMERALD,
    )
    add_bullet_card(
        s14, 7.25, 5.20, 5.58, 1.65,
        T("ISO Safety Events (834 Frames)", "Sự kiện An toàn ISO (834 Khung)"),
        [
            T("FCW: 0 Critical, 24 Caution frames (no false spikes).", "FCW: 0 Critical, 24 Caution (không báo giả)."),
            T("LDW: 22 Warning, 441 Standby (353 open intersections).", "LDW: 22 Warning, 441 Standby (353 khung giao lộ)."),
        ],
        accent=C_CYAN, body_pt=18, title_pt=18,
    )
    set_notes(
        s14,
        T(
            "[Time: 50s] Frame-averaged accuracy alone cannot guarantee driving safety. "
            "Our 11-gate differential oracle evaluates all 834 KITTI frames sequentially and passes every invariant: "
            "0.000 px stationary drift, 0 VRU draw-over, 0 bounding-box penetrations, 0 sign flips, 0 curve-exit lag frames, 0.513 m curved BEV ADE, and 97.1% free-space coverage.",
            "[Thời lượng: 50s] Chỉ số trung bình từng khung không đủ bảo đảm an toàn lái xe. "
            "Bộ đối chứng 11 cổng chạy trên đủ 834 khung KITTI đều đạt PASS: trôi tĩnh 0.000 px, 0 vẽ đè VRU, 0 xuyên hộp xe, 0 đảo dấu, 0 khung trễ thoát cua, "
            "BEV ADE đường cong 0.513 m và độ phủ không gian trống 97.1%.",
        ),
    )

    # =========================================================================
    # SLIDE 15 — FAILURE CASES & EDGE-SCENARIO ANALYSIS
    # =========================================================================
    s15 = mk_slide(
        "PART 3 • ERROR ANALYSIS", "PHẦN 3 • PHÂN TÍCH CA LỖI",
        "Failure Cases & Residual Edge-Scenario Analysis",
        "Phân tích Ca lỗi Thực tế & Các Kịch bản Biên",
        "15 / 24", C_ROSE,
    )
    add_image_frame(
        s15, media_dir / "fig_exp_03_failure_gallery.jpg",
        0.5, 1.45, 12.33, 2.75,
        caption=T("Figure 6.14: Real failure scenarios from validation runs — (a) Near-field occlusion, (b) Nighttime glare, (c) Distant small objects (< 32x32 px).", "Hình 6.14: Các tình huống lỗi thực tế — (a) Che khuất gần, (b) Chói đèn ban đêm, (c) Vật thể nhỏ cự ly xa (< 32x32 px)."),
        white_bg=True,
    )
    add_bullet_card(
        s15, 0.5, 4.40, 6.0, 2.45,
        T("Observed Monocular Failure Modes", "Các Dạng Lỗi Thị giác Đơn mục"),
        [
            T("Severe occlusion: Hidden pedestrians/markings behind parked vans until re-emergence.", "Che khuất nặng: Người đi bộ/vạch làn khuất sau xe tải đỗ cho tới khi lộ diện."),
            T("Distant small targets (<32x32 px): Beyond 55–60 m, box jitter and depth noise rise.", "Vật nhỏ cự ly xa (>55 m): Độ rung hộp và nhiễu độ sâu tăng ở đầu vào 640x640."),
        ],
        accent=C_ROSE, body_pt=18, title_pt=18,
    )
    add_bullet_card(
        s15, 6.75, 4.40, 6.08, 2.45,
        T("Implemented Engineering Mitigations", "Biện pháp Giảm thiểu Đã Tích hợp"),
        [
            T("Tracking & geometry: 30-frame ByteTrack buffer, VL2 curb fallback, and H4 >40 m gating.", "Bám vết & hình học: Bộ đệm ByteTrack 30 khung, làn ảo VL2 và cổng H4 >40 m."),
            T("Graceful degradation: LDW switches to Standby across 353 unmarked intersection frames.", "Hạ cấp an toàn: LDW tự về Standby qua 353 khung giao lộ không vạch thay vì bịa làn."),
        ],
        accent=C_AMBER, body_pt=18, title_pt=18,
    )
    set_notes(
        s15,
        T(
            "[Time: 45s] Honest error analysis reveals four residual edge cases inherent to monocular RGB cameras: "
            "complete near-field occlusion, nighttime headlight glare or deep tree shadows, small targets beyond 55 meters, and wide unmarked intersections. "
            "Rather than hallucinating predictions, the system mitigates them via a 30-frame tracker buffer, VL2 curb fallback, far-field H4 gating, and automatic LDW Standby.",
            "[Thời lượng: 45s] Phân tích lỗi trung thực chỉ ra 4 ca biên cố hữu của camera đơn mục: che khuất gần hoàn toàn, chói đèn ban đêm/bóng cây gắt, "
            "vật nhỏ ngoài 55 m và giao lộ rộng không vạch. Hệ thống chủ động giảm thiểu bằng bộ đệm 30 khung, làn ảo VL2, cổng lọc xa H4 và chuyển LDW sang Standby thay vì bịa đặt vạch làn.",
        ),
    )

    # =========================================================================
    # SLIDE 16 — SOFTWARE ARCHITECTURE: 5-THREAD ZERO-QUEUE-LAG (adas_app v1.0.0)
    # =========================================================================
    s16 = mk_slide(
        "PART 4 • SOFTWARE ARCHITECTURE", "PHẦN 4 • KIẾN TRÚC PHẦN MỀM",
        "adas_app v1.0.0: 5-Thread Zero-Queue-Lag Runtime Architecture",
        "adas_app v1.0.0: Kiến trúc Đa luồng 5-Thread Không trễ Hàng đợi",
        "16 / 24", C_CYAN,
    )
    add_styled_table(
        s16, 0.5, 1.45, 12.33, 3.65,
        headers=[
            T("Thread / Worker", "Luồng / Worker"),
            T("Cadence", "Tần số"),
            T("Responsibility & Isolation Contract", "Trách nhiệm & Cơ chế Cô lập"),
        ],
        rows=[
            ["1. CameraGrabberThread", "30–60 Hz", T("USB UVC / Jetson CSI NVMM / Video -> LatestFrameSlot (maxsize=1, Drop-Oldest).", "Thu ảnh USB / Jetson CSI NVMM / Video -> LatestFrameSlot (maxsize=1, bỏ khung cũ).")],
            ["2. PerceptionWorkerThread", "~36.7 Hz (T4)", T("Runs 1->3->2->4 + Clothoid v5.1; publishes immutable FrameRecord v1.0.0.", "Chạy 1->3->2->4 + Clothoid v5.1; phát bản ghi bất biến FrameRecord v1.0.0.")],
            ["3. MainWindow (Qt6 GUI)", "60 Hz UI", T("Renders HUD + 8-row ISO target stack; never blocks on AI inference.", "Vẽ HUD + bảng mục tiêu ISO 8 dòng; tuyệt đối không bị chặn bởi suy luận AI.")],
            ["4. AudioAlertWorker", "Event-driven", T("Synthesized ISO WAV alerts + per-level cooldown + stationary mute lock.", "Phát âm thanh WAV chuẩn ISO + cooldown từng mức + khóa tắt tiếng khi dừng xe.")],
            ["5. SessionRecorderWorker", "Async I/O", T("Writes 5-file blackbox (MP4, JSONL, meta, SHA256SUMS.txt) on background disk.", "Ghi hộp đen 5 tệp (MP4, JSONL, meta, SHA256SUMS.txt) trên luồng đĩa nền.")],
        ],
        col_widths=[3.1, 1.6, 7.63],
        highlight_rows=[0, 1],
        font_pt=16,
    )
    add_bullet_card(
        s16, 0.5, 5.25, 12.33, 1.65,
        T("Production Engineering Highlights", "Điểm nhấn Kỹ thuật Phần mềm"),
        [
            T("Lock-free ConfigSnapshot: Live YAML edits swap atomically with 300 ms debounced write-then-rename save.", "ConfigSnapshot không khóa: Chỉnh YAML trực tiếp hoán đổi nguyên tử, lưu đĩa an toàn sau 300 ms."),
            T("Zero-copy ONNX mmap & Pure-NumPy ByteTrack: Eliminates PyTorch/scipy bloat on consumer Windows targets.", "Kiểm tra ONNX mmap zero-copy & ByteTrack thuần NumPy: Loại bỏ hoàn toàn PyTorch/scipy nặng nề trên Windows."),
        ],
        accent=C_EMERALD, body_pt=18, title_pt=18,
    )
    set_notes(
        s16,
        T(
            "[Time: 45s] Transitioning from notebooks to live driving requires eliminating FIFO queue lag. "
            "adas_app v1.0.0 decouples capture, AI perception, 60 Hz Qt6 rendering, ISO audio alerts, and 5-file blackbox recording across five isolated threads "
            "connected by a lock-free LatestFrameSlot (maxsize = 1) and immutable FrameRecord v1.0.0 snapshots.",
            "[Thời lượng: 45s] Đưa mô hình từ notebook lên ứng dụng thực tế đòi hỏi triệt tiêu trễ hàng đợi FIFO. "
            "adas_app v1.0.0 tách biệt 5 luồng độc lập kết nối qua bộ đệm không khóa LatestFrameSlot (maxsize=1) và hợp đồng FrameRecord v1.0.0, "
            "kèm nạp nóng YAML không khóa và ghi hộp đen 5 tệp có kiểm chứng SHA-256.",
        ),
    )

    # =========================================================================
    # SLIDE 17 — UI/UX SHOWCASE (Visual-First 3-Panel)
    # =========================================================================
    s17 = mk_slide(
        "PART 4 • UI/UX PRODUCT", "PHẦN 4 • GIAO DIỆN SẢN PHẨM",
        "UI/UX Showcase: Desktop Split-View, Auto-FOE & Cockpit Mode",
        "Trực quan Giao diện: Desktop Split-View, Auto-FOE & Chế độ Buồng lái",
        "17 / 24", C_BLUE,
    )
    add_image_frame(
        s17, media_dir / "fig_ui_02_running_hud.jpg",
        0.5, 1.45, 6.05, 3.55,
        caption=T("Figure 5.3: Desktop Split-View with 8-row flush ISO target stack ([EGO] / [OUT]).", "Hình 5.3: Desktop Split-View với bảng mục tiêu ISO 8 dòng ([EGO] / [OUT])."),
        white_bg=False, border_color=C_CYAN,
    )
    add_image_frame(
        s17, media_dir / "fig_ui_07_cockpit_mode.jpg",
        6.78, 1.45, 6.05, 3.55,
        caption=T("Figure 5.7: Fullscreen In-Vehicle Cockpit Mode (F11) with touch bottom bar.", "Hình 5.7: Chế độ Buồng lái Toàn màn hình (F11) với thanh cảm ứng."),
        white_bg=False, border_color=C_EMERALD,
    )
    add_bullet_card(
        s17, 0.5, 5.15, 12.33, 1.75,
        T("Human-Centered Automotive Ergonomics", "Thiết kế Công thái học Ô tô"),
        [
            T("Dark Automotive palette (#0B0F19): Minimizes nighttime cabin glare; instant runtime EN/VI language switching.", "Bảng màu Dark Automotive (#0B0F19): Giảm chói ban đêm; chuyển đổi song ngữ EN/VI tức thì."),
            T("Interactive calibration & safety clamps: Drag Horizon/Hood ROI directly, live Auto-FOE, and hard-clamped ISO bounds.", "Hiệu chuẩn trực tiếp & khóa biên an toàn: Kéo đường Chân trời/Capo, Auto-FOE và khóa chặt ngưỡng ISO."),
        ],
        accent=C_BLUE, body_pt=18, title_pt=18,
    )
    set_notes(
        s17,
        T(
            "[Time: 40s] The PySide6 interface follows a Dark Automotive palette to minimize cabin glare. "
            "Desktop Split-View exposes live 6-stage latency telemetry, interactive Horizon/Hood calibration, and clamped ISO settings, "
            "while pressing F11 enters Fullscreen Cockpit Mode with a touch-friendly bottom bar. Both modes support instant English/Vietnamese switching.",
            "[Thời lượng: 40s] Giao diện PySide6 theo tông Dark Automotive giảm chói ban đêm. "
            "Chế độ Desktop Split-View cung cấp đủ thanh đo độ trễ 6 công đoạn, hiệu chuẩn chân trời/capo trực tiếp và bảng mục tiêu 8 dòng, "
            "còn phím F11 chuyển sang Chế độ Buồng lái Toàn màn hình kèm chuyển đổi song ngữ Anh/Việt tức thì.",
        ),
    )

    # =========================================================================
    # SLIDE 18 — CROSS-PLATFORM EDGE PACKAGING & CI/CD PIPELINE
    # =========================================================================
    s18 = mk_slide(
        "PART 4 • DEPLOYMENT & CI/CD", "PHẦN 4 • TRIỂN KHAI BIÊN & CI/CD",
        "Cross-Platform Edge Native Packaging & Automated CI Pipeline",
        "Đóng gói Edge Native Đa nền tảng & Quy trình CI Tự động",
        "18 / 24", C_EMERALD,
    )
    add_styled_table(
        s18, 0.5, 1.45, 12.33, 2.55,
        headers=[
            T("Release Target", "Gói Phát hành"),
            T("Hardware / OS", "Phần cứng / HĐH"),
            T("Inference Backend", "Backend Suy luận"),
            T("Packaging & System Integration", "Đóng gói & Tích hợp Hệ thống"),
        ],
        rows=[
            ["win-dml", "Windows x64 (iGPU)", "ORT-DirectML", T("PyInstaller --onedir + setup_windows.ps1 + .lnk", "PyInstaller --onedir + setup_windows.ps1 + .lnk")],
            ["win-rtx", "Windows x64 (RTX)", "TensorRT + ORT-CUDA", T("NVML telemetry + .engine cache + .lnk shortcut", "NVML telemetry + bộ đệm .engine + lối tắt .lnk")],
            ["jetson-bundle", "Jetson Orin Nano (JP6)", "TensorRT FP16 + CUDA", T("venv --system-site-packages + systemd + CSI NVMM", "venv --system-site-packages + systemd + CSI NVMM")],
        ],
        col_widths=[2.1, 2.7, 2.5, 5.03],
        highlight_rows=[2],
        font_pt=16,
    )
    add_bullet_card(
        s18, 0.5, 4.25, 6.0, 2.60,
        T("Why Edge Native Instead of Docker?", "Vì sao Edge Native thay vì Docker?"),
        [
            T("Zero-copy CSI DMA: Direct nvarguscamerasrc -> NVMM access on 8 GB shared LPDDR5.", "Truy cập DMA CSI zero-copy: Tránh sao chép bộ nhớ kép trên 8 GB RAM dùng chung."),
            T("Ignition boot: Native systemd + jetson_max_perf.sh avoids Docker daemon startup lag.", "Khởi động nhanh: systemd + jetson_max_perf.sh vào thẳng nhận thức khi bật khóa xe."),
        ],
        accent=C_AMBER, body_pt=18, title_pt=18,
    )
    add_bullet_card(
        s18, 6.75, 4.25, 6.08, 2.60,
        T("GitHub Actions CI (.github/workflows/ci.yml)", "Quy trình CI (.github/workflows/ci.yml)"),
        [
            T("Job 1 (Static Integrity): python scripts/audit_adas_rules.py -> Exit 0 (PASS).", "Bước 1 (Kiểm toán tĩnh): scripts/audit_adas_rules.py -> Mã thoát 0 (PASS)."),
            T("Job 2 (Automated Tests): pytest adas_app/tests/ -v -> 29/29 PASSED.", "Bước 2 (Kiểm thử tự động): pytest adas_app/tests/ -v -> 29/29 PASSED."),
        ],
        accent=C_EMERALD, body_pt=18, title_pt=18,
    )
    set_notes(
        s18,
        T(
            "[Time: 50s] Unlike cloud web services scaled behind Docker and measured in HTTP RPS, an in-vehicle ADAS is a hard real-time edge system. "
            "Edge Native packaging via PyInstaller on Windows and JetPack venv + systemd on Jetson Orin Nano guarantees zero-copy MIPI CSI access and deterministic boot. "
            "Every push to main is verified automatically by GitHub Actions running our static integrity auditor and 29 automated pytest cases.",
            "[Thời lượng: 50s] Khác với web AI chạy Docker đo bằng HTTP RPS, ADAS trên xe là hệ thống biên thời gian thực cứng. "
            "Đóng gói Edge Native bằng PyInstaller trên Windows và JetPack venv + systemd trên Jetson bảo đảm truy cập DMA CSI zero-copy và khởi động tức thì. "
            "Mọi commit đều đi qua GitHub Actions CI chạy kiểm toán tĩnh và 29 bài kiểm thử pytest tự động.",
        ),
    )

    # =========================================================================
    # SLIDE 19 — SYSTEM VERIFICATION & 12 ACCEPTANCE GATES
    # =========================================================================
    s19 = mk_slide(
        "PART 4 • VERIFICATION & TESTING", "PHẦN 4 • KIỂM THỬ & NGHIỆM THU",
        "System Verification: 12 Acceptance Gates & Reproducibility",
        "Kiểm chứng Hệ thống: 12 Cổng Nghiệm thu & Tính Tái lập",
        "19 / 24", C_CYAN,
    )
    add_bullet_card(
        s19, 0.5, 1.45, 6.0, 5.40,
        T("12/12 Application Acceptance Gates (PASS)", "12/12 Cổng Nghiệm thu Ứng dụng (ĐẠT)"),
        [
            T("Runtime & Concurrency (AG-01–03): Warmup x10, LatestFrameSlot (max=1), atomic 300 ms YAML.", "Vận hành & Đa luồng (AG-01–03): Warmup x10, LatestFrameSlot, lưu YAML nguyên tử."),
            T("Safety & Tracking (AG-04–05): Clamped ISO bounds; pure-NumPy ByteTrack (0 scipy).", "An toàn & Bám vết (AG-04–05): Khóa biên ISO; ByteTrack thuần NumPy."),
            T("Inference & I/O (AG-06–09): mmap ONNX inspector, audio mute lock, 5-file SHA-256 blackbox, MJPEG :8080.", "Suy luận & I/O (AG-06–09): Kiểm tra ONNX mmap, khóa âm thanh dừng xe, hộp đen SHA-256, MJPEG :8080."),
            T("UI, Replay & CI (AG-10–12): EN/VI switching, 834-frame offscreen video render, 29/29 pytest + audit PASS.", "UI, Replay & CI (AG-10–12): Song ngữ EN/VI, xuất video 834f, 29/29 pytest + audit PASS."),
        ],
        accent=C_EMERALD, body_pt=18, title_pt=19,
    )
    add_bullet_card(
        s19, 6.75, 1.45, 6.08, 2.55,
        T("Cryptographic Provenance (Zero Mock)", "Truy xuất Nguồn gốc Mật mã (Không Giả lập)"),
        [
            T("Model SHA-256: yolov10s (ec10d544...), DA-V2 (9203e538...), UFLDv2 (95661637...).", "Mã băm mô hình: yolov10s (ec10d544...), DA-V2 (9203e538...), UFLDv2 (95661637...)."),
            T("Run Manifest: master_case_4_20261129T073527Z (100% 834 KITTI frames).", "Nhật ký chạy: master_case_4_20261129T073527Z (đủ 100% 834 khung KITTI)."),
        ],
        accent=C_CYAN, body_pt=18, title_pt=18,
    )
    add_bullet_card(
        s19, 6.75, 4.25, 6.08, 2.60,
        T("Transparent Scope Disclosure", "Minh bạch Ranh giới Kiểm chứng"),
        [
            T("Jetson Orin Nano: Package & <2 GB VRAM verified; live in-vehicle board FPS logging is next.", "Jetson Orin Nano: Gói cài & VRAM <2 GB đã xác thực; đo FPS thực địa trên xe là bước tiếp theo."),
            T("Human UAT: 12 technical gates + 29 pytest passed; formal driver SUS/CSAT study is future work.", "UAT người lái: Đạt 12 cổng kỹ thuật & 29 pytest; khảo sát SUS/CSAT cần đường thử khép kín."),
        ],
        accent=C_AMBER, body_pt=18, title_pt=18,
    )
    set_notes(
        s19,
        T(
            "[Time: 45s] System readiness is backed by 12 technical acceptance gates, 29 passing automated tests, and SHA-256 provenance for all three checkpoints and the 834-frame run manifest. "
            "We also transparently disclose two scope boundaries: physical on-road Jetson Orin Nano FPS logging and formal human-driver SUS/CSAT surveys remain scheduled post-defense.",
            "[Thời lượng: 45s] Mức độ hoàn thiện được bảo chứng bởi 12 cổng nghiệm thu kỹ thuật, 29 bài pytest đạt 100% và dấu vân tay SHA-256 cho cả 3 trọng số lẫn bản chạy 834 khung hình. "
            "Nhóm cũng minh bạch hai ranh giới chưa thực hiện trong học kỳ là đo thực địa trên bo mạch Jetson gắn xe thật và khảo sát SUS/CSAT với tài xế.",
        ),
    )

    # =========================================================================
    # SLIDE 20 — PRODUCT DEMO (LIVE / RECORDED 834-FRAME VIDEO)
    # =========================================================================
    s20 = mk_slide(
        "PART 4 • PRODUCT DEMO", "PHẦN 4 • TRÌNH DIỄN SẢN PHẨM",
        "Product Demonstration: Live Application & 834-Frame Replay Video",
        "Trình diễn Sản phẩm: Ứng dụng Trực tiếp & Video 834 Khung hình",
        "20 / 24", C_EMERALD,
    )
    add_image_frame(
        s20, media_dir / "fig_ui_03_source_tab.jpg",
        0.5, 1.45, 7.65, 5.40,
        caption=T("Figure 5.2: adas_app v1.0.0 live telemetry, 6-stage latency budget & full 834-frame KITTI replay.", "Hình 5.2: adas_app v1.0.0 hiển thị độ trễ 6 công đoạn & phát lại 834 khung KITTI."),
        white_bg=False, border_color=C_EMERALD,
    )
    add_bullet_card(
        s20, 8.35, 1.45, 4.48, 5.40,
        T("Demo Scenario (3–4 Min)", "Kịch bản Demo (3–4 Phút)"),
        [
            T("1. Startup: Warmup x10 + auto GPU backend binding.", "1. Khởi động: Warmup x10 & tự nhận backend GPU."),
            T("2. Live HUD: Semantic corridor, 8-row ISO stack, FCW/LDW.", "2. HUD trực tiếp: Hành lang 3D, bảng 8 mục tiêu, FCW/LDW."),
            T("3. Controls: Toggle [EGO]/[OUT], Auto-FOE, F11 Cockpit.", "3. Tương tác: Bật/tắt [EGO]/[OUT], Auto-FOE, Cockpit F11."),
            T("4. Fail-Safe: Pre-rendered 834f Desktop & Cockpit MP4s.", "4. Dự phòng: Sẵn 2 video MP4 834f Desktop & Cockpit."),
        ],
        accent=C_CYAN, body_pt=18, title_pt=19,
    )
    set_notes(
        s20,
        T(
            "[Time: 3–4 min] Switch to live adas_app v1.0.0 or play the pre-rendered 834-frame Desktop and Cockpit MP4 videos from Pipeline_test_v5.4/visualizations/. "
            "Highlight: (1) smooth curve-exit unwind on Sequence 0001 with zero tail-wagging, (2) 0.000 px stationary lock on Sequence 0002, "
            "(3) clean [EGO] vs [OUT] target separation in the 8-row stack, and (4) instant F11 Cockpit Mode transition.",
            "[Thời lượng: 3–4 phút] Mở trực tiếp adas_app v1.0.0 hoặc trình chiếu 2 video MP4 834 khung (Desktop & Cockpit) đã kết xuất sẵn từ Pipeline_test_v5.4. "
            "Chỉ rõ cho Hội đồng thấy: thoát cua mượt trên Seq 0001 không vẫy đuôi, khóa tĩnh 0.000 px ở Seq 0002, tách rõ [EGO] vs [OUT] ở bảng 8 dòng và chế độ Cockpit F11.",
        ),
    )

    # =========================================================================
    # SLIDE 21 — PRACTICAL VALUE & COMMERCIALIZATION POTENTIAL
    # =========================================================================
    s21 = mk_slide(
        "PART 5 • PRACTICAL IMPACT", "PHẦN 5 • GIÁ TRỊ THỰC TIỄN & ỨNG DỤNG",
        "Practical Value, Cost Structure & Deployment Potential",
        "Giá trị Thực tiễn, Cấu trúc Chi phí & Tiềm năng Ứng dụng",
        "21 / 24", C_AMBER,
    )
    add_styled_table(
        s21, 0.5, 1.45, 12.33, 2.55,
        headers=[
            T("Deployment Tier", "Phân khúc Triển khai"),
            T("Hardware Footprint", "Cấu hình Phần cứng"),
            T("Sensor Requirement", "Yêu cầu Cảm biến"),
            T("Target Use Case", "Ứng dụng Mục tiêu"),
        ],
        rows=[
            [T("Commercial OEM ADAS", "ADAS Hãng xe OEM"), "SoC + LiDAR + Radar", T("Multi-sensor fused", "Đa cảm biến hợp nhất"), T("Mid/high-end new vehicles", "Xe mới phân khúc trung/cao")],
            [T("Proposed Edge Kit", "Bộ Biên Đề xuất (Jetson)"), "Jetson Orin Nano 8 GB", T("1x Monocular RGB Camera", "1x Camera RGB Đơn mục"), T("Aftermarket retrofit & fleets", "Lắp hậu mãi & đội xe vận tải")],
            [T("Consumer PC / Lab", "Laptop / Phòng Lab"), "Windows x64 (iGPU/RTX)", T("Standard USB Dashcam", "Camera hành trình USB"), T("Research, QA replay & training", "Nghiên cứu, kiểm định & đào tạo")],
        ],
        col_widths=[2.7, 2.8, 2.9, 3.93],
        highlight_rows=[1],
        font_pt=16,
    )
    add_bullet_card(
        s21, 0.5, 4.25, 12.33, 2.60,
        T("Key Practical Advantages for Emerging Markets", "Lợi thế Thực tiễn tại Thị trường Đang phát triển"),
        [
            T("Low hardware barrier: Single RGB camera + Jetson Orin Nano (~249–499 USD) avoids LiDAR/radar BOM.", "Chi phí tiếp cận thấp: 1 camera RGB + Jetson Orin Nano (~249–499 USD) không cần LiDAR/radar."),
            T("Rapid vehicle adaptation: YAML Active Driving ROI Band + online Auto-FOE adapts across sedans, SUVs, and trucks without retraining.", "Thích nghi nhanh nhiều loại xe: Cấu hình YAML ROI + Auto-FOE thích ứng sedan/SUV/xe tải không cần train lại."),
            T("Forensic accountability: Local 5-file blackbox with SHA-256 checksums supports fleet safety auditing with zero cloud privacy leakage.", "Truy xuất hộp đen cục bộ: Lưu 5 tệp có băm SHA-256 hỗ trợ kiểm toán an toàn đội xe, không rò rỉ dữ liệu lên cloud."),
        ],
        accent=C_EMERALD, body_pt=18, title_pt=18,
    )
    set_notes(
        s21,
        T(
            "[Time: 40s] Beyond academic metrics, removing LiDAR and radar enables affordable aftermarket safety retrofits for existing passenger cars and commercial fleets. "
            "With YAML ROI profiles and online Auto-FOE calibration, the same binary adapts across different windshield heights without retraining weights, while local SHA-256 blackbox logging preserves driver privacy.",
            "[Thời lượng: 40s] Về mặt thực tiễn, loại bỏ LiDAR và radar mở ra khả năng trang bị hậu mãi chi phí hợp lý cho xe phổ thông và đội xe vận tải. "
            "Cấu hình YAML ROI kết hợp Auto-FOE giúp phần mềm thích nghi nhanh nhiều loại xe mà không phải huấn luyện lại, đồng thời lưu hộp đen cục bộ bảo toàn quyền riêng tư.",
        ),
    )

    # =========================================================================
    # SLIDE 22 — SUMMARY OF ACHIEVEMENTS VS. OBJECTIVES
    # =========================================================================
    s22 = mk_slide(
        "PART 5 • CONCLUSION", "PHẦN 5 • TỔNG KẾT MỤC TIÊU",
        "Summary of Findings: Objectives vs. Measured Results",
        "Tổng kết Kết quả: Đối chiếu Mục tiêu với Số liệu Thực đo",
        "22 / 24", C_EMERALD,
    )
    add_styled_table(
        s22, 0.5, 1.50, 12.33, 5.20,
        headers=[
            T("RQ", "RQ"),
            T("Target Criterion", "Tiêu chí Mục tiêu"),
            T("Measured Result (Verified)", "Kết quả Thực đo (Đã Xác thực)"),
            T("Outcome", "Đánh giá"),
        ],
        rows=[
            ["RQ1", T("<= 35.0 ms, >= 30 FPS, < 2.0 GB VRAM", "<= 35.0 ms, >= 30 FPS, < 2.0 GB VRAM"), T("27.24 ms (36.71 FPS), P95 32.92 ms, 1.70 GB (T4)", "27.24 ms (36.71 FPS), P95 32.92 ms, 1.70 GB (T4)"), "ACHIEVED"],
            ["RQ2", T("MAE_Z <= 1.0 m, ISO 15623 TTC <= 0.1 s", "MAE_Z <= 1.0 m, TTC ISO 15623 <= 0.1 s"), T("MAE_Z = 0.671 m (AbsRel 2.35%), MAE_TTC = 0.05 s", "MAE_Z = 0.671 m (AbsRel 2.35%), MAE_TTC = 0.05 s"), "ACHIEVED"],
            ["RQ3", T("Zero stationary drift, exit lag, VRU draw-over", "0 trôi tĩnh, 0 trễ thoát cua, 0 vẽ đè VRU"), T("11/11 ALL_PASS: 0.000 px, 0 lag, 0 VRU, 97.1% FS", "11/11 ALL_PASS: 0.000 px, 0 lag, 0 VRU, 97.1% FS"), "ACHIEVED"],
            ["RQ4", T("Depth MAE <= 0.04 m, 0 NaN, Edge Package", "Depth MAE <= 0.04 m, 0 NaN, Đóng gói Biên"), T("MAE 0.0217 m, 0 NaN; 3-target app, 29/29 pytest", "MAE 0.0217 m, 0 NaN; 3 gói phát hành, 29/29 pytest"), "ACHIEVED"],
        ],
        col_widths=[0.95, 4.15, 5.53, 1.70],
        highlight_rows=[0, 1, 2, 3],
        font_pt=16,
    )
    set_notes(
        s22,
        T(
            "[Time: 40s] Reviewing our four research questions against empirical evidence, every quantitative engineering target was met on real hardware across 100% of the 834-frame KITTI benchmark, "
            "backed by reproducible scripts, SHA-256 manifests, and passing continuous integration.",
            "[Thời lượng: 40s] Đối chiếu lại toàn bộ 4 câu hỏi nghiên cứu ban đầu, mọi chỉ tiêu kỹ thuật đều đã đạt và vượt ngưỡng trên dữ liệu thật 100% 834 khung hình KITTI, "
            "có đủ mã nguồn tái lập, bằng chứng băm SHA-256 và quy trình CI đạt chuẩn.",
        ),
    )

    # =========================================================================
    # SLIDE 23 — HONEST LIMITATIONS & FUTURE ROADMAP
    # =========================================================================
    s23 = mk_slide(
        "PART 5 • LIMITATIONS & FUTURE WORK", "PHẦN 5 • HẠN CHẾ & HƯỚNG PHÁT TRIỂN",
        "Acknowledged Limitations & Future Research Roadmap",
        "Nhìn nhận Thẳng thắn các Hạn chế & Lộ trình Phát triển Tiếp theo",
        "23 / 24", C_AMBER,
    )
    add_bullet_card(
        s23, 0.5, 1.45, 5.95, 5.40,
        T("Current Technical Limitations", "4 Hạn chế Kỹ thuật Hiện tại"),
        [
            T("1. Physical Jetson Field Logs: End-to-end 36.71 FPS is measured on Tesla T4; live in-vehicle Jetson Orin Nano FPS/thermal logging is pending.", "1. Đo thực địa Jetson Orin Nano: Tốc độ 36.71 FPS hiện đo trên Tesla T4; đo thực địa trên bo mạch Jetson gắn xe chưa thực hiện."),
            T("2. Adverse Weather & Nighttime: Primary validation covers daytime KITTI/BDD100K; heavy rain, fog, and intense headlight glare remain challenging.", "2. Thời tiết xấu & Ban đêm: Đánh giá chính tập trung điều kiện ban ngày; mưa lớn, sương mù và chói đèn pha vẫn là thách thức."),
            T("3. Advisory Level-0 Only: Visual/audio warnings only; no CAN-bus actuation (AEB/LKA).", "3. Chỉ dừng ở Cảnh báo Level 0: Chỉ phát cảnh báo hình/tiếng, chưa can thiệp điều khiển phanh/lái CAN-bus."),
            T("4. Formal Human Driver UAT: Technical acceptance gates pass, but structured SUS/CSAT driver trials are deferred.", "4. Khảo sát UAT người lái: Đã qua 12 cổng kỹ thuật nhưng chưa làm khảo sát SUS/CSAT trên tài xế thực."),
        ],
        accent=C_ROSE, body_pt=18, title_pt=19,
    )
    add_bullet_card(
        s23, 6.70, 1.45, 6.13, 5.40,
        T("Four-Step Future Roadmap", "Lộ trình Nâng cấp 4 Bước"),
        [
            T("Step 1 (Field Benchmarking): Deploy jetson-bundle on physical Jetson Orin Nano with MIPI CSI-2 camera to log road FPS & thermals.", "Bước 1 (Đo thực địa Jetson): Triển khai jetson-bundle lên bo mạch thật kèm camera MIPI CSI-2 đo FPS & nhiệt độ."),
            T("Step 2 (Domain Adaptation): Fine-tune on nighttime, rain, and high-density Southeast Asian motorcycle traffic datasets.", "Bước 2 (Thích nghi miền): Tinh chỉnh thêm dữ liệu ban đêm, mưa lớn và giao thông xe máy mật độ cao tại Việt Nam."),
            T("Step 3 (INT8 Quantization): Apply TensorRT INT8 PTQ/QAT to push Jetson Orin Nano beyond 45 FPS while keeping Depth MAE <= 0.04 m.", "Bước 3 (Lượng tử hóa INT8): Áp dụng TensorRT INT8 nhằm đẩy Jetson Orin Nano vượt 45 FPS vẫn giữ Depth MAE <= 0.04 m."),
            T("Step 4 (Closed-Track UAT): Conduct licensed-driver SUS/CSAT usability testing to optimize alert ergonomics.", "Bước 4 (Khảo sát UAT): Tiến hành thử nghiệm SUS/CSAT với tài xế trên đường thử khép kín."),
        ],
        accent=C_CYAN, body_pt=18, title_pt=19,
    )
    set_notes(
        s23,
        T(
            "[Time: 45s] We explicitly acknowledge four current limitations: live in-vehicle Jetson Orin Nano telemetry has not yet been recorded, "
            "adverse weather and dense Vietnamese motorcycle traffic require domain adaptation, actuation is strictly out of Level-0 advisory scope, and formal human-driver SUS/CSAT surveys remain future work. "
            "Our four-step roadmap directly targets each limitation, including TensorRT INT8 quantization.",
            "[Thời lượng: 45s] Nhóm nhìn nhận thẳng thắn 4 hạn chế hiện hữu: chưa có log đo thực địa trên bo mạch Jetson gắn xe thật, "
            "cần mở rộng thích nghi miền thời tiết xấu/ban đêm và giao thông xe máy Việt Nam, hệ thống dừng ở mức cảnh báo Level 0, và chưa khảo sát SUS/CSAT trên tài xế. "
            "Lộ trình 4 bước bên phải giải quyết trực tiếp từng điểm này.",
        ),
    )

    # =========================================================================
    # SLIDE 24 — THANK YOU & Q&A
    # =========================================================================
    s24 = add_blank_slide(prs)
    add_rect(s24, 0, 0, 13.333, 0.10, C_EMERALD, rounded=False)
    add_rect(s24, 0, 7.40, 13.333, 0.10, C_EMERALD, rounded=False)

    add_textbox(
        s24, 0.8, 1.45, 11.73, 1.0,
        T("THANK YOU FOR YOUR ATTENTION", "TRÂN TRỌNG CẢM ƠN HỘI ĐỒNG"),
        font_pt=38, color=C_WHITE, bold=True, align=PP_ALIGN.CENTER,
    )
    add_textbox(
        s24, 0.8, 2.45, 11.73, 0.65,
        T("We welcome your questions and feedback (Q&A)", "Nhóm sẵn sàng tiếp nhận câu hỏi và góp ý phản biện (Q&A)"),
        font_pt=22, color=C_CYAN, bold=True, align=PP_ALIGN.CENTER,
    )
    add_rect(s24, 2.2, 3.45, 8.93, 2.70, C_CARD, border_color=C_BORDER, border_pt=1.4, rounded=True)
    add_textbox(
        s24, 2.5, 3.70, 8.33, 2.20,
        T(
            "Deliverables Ready for Inspection:\n"
            "• Thesis Documentation (58 pages EN + 59 pages VN, DOCX & PDF)\n"
            "• Source Repository (/KLTN-ADAS) with CI (29/29 pytest + audit PASS)\n"
            "• adas_app v1.0.0 Release Bundles (win-dml, win-rtx, jetson-bundle)\n"
            "• Pre-rendered 834-Frame Desktop & Cockpit Demo Videos (Pipeline_test_v5.4)",
            "Hồ sơ Bàn giao Sẵn sàng Kiểm chứng:\n"
            "• Quyển Báo cáo KLTN (58 trang EN + 59 trang VN, DOCX & PDF)\n"
            "• Kho mã nguồn (/KLTN-ADAS) có CI (29/29 pytest + kiểm toán PASS)\n"
            "• Gói phát hành adas_app v1.0.0 (win-dml, win-rtx, jetson-bundle)\n"
            "• Video Demo 834 khung hình Desktop & Cockpit (Pipeline_test_v5.4)",
        ),
        font_pt=18, color=C_TEXT, align=PP_ALIGN.LEFT,
    )
    set_notes(
        s24,
        T(
            "[Time: 20s] Thank you to the Defense Committee and our supervisors for your time and constructive guidance. "
            "All documentation, release bundles, CI logs, and 834-frame demo videos are ready for inspection. We now welcome your questions. "
            "(Note: Backup Slides S1–S3 follow immediately for technical Q&A.)",
            "[Thời lượng: 20s] Xin trân trọng cảm ơn Quý Hội đồng và các Thầy hướng dẫn đã lắng nghe. "
            "Toàn bộ báo cáo, mã nguồn, gói phát hành và video demo 834 khung hình đã sẵn sàng để kiểm chứng. Nhóm xin phép bước vào phần hỏi đáp Q&A. "
            "(Ghi chú: 3 slide Backup S1–S3 nằm ngay phía sau để trả lời câu hỏi sâu.)",
        ),
    )

    # =========================================================================
    # BACKUP SLIDE S1 — EDGE NATIVE VS DOCKER / LOCUST RPS
    # =========================================================================
    b1 = mk_slide(
        "BACKUP Q&A • S1", "PHỤ LỤC PHẢN BIỆN • S1",
        "Q&A Backup: Edge Native Packaging vs. Docker / Web RPS",
        "Phụ lục Q&A: Vì sao chọn Edge Native thay vì Docker / Locust RPS?",
        "BACKUP S1", C_AMBER,
    )
    add_styled_table(
        b1, 0.5, 1.50, 12.33, 4.95,
        headers=[
            T("Dimension", "Khía cạnh"),
            T("Cloud Web / RAG (Docker)", "Web AI / RAG (Docker)"),
            T("In-Vehicle Edge ADAS (Proposed)", "ADAS Biên Trên xe (Đề xuất)"),
        ],
        rows=[
            [T("Primary Metric", "Chỉ số cốt lõi"), "HTTP RPS (Locust), Concurrent Users", T("Per-Frame P95 <= 35 ms, >= 30 FPS, VRAM", "Độ trễ khung P95 <= 35 ms, >= 30 FPS, VRAM")],
            [T("Camera / DMA", "Truy cập Camera"), "REST / WebSocket JSON upload", T("Zero-copy MIPI CSI-2 (nvargus -> NVMM)", "MIPI CSI-2 Zero-copy (nvargus -> NVMM)")],
            [T("Memory Ceiling", "Trần bộ nhớ"), "Cloud RAM / Scalable pods", T("8 GB unified LPDDR5 (Jetson Orin Nano)", "8 GB LPDDR5 dùng chung (Jetson Orin Nano)")],
            [T("Cold-Start Boot", "Khởi động nguội"), "Docker daemon + container pull", T("Native systemd + jetson_max_perf.sh", "systemd gốc + jetson_max_perf.sh")],
            [T("End-User Install", "Cài đặt người dùng"), "docker-compose up on server", T("PyInstaller --onedir + Desktop .lnk", "PyInstaller --onedir + lối tắt Desktop")],
        ],
        col_widths=[2.4, 4.4, 5.53],
        highlight_rows=[0, 1, 2],
        font_pt=16,
    )
    set_notes(
        b1,
        T(
            "[Q&A Backup S1] Use this slide if the Council asks why there is no docker-compose or Locust RPS load test. "
            "An in-vehicle ADAS processes a single deterministic 30–60 Hz camera stream under hard real-time latency (P95 <= 35 ms) rather than multi-user HTTP traffic; "
            "our equivalent stress test is the 100% 834-frame continuous replay plus 11 kinodynamic gates and TTL=3.0 s bounded memory.",
            "[Phụ lục Q&A S1] Dùng khi Hội đồng hỏi tại sao không dùng docker-compose hay Locust RPS. "
            "Hệ thống ADAS xử lý một luồng camera 30–60 Hz thời gian thực cứng thay vì truy cập HTTP nhiều người dùng; "
            "kiểm thử tải tương đương là chạy liên tục 100% 834 khung hình, 11 cổng động học và cơ chế giải phóng bộ nhớ TTL = 3.0 s.",
        ),
    )

    # =========================================================================
    # BACKUP SLIDE S2 — MODEL SELECTION TRADE-OFFS
    # =========================================================================
    b2 = mk_slide(
        "BACKUP Q&A • S2", "PHỤ LỤC PHẢN BIỆN • S2",
        "Q&A Backup: Why Decoupled Models Instead of YOLOPv2 / UniDepth?",
        "Phụ lục Q&A: Vì sao Tách rời thay vì dùng YOLOPv2 hay UniDepth?",
        "BACKUP S2", C_PURPLE,
    )
    add_styled_table(
        b2, 0.5, 1.50, 12.33, 4.95,
        headers=[
            T("Alternative Considered", "Phương án So sánh"),
            T("Measured / Published Bottleneck", "Nút thắt Đo lường / Công bố"),
            T("Selected Solution & Measured Gain", "Giải pháp Chọn & Lợi ích Thực đo"),
        ],
        rows=[
            ["YOLOP / YOLOPv2", T("No metric depth; cannot compute ISO FCW TTC.", "Không có độ sâu mét; không tính được TTC."), T("Decoupled + DA-V2 -> MAE_Z 0.671 m, 36.71 FPS", "Tách rời + DA-V2 -> MAE_Z 0.671 m, 36.71 FPS")],
            ["UniDepth / Metric3D v2", T("2.8–3.5 GB VRAM & 45–55 ms alone (>35 ms budget).", "2.8–3.5 GB VRAM & 45–55 ms riêng lẻ (>35 ms)."), T("DA-V2 ViT-S -> 86.9 MB VRAM, 6.79 ms ORT-CUDA", "DA-V2 ViT-S -> 86.9 MB VRAM, 6.79 ms ORT-CUDA")],
            ["YOLOv8s / YOLO11s", T("NMS latency jitter; 11.2M params / 82–110 ID_Sw.", "Độ trễ NMS dao động; 11.2M tham số / 82–110 ID_Sw."), T("YOLOv10s -> NMS-free, 7.2M (-35.7%), 73 ID_Sw", "YOLOv10s -> Không NMS, 7.2M (-35.7%), 73 ID_Sw")],
            ["BoT-SORT (ReID)", T("Heavy appearance ReID CNN slows edge tracking.", "Mạng ReID ngoại hình nặng làm chậm bám vết."), T("StandaloneByteTracker -> 1.25 ms pure NumPy", "StandaloneByteTracker -> 1.25 ms thuần NumPy")],
        ],
        col_widths=[2.6, 4.8, 4.93],
        highlight_rows=[0, 1],
        font_pt=16,
    )
    set_notes(
        b2,
        T(
            "[Q&A Backup S2] Use this table when asked why specific backbones were chosen over alternatives like YOLOPv2, UniDepth, YOLOv8s, or BoT-SORT.",
            "[Phụ lục Q&A S2] Dùng bảng này khi Hội đồng hỏi sâu về cơ sở định lượng khi chọn bộ 3 mô hình lõi thay cho YOLOPv2, UniDepth, YOLOv8s hay BoT-SORT.",
        ),
    )

    # =========================================================================
    # BACKUP SLIDE S3 — TRAINING CURVES & CONFUSION MATRIX (BDD100K)
    # =========================================================================
    b3 = mk_slide(
        "BACKUP Q&A • S3", "PHỤ LỤC PHẢN BIỆN • S3",
        "Q&A Backup: YOLOv10s 100-Epoch Convergence & Confusion Matrix",
        "Phụ lục Q&A: Hội tụ Huấn luyện YOLOv10s 100 Epochs & Ma trận Nhầm lẫn",
        "BACKUP S3", C_CYAN,
    )
    add_image_frame(
        b3, media_dir / "fig_sub1_01_yolov10s_training.png",
        0.5, 1.45, 6.55, 5.40,
        caption=T("Figure 6.1: YOLOv10s 100-epoch training & validation loss/mAP curves (BDD100K).", "Hình 6.1: Đường cong loss/mAP 100 epochs của YOLOv10s (BDD100K)."),
        white_bg=True,
    )
    add_image_frame(
        b3, media_dir / "fig_sub1_03_confusion_matrix.png",
        7.25, 1.45, 5.58, 5.40,
        caption=T("Figure 6.3: Normalized 10-class confusion matrix on BDD100K validation split.", "Hình 6.3: Ma trận nhầm lẫn chuẩn hóa 10 lớp trên tập kiểm định BDD100K."),
        white_bg=True,
    )
    set_notes(
        b3,
        T(
            "[Q&A Backup S3] Provides full 100-epoch convergence evidence and per-class confusion matrix for BDD100K 10-class detection if requested during Q&A.",
            "[Phụ lục Q&A S3] Cung cấp bằng chứng hội tụ đủ 100 epochs và ma trận nhầm lẫn 10 lớp BDD100K khi Hội đồng hỏi sâu về quá trình huấn luyện.",
        ),
    )
