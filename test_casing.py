import re
import fitz
from extractor import clean_text

pdfs = [
    "pdf/Peraturan_Kepala_BSN_Nomor_7_Tahun_2021.pdf",
    "pdf/Peraturan_Menteri_Pendidikan_dan_Kebudayaan_Nomor_12_Tahun_2020.pdf",
    "pdf/Keputusan_Kepala_LAN_Nomor_152_K_1_PDK_01_2022.pdf"
]

for p in pdfs:
    print(f"\n--- Checking {p} ---")
    pdf = fitz.open(p)
    full_text = ""
    for page in pdf:
        full_text += page.get_text("text") + "\n"
    cleaned = clean_text(full_text)
    
    m_nama = re.search(r'Nama\s+Kompetensi', cleaned, re.IGNORECASE)
    m_kode = re.search(r'Kode\s+Kompetensi', cleaned, re.IGNORECASE)
    m_level = re.search(r'Level\s+D[ei]skripsi', cleaned, re.IGNORECASE)
    
    print(f"Nama match: {m_nama.group() if m_nama else None}")
    print(f"Kode match: {m_kode.group() if m_kode else None}")
    print(f"Level match: {m_level.group() if m_level else None}")
    
    if m_nama:
        start = max(0, m_nama.start() - 50)
        end = m_nama.start() + 200
        print(f"Context Nama:\n{cleaned[start:end]}\n---")
    elif m_kode:
        start = max(0, m_kode.start() - 50)
        end = m_kode.start() + 200
        print(f"Context Kode:\n{cleaned[start:end]}\n---")
