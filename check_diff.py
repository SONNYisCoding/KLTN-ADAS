with open('e:/KLTN-ADAS/reference/adas_review_1_presentation_en.html', 'r', encoding='utf-8') as f:
    r1_lines = f.readlines()
with open('e:/KLTN-ADAS/reference/adas_review_2_presentation_en.html', 'r', encoding='utf-8') as f:
    r2_lines = f.readlines()

def get_slide_text(lines, s_num, next_s_num):
    s_start = None
    s_end = None
    for i, l in enumerate(lines):
        if f'id="slide-{s_num}"' in l:
            s_start = i
        elif f'id="slide-{next_s_num}"' in l:
            s_end = i
            break
        elif next_s_num == 'end' and '</main>' in l:
            s_end = i
            break
    return lines[s_start:s_end]

s4_1 = get_slide_text(r1_lines, 4, 5)
s4_2 = get_slide_text(r2_lines, 4, 5)

print('len s4_1:', len(s4_1), 'len s4_2:', len(s4_2))
for i in range(min(len(s4_1), len(s4_2))):
    if s4_1[i] != s4_2[i]:
        print(f'Diff at line {i}:')
        print('R1:', repr(s4_1[i]))
        print('R2:', repr(s4_2[i]))
        break
if len(s4_1) != len(s4_2):
    print('Remaining in longer:')
    if len(s4_1) > len(s4_2):
        print('R1 extra:', s4_1[len(s4_2):])
    else:
        print('R2 extra:', s4_2[len(s4_1):])
