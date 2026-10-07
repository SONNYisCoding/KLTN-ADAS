import sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'e:\KLTN-ADAS\reference\adas_baseline_verification.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos_q = text.find('id="quan-baseline"')
pos_t = text.find('id="triet-baseline"')
print(text[pos_q:pos_t])
