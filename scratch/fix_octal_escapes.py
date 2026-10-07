import sys
import re

sys.stdout.reconfigure(encoding='utf-8')

for p in [r'e:\KLTN-ADAS\reference\adas_review_1_presentation.html', r'e:\KLTN-ADAS\reference\adas_review_1_presentation_en.html']:
    with open(p, 'r', encoding='utf-8') as f:
        c = f.read()
    
    # Replace all backslashes immediately followed by a digit like \0, \1, \2 ...
    # except when it's part of valid math or nothing, actually in JS template string \ followed by digit is octal escape!
    # Let's see what \digit sequences exist:
    digits = re.findall(r'\\(\d+)', c)
    print(p, "digit sequences after backslash:", set(digits))
    
    # We should replace \<digit> with <digit> (removing the unintended backslash)
    c = re.sub(r'\\(\d)', r'\1', c)
    
    with open(p, 'w', encoding='utf-8') as f:
        f.write(c)
    print("Fixed backslash before digits in:", p)
