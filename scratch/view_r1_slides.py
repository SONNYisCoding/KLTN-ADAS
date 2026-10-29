import re, os, sys
sys.stdout.reconfigure(encoding='utf-8')

p_vi = os.path.join(r'e:\KLTN-ADAS', 'reference', 'adas_review_1_presentation.html')
with open(p_vi, 'r', encoding='utf-8') as f:
    text = f.read()

for s_num in ['1', '2', '3', '4', '17']:
    m = re.search(r'(<section class="slide[^"]*" id="slide-' + s_num + r'"[^>]*>.*?</section>)', text, re.DOTALL)
    if m:
        html = m.group(1)
        print(f"==================== SLIDE {s_num} (len {len(html)}) ====================")
        print(html[:2000])
        if len(html) > 2000:
            print("... [TRUNCATED] ...")
