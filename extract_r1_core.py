import sys
import os

template_path = 'e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html'
with open(template_path, 'r', encoding='utf-8') as f:
    r1_content = f.read()

r1_lines = r1_content.splitlines(keepends=True)

# Find key line boundaries
slide1_idx = None
slide2_idx = None
slide3_idx = None
slide4_idx = None
slide5_idx = None
slide17_idx = None
main_end_idx = None
script_idx = None

for i, l in enumerate(r1_lines):
    if 'id="slide-1"' in l:
        slide1_idx = i
    elif 'id="slide-2"' in l:
        slide2_idx = i
    elif 'id="slide-3"' in l:
        slide3_idx = i
    elif 'id="slide-4"' in l:
        slide4_idx = i
    elif 'id="slide-5"' in l:
        slide5_idx = i
    elif 'id="slide-17"' in l:
        slide17_idx = i
    elif '</main>' in l:
        main_end_idx = i
    elif '<script>' in l and i > main_end_idx:
        script_idx = i

# 1. Head and Navigation
head_and_nav = "".join(r1_lines[:slide1_idx])
head_and_nav = head_and_nav.replace(
    '<div class="slide-counter"><span id="currSlideNum">01</span> / <span id="totalSlideNum">15</span></div>',
    '<div class="slide-counter"><span id="currSlideNum">01</span> / <span id="totalSlideNum">28</span></div>'
).replace(
    '<title>FA26AI50 — Real-Time Vision ADAS: Capstone Project Review 1 (English)</title>',
    '<title>FA26AI50 — Real-Time Vision ADAS: Capstone Project Review 2 (English)</title>'
)

# 2. Extract Verbatim Slides 1, 2, 3, 4
verbatim_slide1 = "".join(r1_lines[slide1_idx:slide2_idx])
verbatim_slide2 = "".join(r1_lines[slide2_idx:slide3_idx])
verbatim_slide3 = "".join(r1_lines[slide3_idx:slide4_idx])
verbatim_slide4 = "".join(r1_lines[slide4_idx:slide5_idx])

# 3. Extract Verbatim Final Slide (Slide 17 in R1 -> Slide 28 in R2)
verbatim_slide_final_raw = "".join(r1_lines[slide17_idx:main_end_idx])
verbatim_slide28 = verbatim_slide_final_raw.replace(
    'id="slide-17" data-slide="17"',
    'id="slide-28" data-slide="28"'
).replace(
    'Slide 17 • Thank You & Q&A',
    'Slide 28 • Thank You & Q&A'
)

# 4. Extract footer and drawers (between </main> and <script>)
footer_and_drawers = "".join(r1_lines[main_end_idx:script_idx])
footer_and_drawers = footer_and_drawers.replace(
    '15 SLIDES - CAPSTONE DEFENSE REVIEW 1',
    '28 SLIDES - CAPSTONE DEFENSE REVIEW 2'
)

print("Template components extracted successfully.")
