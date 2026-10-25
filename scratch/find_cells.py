with open('scratch/found_cells.txt', 'w', encoding='utf-8') as out:
    with open('e:/KLTN-ADAS/reference_quan/THIET_KE_NOTEBOOK_TEST_DOC_LAP_VA_REPLAY_QUAN.md', 'r', encoding='utf-8') as f:
        for i, l in enumerate(f, 1):
            if l.startswith('### 4.') or l.startswith('## 4.'):
                out.write(f'{i}: {l.strip()}\n')
            elif 'CELL 6' in l or 'CELL 7' in l:
                out.write(f'{i}: {l.strip()[:80]}\n')
print("Done writing to scratch/found_cells.txt")
