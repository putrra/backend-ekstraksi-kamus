import fitz
import re
from extractor import clean_text

def parse_bsn_competencies(text: str):
    competencies = []
    
    m_nama = re.search(r'Nama\s+Kompetensi', text, re.IGNORECASE)
    m_kode = re.search(r'Kode\s+Kompetensi', text, re.IGNORECASE)
    
    first_nama = m_nama.start() if m_nama else -1
    first_kode = m_kode.start() if m_kode else -1
    
    if first_kode != -1 and first_kode < first_nama:
        split_regex = r'(?i)(?=Kode\s+Kompetensi\s*(?::|\n))'
    else:
        split_regex = r'(?i)(?=Nama\s+Kompetensi\s*(?::|\n))'
        
    blocks = re.split(split_regex, text)
    
    print(f"Total blocks initially: {len(blocks)}")
    
    for i, block in enumerate(blocks):
        if not re.search(r'(?i)Kode\s+Kompetensi', block) and not re.search(r'(?i)Nama\s+Kompetensi', block):
            continue
            
        if i < len(blocks) - 1:
            next_block = blocks[i+1]
            next_nama_match = re.search(r'(?i)Nama\s+Kompetensi\s*(?::|\n)\s*(.*?)\n\s*(?:Kode\s+Kompetensi|Definisi)', next_block, re.DOTALL)
            if not next_nama_match:
                next_nama_match = re.search(r'(?i)Nama\s+Kompetensi\s*:\s*(.*?)\n', next_block)
            if next_nama_match:
                next_nama = next_nama_match.group(1).replace('\n', ' ').strip()
                words = [re.escape(w) for w in next_nama.split()]
                flexible_nama = r'\s+'.join(words)
                bleed_pattern = re.compile(rf'\s*(?:\d+|[IVX]+)\.\s*{flexible_nama}\s*$', re.IGNORECASE)
                block = bleed_pattern.sub('', block)
                
        comp = {}
        
        # Extract Nama
        nama_match = re.search(r'(?i)Nama\s+Kompetensi\s*(?::|\n)\s*(.*?)\n\s*(?:Kode\s+Kompetensi|Definisi)', block, re.DOTALL)
        if not nama_match:
            nama_match = re.search(r'(?i)Nama\s+Kompetensi\s*:\s*(.*?)\n', block)
        comp['nama'] = nama_match.group(1).replace('\n', ' ').strip() if nama_match else ""
        
        # Extract Kode
        kode_match = re.search(r'(?i)Kode\s+Kompetensi\s*(?::|\n)\s*(.*?)\n\s*(?:Definisi|Nama\s+Kompetensi)', block, re.DOTALL)
        if not kode_match:
            kode_match = re.search(r'(?i)Kode\s+Kompetensi\s*:\s*(.*?)\n', block)
        comp['kode'] = kode_match.group(1).replace('\n', ' ').strip() if kode_match else ""
        
        definisi_match = re.search(r'(?i)Definisi\s*(?::|\n)\s*(.*?)(?=\n\s*(?:Kecakapan\s*)?\n?Level\s+D[ei]skripsi)', block, re.DOTALL)
        if definisi_match:
            definisi = definisi_match.group(1).replace('\n', ' ').strip()
            comp['definisi'] = re.sub(r'\s+', ' ', definisi)
        else:
            comp['definisi'] = ""
            
        levels_text_match = re.search(r'(?i)Level\s+D[ei]skripsi\s+Indikator\s+(?:Perilaku|Kompetensi)(.*?)$', block, re.DOTALL)
        if levels_text_match:
            levels_text = levels_text_match.group(1)
            levels_text = re.split(r'\nLAMPIRAN\s+[I|V|X]+', levels_text)[0]
            
            level_matches = list(re.finditer(r'\n([1-5])\s+((?:(?!\n[1-5]\s+|\Z).)*)', '\n' + levels_text.strip(), re.DOTALL))
            
            parsed_levels = []
            for j, l_match in enumerate(level_matches):
                level_num = l_match.group(1)
                content = l_match.group(2).strip()
                
                first_indicator_match = re.search(rf'({level_num}\.1\.?\s+.*)', content, re.DOTALL)
                
                if first_indicator_match:
                    deskripsi = content[:first_indicator_match.start()].replace('\n', ' ').strip()
                    indikator_text = first_indicator_match.group(1)
                    
                    indicators = []
                    ind_matches = list(re.finditer(rf'({level_num}\.\d+)\.?\s+((?:(?!{level_num}\.\d+\.?\s+).)*)', indikator_text, re.DOTALL))
                    for im in ind_matches:
                        ind_num = im.group(1)
                        ind_desc = im.group(2).replace('\n', ' ').strip()
                        ind_desc = re.sub(r';\s*dan\s*$', '', ind_desc)
                        ind_desc = re.sub(r';$', '', ind_desc)
                        ind_desc = re.sub(r'\s*(?:\d+|[IVX]+)\.\s+[A-Z\s]+$', '', ind_desc)
                        indicators.append({
                            "nomor": ind_num,
                            "deskripsi": ind_desc
                        })
                    
                    parsed_levels.append({
                        "level": level_num,
                        "deskripsi": re.sub(r'\s+', ' ', deskripsi),
                        "indikator": indicators
                    })
            comp['levels'] = parsed_levels
            
        if comp.get('nama') and 'kode' in comp and comp.get('levels') and len(comp['levels']) > 0:
            competencies.append(comp)
        else:
            print(f"FAILED Block {i}: Nama: '{comp.get('nama')}', Kode: '{comp.get('kode')}', Definisi: {bool(comp.get('definisi'))}, Levels: {len(comp.get('levels', []))}")
            if len(comp.get('levels', [])) == 0:
                if levels_text_match:
                    print("  -> levels_text_match was SUCCESS, but failed to parse levels 1-5.")
                    print(f"  -> Content of levels_text:\n{levels_text_match.group(1)[:300]}")
                else:
                    print("  -> levels_text_match was FAILED. Regex for 'Level Deskripsi Indikator...' didn't match.")
                    # Try to find what's there
                    m_ld = re.search(r'(?i)Level\s+D[ei]skripsi', block)
                    if m_ld:
                        print(f"  -> Found 'Level Deskripsi' at {m_ld.start()}. Following text:\n{block[m_ld.end():m_ld.end()+200]}")
                    else:
                        print(f"  -> Couldn't even find 'Level Deskripsi' in block. First 200 chars:\n{block[:200]}")
            print("-" * 40)
            
    return competencies

if __name__ == '__main__':
    pdf = fitz.open("pdf/Peraturan_Kepala_BSN_Nomor_7_Tahun_2021.pdf")
    text = ""
    for page in pdf:
        text += page.get_text("text") + "\n"
    cleaned = clean_text(text)
    res = parse_bsn_competencies(cleaned)
    print(f"Total extracted: {len(res)}")
