import sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'e:\KLTN-ADAS\reference\adas_baseline_verification.html', 'r', encoding='utf-8') as f:
    text = f.read()

# Let's inspect the entire table and filter bar
pos_tbody = text.find('<tbody>')
pos_end_tbody = text.find('</tbody>')
print("--- TABLE BODY LENGTH ---", pos_end_tbody - pos_tbody)

# Find all <tr> tags or model names
import re
rows = re.findall(r'<strong>(.*?)</strong>', text[pos_tbody:pos_end_tbody])
print("Current models in table:", rows)
