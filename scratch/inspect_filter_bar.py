import sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'e:\KLTN-ADAS\reference\adas_baseline_verification.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos_fb = text.find('Quick Filter:')
print(text[pos_fb-100:pos_fb+700])
