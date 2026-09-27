# Implementation Plan: Documenting ADAS Pipeline Signal Flow & Decoupled Risk Engine Architecture

## Context & Objectives
During the technical architecture review, key analytical questions and design principles of the ADAS Pipeline were analyzed and clarified:
1. Why the signal from `Lane Slicing (UFLDv2)` flows **directly** to `LDW Engine (ISO 17361)` via an overhead highway without going through `In-Path Vehicle Filter`.
2. Why the `In-Path Vehicle Filter` is critical to prevent false-alarm emergency braking (False Positive FCW) on multi-lane roads.
3. How `In-Path Vehicle Filter` (`in_ego_path` flag) and `ByteTrack + ROI Depth` ($Z, v_z, TTC$) converge at `FCW Engine (ISO 15623)`.
4. The exact layout harmonization standards for both Detailed and Compact modes on the interactive diagram (`reference/adas_pipeline_architecture.html`).

## Proposed Deliverables
1. **Reference Technical Document**: `reference/BAO_CAO_PHAN_TICH_CHUYEN_SAU_LUONG_TIN_HIEU_ADAS_PIPELINE.md`
2. **Implementation Plan**: `implementation_plans/implementation_plan_document_adas_pipeline_signal_flow_analysis.md`
3. **Walkthrough Document**: `implementation_plans/walkthrough_document_adas_pipeline_signal_flow_analysis.md`

## Key Analysis Sections
- Section 1: 5-Stage Decoupled Dataflow Paradigm Overview.
- Section 2: Deep Dive into LDW Direct Signal Flow (Ego-Vehicle vs Target, ISO 17361, Empty Road Proof).
- Section 3: Deep Dive into In-Path Vehicle Filter (Multi-lane False Alarm Mitigation, Geometry Logic).
- Section 4: Signal Convergence at FCW Engine (ISO 15623, Dual-Piece Fusion Logic, Mathematical Decision Formula).
- Section 5: Diagram Harmonization Standards for Detailed & Compact Modes.

## Verification
- Verify file creation in `reference/` and `implementation_plans/`.
- Ensure alignment with existing codebase contracts in `Phân chia/Triết/src/adas_baselines/`.
