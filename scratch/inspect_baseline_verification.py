import sys
import re

sys.stdout.reconfigure(encoding='utf-8')

with open(r'e:\KLTN-ADAS\reference\adas_baseline_verification.html', 'r', encoding='utf-8') as f:
    text = f.read()

print("File size:", len(text))
# Find filter pills
pills = re.findall(r'class="filter-pill[^"]*"[^>]*>(.*?)</a>', text, re.DOTALL)
print("Filter pills:")
for p in pills:
    print(" -", p.strip())

# Find sections or tables
headers = re.findall(r'<h[23][^>]*>(.*?)</h[23]>', text)
print("\nHeaders:")
for h in headers:
    print(" -", h.strip())

# Find model rows or cards
subsystems = re.findall(r'id="(quan-baseline|triet-baseline|khang-baseline)"', text)
print("\nSubsystems found:", subsystems)
