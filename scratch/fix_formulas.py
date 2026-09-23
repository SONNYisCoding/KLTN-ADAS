with open(r'e:\KLTN-ADAS\reference\adas_review_1_presentation_en.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix Slide 06
old_s6 = '<li>Optimize 4D Pareto Trade-off ($mAP$, $p95 ext{ Latency}$, $ ext{FPS}$, $ ext{VRAM}$).</li>'
new_s6 = '<li>Optimize 4D Pareto Trade-off ($mAP$, $p95\\text{ Latency}$, $\\text{FPS}$, $\\text{VRAM}$).</li>'
content = content.replace(old_s6, new_s6)

# Fix Slide 09 formulas
content = content.replace('$$ ext{F}_1 = \x0crac{2 \\cdot P \\cdot R}{P + R}$$', '$$\\text{F}_1 = \\frac{2 \\cdot P \\cdot R}{P + R}$$')
content = content.replace('$$ ext{mAP} = \x0crac{1}{N}\\sum_{i=1}^N ext{AP}_i$$', '$$\\text{mAP} = \\frac{1}{N}\\sum_{i=1}^N \\text{AP}_i$$')
content = content.replace('$$ ext{AbsRel} = \x0crac{1}{M}\\sum \x0crac{|Z - Z^*|}{Z^*}$$', '$$\\text{AbsRel} = \\frac{1}{M}\\sum \\frac{|Z - Z^*|}{Z^*}$$')
content = content.replace('$$T_{ ext{total}} = \\sum T_{ ext{stages}}$$', '$$T_{\\text{total}} = \\sum T_{\\text{stages}}$$')

# Also handle without \x0c just in case
content = content.replace('$$ ext{F}_1 = \\frac{2 \\cdot P \\cdot R}{P + R}$$', '$$\\text{F}_1 = \\frac{2 \\cdot P \\cdot R}{P + R}$$')
content = content.replace('$$ ext{mAP} = \\frac{1}{N}\\sum_{i=1}^N ext{AP}_i$$', '$$\\text{mAP} = \\frac{1}{N}\\sum_{i=1}^N \\text{AP}_i$$')
content = content.replace('$$ ext{AbsRel} = \\frac{1}{M}\\sum \\frac{|Z - Z^*|}{Z^*}$$', '$$\\text{AbsRel} = \\frac{1}{M}\\sum \\frac{|Z - Z^*|}{Z^*}$$')

# Fix Slide 11 Contribution 2 & 3
content = content.replace('$p95 ext{ Latency} &lt; 16 ext{ ms}$', '$p95\\text{ Latency} &lt; 16\\text{ ms}$')
content = content.replace('$TTC = \x0crac{Z}{v_z}$', '$TTC = \\frac{Z}{v_z}$')
content = content.replace('$TTC = \\frac{Z}{v_z}$', '$TTC = \\frac{Z}{v_z}$')

with open(r'e:\KLTN-ADAS\reference\adas_review_1_presentation_en.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("SUCCESS: Formulas in Slide 06, Slide 09, Slide 11 fixed!")
