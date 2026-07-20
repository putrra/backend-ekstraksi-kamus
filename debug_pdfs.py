import fitz
import re
from extractor import clean_text

pdfs = [
    "pdf/Peraturan_Kepala_BSN_Nomor_7_Tahun_2021.pdf",
    "pdf/Peraturan_Menteri_Pendidikan_dan_Kebudayaan_Nomor_12_Tahun_2020.pdf",
    "pdf/Keputusan_Kepala_LAN_Nomor_152_K_1_PDK_01_2022.pdf"
]

for p in pdfs:
    print(f"\n====================\nPDF: {p}\n====================")
    pdf = fitz.open(p)
    text = ""
    for page in pdf:
        text += page.get_text("text") + "\n"
    cleaned = clean_text(text)
    
    # find where the kamus starts, usually around "Level 1" or "Level"
    level_matches = list(re.finditer(r'(?i)Level[\s\n]+d[ei]skripsi', cleaned))
    if level_matches:
        idx = level_matches[0].start()
        start = max(0, idx - 500)
        end = min(len(cleaned), idx + 1000)
        print(f"--- Context around first 'Level Deskripsi' ---\n{cleaned[start:end]}\n----------------------------------------")
    else:
        print("Could not find 'Level Deskripsi'")
        
        # let's try finding just "Level" and "Indikator"
        level_matches = list(re.finditer(r'(?i)Level\s+\d', cleaned))
        if level_matches:
            idx = level_matches[0].start()
            start = max(0, idx - 500)
            end = min(len(cleaned), idx + 1000)
            print(f"--- Context around first 'Level X' ---\n{cleaned[start:end]}\n----------------------------------------")

