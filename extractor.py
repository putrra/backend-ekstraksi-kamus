import fitz # PyMuPDF
import re
from typing import List, Dict, Any

def clean_text(text: str) -> str:
    # Remove page numbers like "- 10 -" (allowing for extra whitespaces)
    text = re.sub(r'\n\s*-\s*\d+\s*-\s*\n', '\n', text)
    # Remove some common headers that might break the text
    text = re.sub(r'BADAN KEPEGAWAIAN NEGARA\n', '', text)
    return text

def parse_competencies(text: str) -> List[Dict[str, Any]]:
    competencies = []
    
    # Determine if "Kode Kompetensi" appears before "Nama Kompetensi"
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
            
        # Clean bleed-over text from the next competency's title if present at the end of this block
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
        nama_match = re.search(r'(?i)Nama\s+Kompetensi\s*(?::|\n)\s*(.*?)(?=\s*Kode\s+Kompetensi|\s*Def[ilmn]+isi)', block, re.DOTALL)
        if not nama_match:
            nama_match = re.search(r'(?i)Nama\s+Kompetensi\s*:\s*(.*?)\n', block)
        if nama_match:
            nama = nama_match.group(1).replace('\n', ' ').strip()
            # Fix OCR Typos
            nama = nama.replace('Penjrusunan', 'Penyusunan')
            nama = nama.replace('Penjnisunan', 'Penyusunan')
            comp['nama'] = re.sub(r'^[^a-zA-Z0-9]+', '', nama).strip()
        else:
            comp['nama'] = ""
        
        # Extract Kode
        kode_match = re.search(r'(?i)Kode\s+Kompetensi\s*(?::|\n)\s*(.*?)(?=\s*Def[ilmn]+isi|\s*Nama\s+Kompetensi)', block, re.DOTALL)
        if not kode_match:
            kode_match = re.search(r'(?i)Kode\s+Kompetensi\s*:\s*(.*?)\n', block)
        if kode_match:
            kode = kode_match.group(1).replace('\n', ' ').strip()
            comp['kode'] = re.sub(r'^[^a-zA-Z0-9]+', '', kode).strip()
        else:
            comp['kode'] = ""
            
        # Clean up empty codes incorrectly parsed as names
        if comp['nama'].upper().startswith("KODE KOMPETENSI"):
            comp['nama'] = ""
        
        # Extract Definisi
        # Definisi spans multiple lines until "Level Deskripsi Indikator Perilaku"
        # We also ignore optional words like "Kecakapan" that appear before the table header
        definisi_match = re.search(r'(?i)Def[ilmn]+isi\s*(?::|\n)\s*(.*?)(?=\s*(?:Kecakapan\s*)?Level\s+D[ei]skripsi|\s*\n[1-5]\.1\.?\s+)', block, re.DOTALL)
        if definisi_match:
            # clean up newlines in definisi
            definisi = definisi_match.group(1).replace('\n', ' ').strip()
            definisi = definisi.replace('basil', 'hasil')
            # remove duplicate spaces
            comp['definisi'] = re.sub(r'\s+', ' ', definisi)
        else:
            comp['definisi'] = ""
            
        # Extract Levels
        # We find the part after "Level Deskripsi Indikator Perilaku/Kompetensi"
        levels_text_match = re.search(r'(?i)Level\s+D[ei]skripsi\s+Indikator\s+(?:Perilaku|Kompetensi)(.*?)$', block, re.DOTALL)
        if levels_text_match:
            levels_text = levels_text_match.group(1)
            
            # Safe-guard: Kamus Kompetensi ends when a new major LAMPIRAN begins
            # We cut it off to prevent the last block from parsing the rest of the document
            levels_text = re.split(r'\nLAMPIRAN\s+[I|V|X]+', levels_text)[0]
            
            # extract levels 1-5
            # A level block starts with a digit at the beginning of a line (or after newline)
            level_matches = list(re.finditer(r'\n([1-5])\s+((?:(?!\n[1-5]\s+|\Z).)*)', '\n' + levels_text.strip(), re.DOTALL))
            
            parsed_levels = []
            if level_matches:
                for j, l_match in enumerate(level_matches):
                    level_num = l_match.group(1)
                    content = l_match.group(2).strip()
                    
                    # Split content into Deskripsi and Indikator Perilaku
                    # Deskripsi is everything before the first indicator e.g. "1.1 " or "1.1. "
                    first_indicator_match = re.search(rf'({level_num}\.1\.?\s+.*)', content, re.DOTALL)
                    
                    if first_indicator_match:
                        deskripsi = content[:first_indicator_match.start()].replace('\n', ' ').strip()
                        indikator_text = first_indicator_match.group(1)
                        
                        # split indicators by e.g. "1.1 ", "1.2 " or "1.1. ", "1.2. "
                        # Find all X.Y patterns
                        indicators = []
                        ind_matches = list(re.finditer(rf'({level_num}\.\d+)\.?\s+((?:(?!{level_num}\.\d+\.?\s+).)*)', indikator_text, re.DOTALL))
                        for im in ind_matches:
                            ind_num = im.group(1)
                            ind_desc = im.group(2).replace('\n', ' ').strip()
                            # remove the "dan" or ";" at the end
                            ind_desc = re.sub(r';\s*dan\s*$', '', ind_desc)
                            ind_desc = re.sub(r';$', '', ind_desc)
                            # Remove trailing bleeding section titles like "3. KOMUNIKASI"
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
            else:
                # Fallback logic for when the Level column numbers are missing from the text block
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
                            # Remove page break artifacts from indicators
                            ind_desc = re.sub(r'-?\d+-?\s*Level\s+Deskripsi\s+Indikator\s+(?:Perilaku|Kompetensi)', '', ind_desc, flags=re.IGNORECASE).strip()
                            indicators.append({"nomor": ind_num, "deskripsi": ind_desc})
                            
                        # Clean page break artifacts from deskripsi too
                        deskripsi = re.sub(r'-?\d+-?\s*Level\s+Deskripsi\s+Indikator\s+(?:Perilaku|Kompetensi)', '', deskripsi, flags=re.IGNORECASE)
                        deskripsi = re.sub(r'\s+', ' ', deskripsi).strip()
                            
                        parsed_levels.append({"level": level_num, "deskripsi": deskripsi, "indikator": indicators})
                        
            comp['levels'] = parsed_levels
            
        # Validasi bahwa blok ini benar-benar kamus kompetensi (memiliki nama dan level)
        # Kode kompetensi dibolehkan kosong karena beberapa dokumen tidak menyediakannya
        if comp.get('nama') and 'kode' in comp and comp.get('levels') and len(comp['levels']) > 0:
            competencies.append(comp)
        
    return competencies

def extract_from_pdf(pdf_path: str) -> List[Dict[str, Any]]:
    pdf = fitz.open(pdf_path)
    full_text = ""
    for page in pdf:
        full_text += page.get_text("text") + "\n"
                
    cleaned = clean_text(full_text)
    return parse_competencies(cleaned)

if __name__ == "__main__":
    # Test script
    import json
    res = extract_from_pdf("pdf/peraturan BKN NO. 6 Tahun 2021.pdf")
    print(json.dumps(res[:2], indent=2))
