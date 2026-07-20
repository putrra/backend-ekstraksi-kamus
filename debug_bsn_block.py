import re
import fitz
from extractor import clean_text

p = "pdf/Peraturan_Kepala_BSN_Nomor_7_Tahun_2021.pdf"
pdf = fitz.open(p)
text = ""
for page in pdf:
    text += page.get_text("text") + "\n"
cleaned = clean_text(text)

split_regex = r'(?i)(?=Nama\s+Kompetensi\s*(?::|\n))'
blocks = re.split(split_regex, cleaned)

for i, block in enumerate(blocks):
    if not re.search(r'(?i)Kode\s+Kompetensi', block) and not re.search(r'(?i)Nama\s+Kompetensi', block):
        continue
    
    if "Pemenuhan pengakuan internasional Standar Nasional" in block:
        print("FOUND BLOCK:")
        print("========================")
        print(block)
        print("========================")
        m = re.search(r'(?i)Level\s+D[ei]skripsi\s+Indikator Perilaku', block)
        print(f"Match Level Deskripsi Indikator Perilaku: {m}")
        break
