import pdfplumber
import json

def test_tables():
    with pdfplumber.open("pdf/peraturan BKN NO. 6 Tahun 2021.pdf") as pdf:
        page = pdf.pages[12] # Page 13
        tables = page.extract_tables()
        print("TABLES FOUND:", len(tables))
        for table in tables:
            print(json.dumps(table, indent=2))

if __name__ == "__main__":
    test_tables()
