import fitz
import re
from extractor import clean_text

pdf = fitz.open("pdf/Peraturan_Kepala_BSN_Nomor_7_Tahun_2021.pdf")
text = ""
for page in pdf:
    text += page.get_text("text") + "\n"
cleaned = clean_text(text)

split_regex = r'(?i)(?=Nama\s+Kompetensi\s*(?::|\n))'
blocks = re.split(split_regex, cleaned)

for i, block in enumerate(blocks[:15]):
    if not re.search(r'(?i)Kode\s+Kompetensi', block) and not re.search(r'(?i)Nama\s+Kompetensi', block):
        continue
    print(f"BLOCK {i}")
    print(repr(block[:300]))
    print("-" * 50)
