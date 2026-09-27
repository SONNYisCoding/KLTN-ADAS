# Implementation Plan: Perfect Vertical Grid Alignment & Clean Corridor Routing for ADAS Pipeline

## Context & Objectives
In the previous review, the user confirmed our analysis:
1. **Critical Bug Fixed**: In the previous attempt, the line from `Lane Slicing` to `LDW Engine` was cutting directly across `In-Path Filter` because `LDW Engine` was vertically lower than `Lane Slicing`, and `In-Path Filter` was in the direct line of sight.
2. **Root Cause**: Flex columns with `justify-content: center` caused mismatched vertical elevations:
   - Col 2 (3 cards) started high at Row 1.
   - Col 3 (2 cards) was centered in Rows 1.5 - 2.5.
   - Col 4 (2 cards) was centered in Rows 1.5 - 2.5.
3. **Typography Flaw**: The font `Orbitron` rendered the letter 'D' in `LDW Engine` as an 'O', reading as `LOW Engine`.

## Technical Solution: 3-Row Synchronized Grid Alignment
1. **Align Row 1**:
   - Col 2 Row 1: `Lane Slicing (UFLDv2 R18)`
   - Col 3 Row 1: **Empty Corridor / Spacer** (100% open airspace)
   - Col 4 Row 1: `LDW Engine (ISO 17361)`
   $\rightarrow$ The signal path from `Lane Slicing` to `LDW Engine` becomes a **pure straight horizontal highway across Row 1**, with zero intersections!
2. **Align Row 2 & 3**:
   - Col 2 Row 2: `Object Detect (YOLOv10s)` $\rightarrow$ Col 3 Row 2: `In-Path Filter`
   - Col 2 Row 3: `Metric Depth (DA-V2 Metric-S)` $\rightarrow$ Col 3 Row 3: `ByteTrack + ROI`
   - Col 4 Row 2 & 3: `FCW Engine (ISO 15623)` (Spans Row 2 & 3, receiving from both Row 2 and Row 3 smoothly)
3. **Multi-Anchor Offset**:
   - Introduce `getAnchor(element, side, offsetYRatio)` with distinct offsets (0.3 and 0.7) so incoming and outgoing lines never bunch together at a single point.
4. **Typography Fix**:
   - Enforce `JetBrains Mono` bold for `LDW Engine` title to ensure letter 'D' is crisp and distinct.

## Verification
- Capture browser screenshots using `browser_subagent`.
- Verify zero block intersections and pristine visual aesthetics.
