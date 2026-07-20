import fitz
import re
from extractor import clean_text

pdf = fitz.open("pdf/Peraturan_Kepala_BSN_Nomor_7_Tahun_2021.pdf")
text = pdf[137].get_text("text")

print("Does it contain 1\\n2\\n3 ?")
print(repr(re.findall(r'\n1\n2\n3\n4\n5\n', text)))

# let's just print the whole text of the page to see if 1, 2, 3 are hiding somewhere
print("--- ALL LINES ---")
lines = text.split('\n')
for i, line in enumerate(lines):
    if line.strip() in ['1', '2', '3', '4', '5']:
        print(f"Line {i}: {repr(line)}")
