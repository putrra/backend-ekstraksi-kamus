import pdfplumber

def extract_sample():
    with pdfplumber.open("pdf/peraturan BKN NO. 6 Tahun 2021.pdf") as pdf:
        text = ""
        for i, page in enumerate(pdf.pages[:15]): # Get first 15 pages
            text += f"--- PAGE {i+1} ---\n"
            text += page.extract_text() or ""
            text += "\n\n"
        
        with open("sample_output.txt", "w", encoding="utf-8") as f:
            f.write(text)

if __name__ == "__main__":
    extract_sample()
