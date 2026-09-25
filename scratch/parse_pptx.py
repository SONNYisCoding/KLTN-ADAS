import zipfile, re, sys, os
import xml.etree.ElementTree as ET

sys.stdout.reconfigure(encoding='utf-8')
path = r'e:\KLTN-ADAS\ADAS Thesis Review.pptx'
output_path = r'e:\KLTN-ADAS\scratch\adas_thesis_review_extracted.md'
os.makedirs(os.path.dirname(output_path), exist_ok=True)

out = []

with zipfile.ZipFile(path, 'r') as z:
    slide_files = [n for n in z.namelist() if re.match(r'ppt/slides/slide\d+\.xml', n)]
    slide_files.sort(key=lambda x: int(re.search(r'\d+', x).group()))
    
    for idx, sf in enumerate(slide_files, 1):
        root = ET.fromstring(z.read(sf))
        paragraphs = []
        for p in root.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}p'):
            p_text = ''.join(node.text for node in p.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}t') if node.text)
            if p_text.strip():
                paragraphs.append(p_text.strip())
        
        # Check notes
        notes_text = []
        base_name = os.path.basename(sf)
        rel_file = f'ppt/slides/_rels/{base_name}.rels'
        if rel_file in z.namelist():
            rel_root = ET.fromstring(z.read(rel_file))
            for rel in rel_root:
                target = rel.attrib.get('Target', '')
                if 'notesSlide' in target:
                    target_clean = 'ppt/' + target.replace('../', '')
                    if target_clean in z.namelist():
                        nroot = ET.fromstring(z.read(target_clean))
                        for np in nroot.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}p'):
                            nt = ''.join(node.text for node in np.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}t') if node.text)
                            if nt.strip():
                                notes_text.append(nt.strip())
        
        out.append(f'# SLIDE {idx}\n')
        for p in paragraphs:
            out.append(f'- {p}')
        if notes_text:
            out.append('\n### Speaker Notes:')
            for n in notes_text:
                out.append(f'> {n}')
        out.append('\n---\n')

with open(output_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))

print(f'Successfully extracted {len(slide_files)} slides to {output_path}')
