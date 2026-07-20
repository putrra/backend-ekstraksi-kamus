import fitz

pdf = fitz.open("pdf/Peraturan_Kepala_BSN_Nomor_7_Tahun_2021.pdf")
for page_num in range(16, pdf.page_count):
    text = pdf[page_num].get_text("text")
    if "Pelaksanaan Diseminasi Standar" in text and "Indikator" in text:
        print(f"--- PAGE {page_num+1} ---")
        print(text)
        break
