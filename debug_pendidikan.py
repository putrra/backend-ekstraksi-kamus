import fitz
import re
from extractor import clean_text

p = "pdf/Peraturan_Menteri_Pendidikan_dan_Kebudayaan_Nomor_12_Tahun_2020.pdf"
pdf = fitz.open(p)
text = ""
for page in pdf:
    text += page.get_text("text") + "\n"
cleaned = clean_text(text)

print(cleaned[-1000:])
