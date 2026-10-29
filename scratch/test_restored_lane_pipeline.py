import numpy as np
import cv2

# Verify formulas and dimensions
W_ORIG, H_ORIG = 1242, 375
FU_CAM, FV_CAM = 721.5377, 721.5377
CU_CAM, CV_CAM = 609.5593, 172.8540
H_CAM = 1.65
CV_EFFECTIVE = CV_CAM
Y_TOP_CUTOFF_PX = 215.0
CANONICAL_ROW_ANCHORS_Y = np.linspace(0.42, 1.0, 72)
GROUND_ROW_INDICES = [i for i, y in enumerate(CANONICAL_ROW_ANCHORS_Y) if y * H_ORIG >= (Y_TOP_CUTOFF_PX - 1.0)]
GROUND_ROW_ANCHORS_Y = CANONICAL_ROW_ANCHORS_Y[GROUND_ROW_INDICES]

print(f"Verified {len(GROUND_ROW_ANCHORS_Y)} ground anchors.")
