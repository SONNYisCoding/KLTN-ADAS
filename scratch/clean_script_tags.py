import sys
import re

for filepath in [r'e:\KLTN-ADAS\reference\adas_review_1_presentation.html', r'e:\KLTN-ADAS\reference\adas_review_1_presentation_en.html']:
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Find the script section
    def clean_script(match):
        code = match.group(1)
        code = code.replace('&lt; \\', '< ')
        code = code.replace('&lt;\\', '< ')
        code = code.replace('&lt; ', '< ')
        code = code.replace('&lt;', '<')
        code = code.replace('&gt; ', '> ')
        code = code.replace('&gt;', '>')
        code = code.replace('< \\totalSlides', '< totalSlides')
        code = code.replace('< \\', '< ')
        return f"<script>{code}</script>"

    content = re.sub(r'<script>([\s\S]*?)</script>', clean_script, content, flags=re.I)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Cleaned script in:", filepath)
