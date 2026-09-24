import os
import re

files_to_update = [
    r'e:\KLTN-ADAS\reference\adas_review_1_presentation.html',
    r'e:\KLTN-ADAS\reference\adas_review_1_presentation_en.html',
    r'e:\KLTN-ADAS\reference\NOI_DUNG_SLIDE_REVIEW_1_CAPSTONE_PROJECT.md',
    r'e:\KLTN-ADAS\noi_dung_review_1_2_3.md',
    r'e:\KLTN-ADAS\implementation_plans\implementation_plan_slide_review_capstone_project.md',
    r'e:\KLTN-ADAS\implementation_plans\walkthrough_slide_review_capstone_project.md',
    r'e:\KLTN-ADAS\reference\DOI_CHIEU_DE_TAI_TRUONG_GIAO.md',
    r'e:\KLTN-ADAS\reference\GIA_TRI_THUC_TIEN_CUA_DE_TAI.md',
    r'e:\KLTN-ADAS\Data\README.md',
]

for file_path in files_to_update:
    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        c1 = content.count('FA26AI71')
        c2 = content.count('SE184200')
        
        new_content = content.replace('FA26AI71', 'FA26AI50').replace('SE184200', 'SE194257')
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
            
        print(f"Updated {os.path.basename(file_path)}: replaced {c1} FA26AI71, {c2} SE184200")
