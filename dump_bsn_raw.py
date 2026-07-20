import fitz

pdf = fitz.open("pdf/Peraturan_Kepala_BSN_Nomor_7_Tahun_2021.pdf")
text = pdf[137].get_text("text")
print("--- RAW PAGE 138 ---")
print(repr(text))
