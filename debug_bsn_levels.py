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
            
            if level_matches:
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
                            indicators.append({"nomor": ind_num, "deskripsi": ind_desc})
                        parsed_levels.append({"level": level_num, "deskripsi": re.sub(r'\s+', ' ', deskripsi), "indikator": indicators})
            else:
                # Fallback logic for missing level numbers (like in BSN)
                first_indicators = list(re.finditer(r'\n([1-5])\.1\.?\s+', '\n' + levels_text))
                if first_indicators:
                    for j in range(len(first_indicators)):
                        level_num = first_indicators[j].group(1)
                        start_idx = first_indicators[j].start()
                        
                        if j == 0:
                            deskripsi = levels_text[:start_idx].strip()
                        else:
                            prev_start = first_indicators[j-1].start()
                            chunk = levels_text[prev_start:start_idx]
                            prev_level_num = first_indicators[j-1].group(1)
                            inds = list(re.finditer(rf'\n{prev_level_num}\.\d+\.?\s+', '\n' + chunk))
                            if inds:
                                last_ind = inds[-1]
                                last_ind_start = last_ind.start()
                                last_ind_text = chunk[last_ind_start:]
                                split_match = re.search(r'[.;]\s*\n', last_ind_text)
                                if split_match:
                                    deskripsi = last_ind_text[split_match.end():].strip()
                                else:
                                    parts = last_ind_text.split('\n', 1)
                                    deskripsi = parts[1].strip() if len(parts) > 1 else ""
                            else:
                                deskripsi = ""
                                
                        if j < len(first_indicators) - 1:
                            next_start = first_indicators[j+1].start()
                            level_chunk = levels_text[start_idx:next_start]
                            
                            inds = list(re.finditer(rf'\n{level_num}\.\d+\.?\s+', '\n' + level_chunk))
                            if inds:
                                last_ind = inds[-1]
                                last_ind_start = last_ind.start()
                                last_ind_text = level_chunk[last_ind_start:]
                                split_match = re.search(r'[.;]\s*\n', last_ind_text)
                                if split_match:
                                    level_chunk = level_chunk[:last_ind_start + split_match.end()]
                        else:
                            level_chunk = levels_text[start_idx:]
                            
                        indicators = []
                        ind_matches = list(re.finditer(rf'\n({level_num}\.\d+)\.?\s+((?:(?!\n{level_num}\.\d+\.?\s+).)*)', '\n' + level_chunk, re.DOTALL))
                        for im in ind_matches:
                            ind_num = im.group(1)
                            ind_desc = im.group(2).replace('\n', ' ').strip()
                            ind_desc = re.sub(r';\s*dan\s*$', '', ind_desc)
                            ind_desc = re.sub(r';$', '', ind_desc)
                            ind_desc = re.sub(r'\s*(?:\d+|[IVX]+)\.\s+[A-Z\s]+$', '', ind_desc)
                            # Remove page break artifacts
                            ind_desc = re.sub(r'\d+\s+Level\s+Deskripsi\s+Indikator\s+(?:Perilaku|Kompetensi)', '', ind_desc, flags=re.IGNORECASE).strip()
                            indicators.append({"nomor": ind_num, "deskripsi": ind_desc})
                            
                        parsed_levels.append({"level": level_num, "deskripsi": re.sub(r'\s+', ' ', deskripsi), "indikator": indicators})
                        
            comp['levels'] = parsed_levels
            
        if comp.get('nama') and 'kode' in comp and comp.get('levels') and len(comp['levels']) > 0:
            competencies.append(comp)
            
    return competencies

if __name__ == '__main__':
    pdf = fitz.open("pdf/Peraturan_Kepala_BSN_Nomor_7_Tahun_2021.pdf")
    text = ""
    for page in pdf:
        text += page.get_text("text") + "\n"
    cleaned = clean_text(text)
    res = parse_bsn_competencies(cleaned)
    print(f"Total extracted: {len(res)}")
    if len(res) > 0:
        print(f"Sample levels for {res[-1]['nama']}:")
        for lvl in res[-1]['levels']:
            print(f"Level {lvl['level']}: {lvl['deskripsi']}")
            print(f"Indicators: {[x['nomor'] for x in lvl['indikator']]}")
