import re
import json

text = """
Nama Kompetensi 
Penyusunan Kebijakan Bidang kelautan dan Perikanan 
Kode Kompetensi 
A.1 
Definisi 
a. Kemampuan 
mengidentifikasi, 
mengolah dan  merumuskan konsep kebijakan; 
b. Membahas dan menyeleraskan konsep kebijakan 
dengan kebijakan lain; 
 
Level 
Deskripsi 
Indikator Perilaku 
1 
Memahami 
konsep 
dasar, teknik metode, 
1.1 Mampu menjelaskan konsep dasar, teknik 
metode, 
dan perikanan; 
"""

def test_flexible(block):
    comp = {}
    
    # Extract Nama
    # Support "Nama Kompetensi :" and "Nama Kompetensi \n"
    nama_match = re.search(r'Nama Kompetensi\s*(?::|\n)\s*(.*?)\n\s*(?:Kode Kompetensi|Definisi)', block, re.DOTALL)
    if not nama_match:
         nama_match = re.search(r'Nama Kompetensi\s*:\s*(.*?)\n', block)
    comp['nama'] = nama_match.group(1).replace('\n', ' ').strip() if nama_match else ""
    
    # Extract Kode
    kode_match = re.search(r'Kode Kompetensi\s*(?::|\n)\s*(.*?)\n\s*(?:Definisi|Nama Kompetensi)', block, re.DOTALL)
    if not kode_match:
         kode_match = re.search(r'Kode Kompetensi\s*:\s*(.*?)\n', block)
    comp['kode'] = kode_match.group(1).replace('\n', ' ').strip() if kode_match else ""
    
    # Extract Definisi
    definisi_match = re.search(r'Definisi\s*(?::|\n)\s*(.*?)(?=\n\s*(?:Kecakapan\s*)?\n?Level\s+Deskripsi)', block, re.DOTALL)
    if definisi_match:
        definisi = definisi_match.group(1).replace('\n', ' ').strip()
        comp['definisi'] = re.sub(r'\s+', ' ', definisi)
    else:
        comp['definisi'] = ""
        
    return comp

print(json.dumps(test_flexible(text), indent=2))
