import json
from extractor import extract_from_pdf

pdf_path = "pdf/Peraturan_Kepala_BSN_Nomor_7_Tahun_2021.pdf"
res = extract_from_pdf(pdf_path)

print(f"Total competencies extracted for BSN: {len(res)}")
with open('bsn_extracted.json', 'w', encoding='utf-8') as f:
    json.dump(res, f, indent=2)

for comp in res:
    lvl_count = len(comp.get('levels', []))
    if lvl_count != 5:
        print(f"WARN: {comp.get('kode')} {comp.get('nama')} has {lvl_count} levels")
    else:
        for level in comp['levels']:
            if not level.get('indikator'):
                print(f"ERROR: Missing indicators in level {level.get('level')} for {comp.get('kode')} {comp.get('nama')}")
