import sys
import re

sys.stdout.reconfigure(encoding='utf-8')

def verify():
    # 1. Check presentation files
    for p in [r'e:\KLTN-ADAS\reference\adas_review_1_presentation.html', r'e:\KLTN-ADAS\reference\adas_review_1_presentation_en.html']:
        with open(p, 'r', encoding='utf-8') as f:
            content = f.read()

        # Check Stereo Geometry link
        assert 'Stereo Geometry</strong> <a href="https://www.nature.com/articles/293133a0"' in content, f"Stereo Geometry link missing in {p}"
        # Check Stereo Matching link
        assert 'Stereo Matching</strong> <a href="https://doi.org/10.1109/TPAMI.2007.1166"' in content, f"Stereo Matching link missing in {p}"
        # Check that table row has Stereo Matching with paper link
        assert 'Stereo Matching</strong> <a href="https://doi.org/10.1109/TPAMI.2007.1166"' in content, f"Stereo Matching link missing in {p}"
        
        # Check LaTeX escaping in notes (should not contain unescaped \text, \frac, \mathcal in templates)
        pos = content.find('speakerNotes = {')
        end = content.find('};', pos)
        notes = content[pos:end]
        
        # In the string in JS, any math like \text must have been double backslashed in file, which reads as \\text
        bad_math = re.findall(r'\$[^\$]*?(?<!\\)\\(?:text|frac|mathcal|beta|approx|le|ge|cdot|alpha)[^\$]*?\$', notes)
        if bad_math:
            print(f"WARNING: Potential unescaped math in {p}:", bad_math[:5])
        else:
            print(f"PASS: Math escaping in {p} is clean!")

    # 2. Check baseline verification
    with open(r'e:\KLTN-ADAS\reference\adas_baseline_verification.html', 'r', encoding='utf-8') as f:
        bv = f.read()
    
    expected_models = [
        'UFLDv2 (ResNet-18)', 'CLRNet (DLA-34)', 'LaneATT (ResNet-18)', 'RESA (ResNet-18)', 'SCNN (Spatial CNN)', 'Canny-Hough',
        'YOLOv10s (+ ByteTrack)', 'YOLOv8s', 'YOLOv10n', 'YOLO11s',
        'Depth Anything V2 (ViT-S Metric)', 'Metric3D v2', 'UniDepth', 'Stereo Geometry', 'Stereo Matching (SGBM)'
    ]
    for m in expected_models:
        assert m in bv, f"Model {m} missing in adas_baseline_verification.html"
    print("PASS: All 15 models present in adas_baseline_verification.html!")

if __name__ == '__main__':
    verify()
