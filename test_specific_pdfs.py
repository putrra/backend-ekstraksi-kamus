import json
from extractor import extract_from_pdf, clean_text
import fitz

pdfs = [
    "pdf/Peraturan_Kepala_BSN_Nomor_7_Tahun_2021.pdf",
    "pdf/Peraturan_Menteri_Pendidikan_dan_Kebudayaan_Nomor_12_Tahun_2020.pdf",
    "pdf/Keputusan_Kepala_LAN_Nomor_152_K_1_PDK_01_2022.pdf"
]

for p in pdfs:
    print(f"--- Extracting from {p} ---")
    try:
        res = extract_from_pdf(p)
        print(f"Found {len(res)} competencies.")
        if len(res) == 0:
            print("No competencies found! Printing first 1000 characters of text:")
            pdf = fitz.open(p)
            full_text = ""
            for page in pdf:
                full_text += page.get_text("text") + "\n"
            cleaned = clean_text(full_text)
            print(cleaned[:1000])
            
            # Print specifically where "Nama Kompetensi" or "Kode Kompetensi" are located
            first_nama = cleaned.find("Nama Kompetensi")
            first_kode = cleaned.find("Kode Kompetensi")
            print(f"first_nama: {first_nama}, first_kode: {first_kode}")
            if first_nama != -1:
                print(f"Context around Nama Kompetensi: {cleaned[max(0, first_nama-50):first_nama+150]}")
            if first_kode != -1:
                print(f"Context around Kode Kompetensi: {cleaned[max(0, first_kode-50):first_kode+150]}")
    except Exception as e:
        print(f"Error extracting {p}: {e}")
