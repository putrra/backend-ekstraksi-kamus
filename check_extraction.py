from extractor import parse_competencies, clean_text
import fitz, json

pdf = fitz.open('pdf/Keputusan Menteri No. 333 Full.pdf')
full_text = ''
for page in pdf:
    full_text += page.get_text('text') + '\n'

text = clean_text(full_text)
res = parse_competencies(text)

with open('full_extracted.json', 'w', encoding='utf-8') as f:
    json.dump(res, f, indent=2)

for comp in res:
    lvl_count = len(comp.get('levels', []))
    if lvl_count != 5:
        print(f"{comp.get('kode')} {comp.get('nama')} has {lvl_count} levels")
    else:
        for level in comp['levels']:
            if not level.get('indikator'):
                print(f"Missing indicators in level {level.get('level')} for {comp.get('kode')}")
