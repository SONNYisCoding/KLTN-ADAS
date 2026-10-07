import sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'e:\KLTN-ADAS\reference\adas_baseline_verification.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos_q = text.find('id="quan-baseline"')
pos_t = text.find('id="triet-baseline"')
pos_k = text.find('id="khang-baseline"')

print("=== FILTER BAR SECTION ===")
print(text[text.find('class="filter-bar"'):pos_q])

print("=== QUAN SECTION (first 1500 chars) ===")
print(text[pos_q:pos_q+1500])

print("=== TRIET SECTION (first 1500 chars) ===")
print(text[pos_t:pos_t+1500])

print("=== KHANG SECTION (first 1500 chars) ===")
print(text[pos_k:pos_k+1500])
