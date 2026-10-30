# generate_25_slides_all.py
import os, re
from build_25_slides import (
    build_merged_slide_07_en, build_merged_slide_07_vn,
    build_merged_slide_16_en, build_merged_slide_16_vn,
    build_merged_slide_21_en, build_merged_slide_21_vn,
    renumber_slide
)

def extract_slides_list(html_path):
    with open(html_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # We find all <section class="slide..." id="slide-X" ...> ... </section>
    pattern = re.compile(r'(<section class="slide[^"]*" id="slide-(\d+)"[\s\S]*?</section>)')
    slides_dict = {}
    for m in pattern.finditer(content):
        s_idx = int(m.group(2))
        slides_dict[s_idx] = m.group(1)
    
    # Also get the head_and_nav (everything up to first section)
    first_sec = content.find('<section class="slide')
    head_and_nav = content[:first_sec]
    
    # Get the footer and scripts (everything after last </section>)
    last_sec_end = content.rfind('</section>') + len('</section>')
    footer_and_scripts = content[last_sec_end:]
    
    return head_and_nav, slides_dict, footer_and_scripts

if __name__ == '__main__':
    h_en, s_en, f_en = extract_slides_list('reference/adas_review_2_presentation_en_28slides_backup.html')
    h_vn, s_vn, f_vn = extract_slides_list('reference/adas_review_2_presentation_28slides_backup.html')

    print('EN slides found:', len(s_en), sorted(s_en.keys()))
    print('VN slides found:', len(s_vn), sorted(s_vn.keys()))
