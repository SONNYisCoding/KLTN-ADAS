# Walkthrough: ADAS Pipeline Signal Flow & Decoupled Risk Engine Architecture Documentation

## Completed Actions
We have completely rewritten and upgraded [`BAO_CAO_PHAN_TICH_CHUYEN_SAU_LUONG_TIN_HIEU_ADAS_PIPELINE.md`](file:///e:/KLTN-ADAS/reference/BAO_CAO_PHAN_TICH_CHUYEN_SAU_LUONG_TIN_HIEU_ADAS_PIPELINE.md) into a comprehensive, highly engaging technical monograph (chuyên luận kỹ thuật) containing all rich discussions, real-world driving scenarios, mathematical proofs, and layout harmonization journey:

1. **Rich Scenarios & Engineering Metaphors Added**:
   - **The Empty Highway Paradox (Nghịch lý Đêm vắng trên cao tốc lúc 2h sáng)**: Explaining why LDW must connect directly via an overhead highway from `Lane Slicing` without being blocked by obstacle dependencies ($N_{bbox} = 0$).
   - **The Phantom Braking Threat (Bóng ma Phanh oan trên cao tốc nhiều làn)**: Illustrating the oil tanker scenario in the adjacent lane ($Z = 6\text{m}$, $\text{TTC} = 0.54\text{s}$), demonstrating why `In-Path Vehicle Filter` is the critical safety shield preventing disastrous pile-up crashes.
   - **The Dual-Piece Fusion Metaphor (Hai Mảnh ghép tại Thẩm phán FCW Engine)**: Detailing how `in_ego_path` (spatial corridor gating) and $(Track\_ID, Z, TTC)$ (temporal distance dynamics) converge to enforce ISO 15623 warning classification.

2. **Head-to-Head Comparison Matrix**:
   - Rigorous comparison table between `LDW (ISO 17361)` and `FCW (ISO 15623)` covering monitored entity (Ego-vehicle vs Target obstacle), AI dependencies, latency requirements, and fallback behaviors.

3. **100% Verified Codebase Traceability**:
   - Mapped all 8 functional blocks directly to active files, classes, and line numbers in `Phân chia/Triết/src/adas_baselines/`.
