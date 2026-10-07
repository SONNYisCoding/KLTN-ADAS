import sys
import re
sys.stdout.reconfigure(encoding='utf-8')

def analyze(filepath):
    print("Analyzing:", filepath)
    with open(filepath, 'r', encoding='utf-8') as f:
        text = f.read()

    pos = text.find('speakerNotes = {')
    if pos == -1:
        print("speakerNotes not found")
        return
    end = text.find('};', pos)
    sn_text = text[pos:end+2]

    matches = re.findall(r'(\d+):\s*`(.*?)`\s*,', sn_text, re.DOTALL)
    print(f"Total entries: {len(matches)}")
    for k, content in matches:
        # find math
        dollars = re.findall(r'\$([^\$]+)\$', content)
        if dollars:
            print(f"Slide {k} has {len(dollars)} formulas:")
            for d in dollars:
                if any(c in d for c in ['\\', 'ext', 'rac', 'eta', 'approx', 'le', 'ge', 'mathcal']):
                    print(f"  ${d}$")

if __name__ == '__main__':
    analyze(r'e:\KLTN-ADAS\reference\adas_review_1_presentation.html')
    analyze(r'e:\KLTN-ADAS\reference\adas_review_1_presentation_en.html')
