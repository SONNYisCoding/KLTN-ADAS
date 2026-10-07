import sys
import re

sys.stdout.reconfigure(encoding='utf-8')

def fix_presentation(filepath):
    print("Processing:", filepath)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Update Stereo Geometry and Stereo Matching in table
    # Replace Stereo Geometry
    content = re.sub(
        r'<td><strong style="color: #cbd5e1;">Stereo Geometry</strong></td>',
        '<td><strong style="color: #cbd5e1;">Stereo Geometry</strong> <a href="https://www.nature.com/articles/293133a0" target="_blank" class="badge-paper-sm" title="Nature 1981">Nature ↗</a></td>',
        content
    )
    # Replace Stereo Matching (SGBM) -> Stereo Matching
    content = re.sub(
        r'<td><strong style="color: #cbd5e1;">Stereo Matching(?: \(SGBM\))?</strong></td>',
        '<td><strong style="color: #cbd5e1;">Stereo Matching</strong> <a href="https://doi.org/10.1109/TPAMI.2007.1166" target="_blank" class="badge-paper-sm" title="IEEE TPAMI 2008">TPAMI ↗</a></td>',
        content
    )

    # 2. Fix LaTeX in Slide 6, 7, 8 speakerNotes
    # Note: Since the string is in a template literal, backslashes must be double backslashes \\
    content = content.replace(r'N_{\text{row}} = 72', r'N_{\\text{row}} = 72')
    content = content.replace(r'C \times 72 \times 101', r'C \\times 72 \\times 101')

    content = content.replace(r'p95 = 15.38\text{ ms}', r'p95 = 15.38\\text{ ms}')
    content = content.replace(r'2.5 \sim 4.0\text{ ms}', r'2.5 \\sim 4.0\\text{ ms}')
    content = content.replace(r'\mathcal{M} = s^\alpha \cdot \text{IoU}^\beta', r'\\mathcal{M} = s^{\\alpha} \\cdot \\text{IoU}^{\\beta}')
    content = content.replace(r'\ge 0.25', r'\\ge 0.25')
    content = content.replace(r'0.1 \le \text{conf} < 0.25', r'0.1 \\le \\text{conf} < 0.25')

    content = content.replace(r'\text{AbsRel} < 0.095', r'\\text{AbsRel} < 0.095')
    content = content.replace(r'&lt; 4.0\text{m}', r'&lt; 4.0\\text{m}')
    content = content.replace(r'< 4.0\text{m}', r'< 4.0\\text{m}')
    content = content.replace(r'TTC = \frac{Z_{\text{obj}}}{v_z}', r'TTC = \\frac{Z_{\\text{obj}}}{v_z}')
    content = content.replace(r'Z_{\text{obj}} = \text{median}(Z[\text{bbox}])', r'Z_{\\text{obj}} = \\text{median}(Z[\\text{bbox}])')
    content = content.replace(r'TTC > 3.0\text{s}', r'TTC > 3.0\\text{s}')
    content = content.replace(r'1.5 < TTC \le 3.0\text{s}', r'1.5 < TTC \\le 3.0\\text{s}')
    content = content.replace(r'TTC \le 1.5\text{s}', r'TTC \\le 1.5\\text{s}')
    content = content.replace(r'\approx 37.0\text{ ms} \implies \sim 30\text{ FPS}', r'\\approx 37.0\\text{ ms} \\implies \\sim 30\\text{ FPS}')
    content = content.replace(r'\ge 30-45\text{ FPS}', r'\\ge 30-45\\text{ FPS}')

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Done:", filepath)

if __name__ == '__main__':
    fix_presentation(r'e:\KLTN-ADAS\reference\adas_review_1_presentation.html')
    fix_presentation(r'e:\KLTN-ADAS\reference\adas_review_1_presentation_en.html')
