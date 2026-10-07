import sys
import re

sys.stdout.reconfigure(encoding='utf-8')

for path in [
    r'e:\KLTN-ADAS\reference\BAO_CAO_DATASET_THIEU_3_NHAN_BDD100K.md',
    r'e:\KLTN-ADAS\reference\BAO_CAO_NGAN_GON_SU_CO_THIEU_3_NHAN_BDD100K.md'
]:
    print('=== File:', path)
    try:
        with open(path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        for idx, line in enumerate(lines, 1):
            if '$' in line:
                # print any line with $
                print(f"L{idx}: {line.strip()}")
    except Exception as e:
        print('Error:', e)
