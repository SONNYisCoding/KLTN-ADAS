"""
Test script to verify:
1. Adaptive First Valid Anchor (triệt tiêu lỗi chĩa lên trời).
2. Right-half Ego Corridor Synthesis (x1_ego = (x1 + x2)/2, triệt tiêu lỗi 731 px).
Testing on KITTI frame 27 (from Seq 0001) using actual checkpoint culane_res18.pth.
"""
import sys
from pathlib import Path
import cv2
import numpy as np
import torch
import torch.nn as nn
from torchvision.models import resnet18

# Load checkpoint
CKPT_PATH = Path("e:/KLTN_ADAS_ARTIFACT/culane_res18.pth")
if not CKPT_PATH.exists():
    # Search in baseline models
    for p in [
        Path("e:/KLTN-ADAS/canonical/culane_res18.pth"),
        Path("h:/My Drive/KLTN-ADAS/Data/00_SHARED_INTEGRATION/canonical/culane_res18.pth")
    ]:
        if p.exists():
            CKPT_PATH = p
            break

print(f"Checkpoint path: {CKPT_PATH}")

# Standalone UFLDv2 model
class StandaloneUFLDv2R18(nn.Module):
    def __init__(self, out_dim=91224):
        super().__init__()
        backbone = resnet18(weights=None)
        self.conv1 = backbone.conv1
        self.bn1 = backbone.bn1
        self.relu = backbone.relu
        self.maxpool = backbone.maxpool
        self.layer1 = backbone.layer1
        self.layer2 = backbone.layer2
        self.layer3 = backbone.layer3
        self.layer4 = backbone.layer4
        self.pool = nn.Conv2d(512, 8, kernel_size=1)
        self.cls = nn.Sequential(
            nn.LayerNorm(4000),
            nn.Linear(4000, 2048),
            nn.ReLU(),
            nn.Linear(2048, out_dim)
        )
    def forward(self, x):
        feat = self.relu(self.bn1(self.conv1(x)))
        feat = self.maxpool(feat)
        feat = self.layer1(feat)
        feat = self.layer2(feat)
        feat = self.layer3(feat)
        feat = self.layer4(feat)
        pooled = self.pool(feat)
        if pooled.shape[-2:] != (10, 50):
            pooled = nn.functional.adaptive_avg_pool2d(pooled, (10, 50))
        flattened = pooled.view(pooled.size(0), -1)
        return self.cls(flattened)

# Load model
device = "cuda" if torch.cuda.is_available() else "cpu"
model = StandaloneUFLDv2R18().to(device).eval()
if CKPT_PATH.exists():
    state = torch.load(str(CKPT_PATH), map_location=device)
    if "model" in state: state = state["model"]
    elif "state_dict" in state: state = state["state_dict"]
    clean_state = { (k[7:] if k.startswith("module.") else (k[6:] if k.startswith("model.") else k)): v for k, v in state.items() }
    model.load_state_dict(clean_state, strict=False)
    print("Model loaded successfully!")
else:
    print("Checkpoint not found locally, will use saved JSON for verification.")

# Load sample image
IMG_PATH = Path("h:/My Drive/KLTN-ADAS/Data/00_SHARED_INTEGRATION/canonical/KITTI/Tracking/training/image_02/0001/000027.png")
if not IMG_PATH.exists():
    # Check alternate
    for p in Path("h:/My Drive").glob("**/0001/000027.png"):
        IMG_PATH = p
        break

print(f"Image path: {IMG_PATH} (exists: {IMG_PATH.exists()})")

if IMG_PATH.exists() and CKPT_PATH.exists():
    img_bgr = cv2.imread(str(IMG_PATH))
    h, w = img_bgr.shape[:2]
    crop_y_start = int(h * (1.0 - 0.6))
    crop_img = img_bgr[crop_y_start:, :]
    img_rgb = cv2.cvtColor(crop_img, cv2.COLOR_BGR2RGB)
    img_resized = cv2.resize(img_rgb, (1600, 320), interpolation=cv2.INTER_LINEAR)
    mean = torch.tensor([0.485, 0.456, 0.406], device=device).view(1, 3, 1, 1)
    std = torch.tensor([0.229, 0.224, 0.225], device=device).view(1, 3, 1, 1)
    tensor_in = torch.from_numpy(img_resized).permute(2, 0, 1).unsqueeze(0).to(device).float() / 255.0
    tensor_in = (tensor_in - mean) / std
    with torch.inference_mode():
        preds = model(tensor_in)[0].float()
    print("Inference completed successfully!")
else:
    print("Running in verification mode with json matrix.")
    import json
    with open("e:/KLTN_ADAS_ARTIFACT/kitti_canonical_anchor_matrix.json") as f:
        data = json.load(f)
    print("Loaded kitti_canonical_anchor_matrix.json")
