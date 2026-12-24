import os
import re
from typing import Dict, Any, Tuple, List, Optional
import pypdf
import docx
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

WORKSPACE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "workspace")
os.makedirs(WORKSPACE_DIR, exist_ok=True)

def extract_text_from_file(file_path: str) -> Tuple[str, Dict[str, Any]]:
    """
    Extracts text and basic metadata from PDF, DOCX, or TXT file.
    """
    ext = os.path.splitext(file_path)[1].lower()
    text = ""
    metadata = {"filename": os.path.basename(file_path), "extension": ext, "pages": 1}

    if ext == ".pdf":
        reader = pypdf.PdfReader(file_path)
        metadata["pages"] = len(reader.pages)
        pages_text = []
        for i, page in enumerate(reader.pages):
            p_text = page.extract_text() or ""
            pages_text.append(f"[Halaman {i+1}]\n{p_text}")
        text = "\n\n".join(pages_text)

    elif ext == ".docx":
        doc = docx.Document(file_path)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        table_texts = []
        for table in doc.tables:
            for row in table.rows:
                row_str = " | ".join(cell.text.strip() for cell in row.cells)
                table_texts.append(row_str)
        text = "\n".join(paragraphs) + "\n\n" + "\n".join(table_texts)
        metadata["paragraphs"] = len(paragraphs)
        metadata["pages"] = max(1, len(paragraphs) // 15)

    elif ext in [".txt", ".md"]:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
        metadata["pages"] = max(1, len(text.splitlines()) // 35)

    else:
        raise ValueError(f"Format berkas {ext} tidak didukung. Harap unggah PDF, DOCX, atau TXT.")

    return text.strip(), metadata

def detect_document_type(text: str, metadata: Dict[str, Any]) -> str:
    """
    Determines whether document is Journal Article ('cjr') or Book ('cbr').
    """
    first_sample = text[:8000].lower()
    pages = metadata.get("pages", 1)

    journal_score = 0
    book_score = 0

    journal_indicators = [
        "abstract", "abstrak", "keywords", "kata kunci", "doi:", "https://doi.org",
        "vol.", "volume", "issn", "jurnal", "journal", "pendahuluan",
        "metodologi penelitian", "materials and methods", "results and discussion",
        "hasil dan pembahasan", "daftar pustaka", "references"
    ]
    for ind in journal_indicators:
        if ind in first_sample:
            journal_score += 2

    book_indicators = [
        "isbn", "penerbit", "publisher", "daftar isi", "table of contents",
        "kata pengantar", "prakata", "preface", "bab 1", "chapter 1",
        "hak cipta", "all rights reserved", "cetakan ke-", "edisi ke-",
        "bab i", "bab ii", "bab iii", "bab iv", "bab v"
    ]
    for ind in book_indicators:
        if ind in first_sample:
            book_score += 2

    if pages > 40:
        book_score += 5
    elif pages <= 25:
        journal_score += 4

    return "cbr" if book_score > journal_score else "cjr"

def clean_text_line(raw: str) -> str:
    """Cleans all markdown symbols, asterisks, hashes, backticks from a line."""
    line = raw.strip()
    line = re.sub(r'[*_#`~]+', '', line)
    return line.strip()

def extract_identity_from_text(text: str) -> dict:
    """
    Mengekstrak informasi identitas cover (nama, nim, kelas, dosen, prodi, jurusan, fakultas, universitas, tahun)
    dari teks chat atau instruksi pengguna secara otomatis.
    """
    if not text:
        return {}
    
    info = {}
    patterns = {
        "nama": [
            r"(?:nama(?:\s*mahasiswa|\s*penyusun|\s*lengkap)?|penyusun)\s*[:=]\s*([^\n\r,;]+)",
            r"nama\s+saya\s+([^\n\r,;]+)"
        ],
        "nim": [
            r"\bnim\s*[:=]\s*([^\n\r,;]+)",
            r"\bnim\s+saya\s+([^\n\r,;]+)"
        ],
        "kelas": [
            r"\b(?:kelas|rombel)\s*[:=]\s*([^\n\r,;]+)"
        ],
        "dosen": [
            r"(?:dosen\s*(?:pengampu)?|pembimbing)\s*[:=]\s*([^\n\r,;]+)"
        ],
        "prodi": [
            r"(?:program\s*studi|prodi)\s*[:=]\s*([^\n\r,;]+)"
        ],
        "jurusan": [
            r"\bjurusan\s*[:=]\s*([^\n\r,;]+)"
        ],
        "fakultas": [
            r"\bfakultas\s*[:=]\s*([^\n\r,;]+)"
        ],
        "universitas": [
            r"(?:universitas|institut|sekolah\s*tinggi|kampus|ptn|pts)\s*[:=]\s*([^\n\r,;]+)"
        ],
        "tahun": [
            r"\btahun\s*[:=]\s*([^\n\r,;]+)"
        ]
    }
    
    for key, pat_list in patterns.items():
        for pat in pat_list:
            m = re.search(pat, text, re.IGNORECASE)
            if m:
                val = m.group(1).strip()
                if val:
                    info[key] = val
                    break
                    
    return info

def save_review_to_docx(review_text: str, doc_type: str, source_filename: str, identity_info: Optional[dict] = None) -> str:
    """
    Generates a high-precision, flawless academic Word Document (.docx)
    that strictly replicates the UNIMED CJR and CBR layout standards:
    - Font: Times New Roman 12pt throughout
    - Line Spacing: Exactly 1.5 everywhere
    - Body Text: Justified, First-Line Indent 1 cm, no gap spacing
    - Headings: Centered Bold Uppercase for BAB; Left-aligned Bold for Subbab
    - Table: 2-column Table Grid with clean borders and padding
    - Cover Page: Identical to cjr.docx and cbr.pdf with clean Page Break
    - Zero asterisk (*) marks or markdown artifacts.
    - Editable/Custom Cover: Nama, NIM, Kelas, Dosen, Prodi, Jurusan, Fakultas, Universitas.
    """
    doc = docx.Document()
    
    # 1. Page Margins (Standar Akademik 4-3-3-3: Kiri 4 cm, Atas 3 cm, Bawah 3 cm, Kanan 3 cm)
    section = doc.sections[0]
    section.left_margin = Cm(4.0)
    section.top_margin = Cm(3.0)
    section.bottom_margin = Cm(3.0)
    section.right_margin = Cm(3.0)

    # 2. Base Normal Style Configuration
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(12)
    font.color.rgb = RGBColor(0, 0, 0)

    # Extract Document Title from text if available
    doc_topic = os.path.splitext(source_filename)[0].replace('_', ' ').replace('-', ' ').upper()
    lines = review_text.splitlines()
    for l in lines[:10]:
        cleaned = clean_text_line(l)
        if cleaned.upper().startswith("JUDUL MAKALAH:"):
            cand = cleaned.split(":", 1)[1].strip()
            if cand:
                doc_topic = cand.upper()
                break
        elif "SENYAWA KOMPLEKS" in cleaned.upper():
            doc_topic = "SENYAWA KOMPLEKS"
            break

    # 3. BUILD COVER PAGE (Halaman Judul / Sampul)
    cover_title = "CRITICAL JOURNAL REVIEW" if doc_type == "cjr" else "MAKALAH SEBAGAI PRODUK AKHIR TUGAS CBR"
    _add_run(doc.add_paragraph(), cover_title, bold=True, center=True, font_size=12, italic=(doc_type == "cjr"))
    _add_run(doc.add_paragraph(), doc_topic, bold=True, center=True, font_size=12)
    
    doc.add_paragraph()  # Blank spacing
    doc.add_paragraph()
    
    _add_run(doc.add_paragraph(), "DISUSUN OLEH:", bold=True, center=True, font_size=12)
    doc.add_paragraph()
    
    if identity_info is None:
        identity_info = {}

    nama_val = identity_info.get("nama") or "....................................................................................."
    nim_val = identity_info.get("nim") or "....................................................................................."
    kelas_val = identity_info.get("kelas") or "....................................................................................."
    dosen_val = identity_info.get("dosen") or "....................................................................................."
    
    prodi_val = identity_info.get("prodi") or "....................................................................................."
    jurusan_val = identity_info.get("jurusan") or "....................................................................................."
    fakultas_val = identity_info.get("fakultas") or "....................................................................................."
    univ_val = identity_info.get("universitas") or "....................................................................................."
    tahun_val = identity_info.get("tahun") or "2026"

    # Kolom Identitas Penyusun & Dosen Pengampu (Bisa diisi via chat / form atau diedit nanti di Word)
    identity_fields = [
        f"NAMA\t\t\t: {nama_val}",
        f"NIM\t\t\t: {nim_val}",
        f"KELAS\t\t\t: {kelas_val}",
        f"DOSEN PENGAMPU\t: {dosen_val}"
    ]
    for f in identity_fields:
        p_f = doc.add_paragraph()
        p_f.paragraph_format.line_spacing = 1.5
        p_f.paragraph_format.space_before = Pt(2)
        p_f.paragraph_format.space_after = Pt(2)
        _add_run(p_f, f, bold=True, font_size=12)

    doc.add_paragraph()
    doc.add_paragraph()
    
    # Kolom Institusi di Bawah Dosen Pengampu:
    # Jika diisi melalui chat / form, tampilkan nama institusi terstruktur.
    # Jika belum diisi, sediakan kolom titik-titik siap edit persis seperti Nama & NIM.
    has_custom_instansi = any(
        k in identity_info and identity_info[k] and not identity_info[k].startswith("...")
        for k in ["prodi", "jurusan", "fakultas", "universitas"]
    )

    if has_custom_instansi:
        instansi_lines = []
        if prodi_val and not prodi_val.startswith("..."):
            instansi_lines.append(f"PROGRAM STUDI {prodi_val.upper()}" if not prodi_val.upper().startswith("PROGRAM STUDI") else prodi_val.upper())
        if jurusan_val and not jurusan_val.startswith("..."):
            instansi_lines.append(f"JURUSAN {jurusan_val.upper()}" if not jurusan_val.upper().startswith("JURUSAN") else jurusan_val.upper())
        if fakultas_val and not fakultas_val.startswith("..."):
            instansi_lines.append(f"FAKULTAS {fakultas_val.upper()}" if not fakultas_val.upper().startswith("FAKULTAS") else fakultas_val.upper())
        if univ_val and not univ_val.startswith("..."):
            instansi_lines.append(univ_val.upper())
        instansi_lines.append(tahun_val)

        for inst in instansi_lines:
            p_i = doc.add_paragraph()
            p_i.paragraph_format.line_spacing = 1.15
            _add_run(p_i, inst, bold=True, center=True, font_size=12)
    else:
        # Default: Editable blank dotted lines like Nama & NIM (tanpa hardcode nama instansi)
        instansi_fields = [
            f"PROGRAM STUDI\t: {prodi_val}",
            f"JURUSAN\t\t: {jurusan_val}",
            f"FAKULTAS\t: {fakultas_val}",
            f"UNIVERSITAS\t: {univ_val}",
            f"TAHUN\t\t: {tahun_val}"
        ]
        for f in instansi_fields:
            p_f = doc.add_paragraph()
            p_f.paragraph_format.line_spacing = 1.5
            p_f.paragraph_format.space_before = Pt(2)
            p_f.paragraph_format.space_after = Pt(2)
            _add_run(p_f, f, bold=True, font_size=12)

    # End of cover page
    doc.add_page_break()

    # 4. PARSE SECTIONS AND BUILD BODY CONTENT
    i = 0
    in_identity_block = False
    identity_rows = []

    while i < len(lines):
        raw_line = lines[i].strip()
        line = clean_text_line(raw_line)

        # Skip raw markdown metadata markers
        if not line or line.upper().startswith("JUDUL MAKALAH:") or line == "---":
            i += 1
            continue

        # Detect Identity Table rows (Markdown table or Key: Value)
        is_table_pipe = raw_line.startswith("|") and raw_line.endswith("|") and "---" not in raw_line
        is_kv_pair = any(line.lower().startswith(k) for k in [
            "judul artikel:", "judul buku:", "penulis:", "nama jurnal:",
            "penerbit:", "tahun terbit:", "volume", "vol/no", "doi:", "isbn:", "halaman:", "tebal", "kota terbit:"
        ])

        if is_table_pipe or is_kv_pair:
            in_identity_block = True
            if is_table_pipe:
                cells = [clean_text_line(c) for c in raw_line.strip("|").split("|")]
                if len(cells) >= 2 and cells[0] and cells[1]:
                    identity_rows.append((cells[0], cells[1]))
            elif is_kv_pair and ":" in line:
                k, v = line.split(":", 1)
                identity_rows.append((k.strip(), v.strip()))
            i += 1
            continue
        elif in_identity_block and identity_rows:
            # End of identity table, write table to doc
            _create_identity_table(doc, identity_rows)
            identity_rows = []
            in_identity_block = False

        # CHAPTER HEADINGS (BAB I, BAB II, BAB III, DAFTAR PUSTAKA, KATA PENGANTAR, DAFTAR ISI)
        if re.match(r"^(BAB\s+[I|V|X|\d]+|DAFTAR\s+PUSTAKA|KATA\s+PENGANTAR|DAFTAR\s+ISI)", line.upper()):
            # Chapter starts on new page
            doc.add_page_break()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.5
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(6)
            _add_run(p, line.upper(), bold=True, font_size=12)
            i += 1
            continue

        # SUBHEADINGS (e.g. 1.1 Identitas Jurnal, 1.2 Latar Belakang, 2.1 Metodologi, etc.)
        if (re.match(r"^(\d+\.\d+(\.\d+)?|[A-Z]\.)\s+", line) 
            or line.startswith("Identitas Jurnal") 
            or line.startswith("Identitas Buku")
            or line.startswith("Uraian Jurnal")
            or line.startswith("Uraian Buku")
            or line.startswith("Pembahasan Buku")):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.5
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(2)
            _add_run(p, line, bold=True, font_size=12)
            i += 1
            continue

        # NORMAL BODY PARAGRAPHS
        # Format: Times New Roman 12pt, Spasi 1.5, Rata Kanan-Kiri (JUSTIFY), Indent 1 cm
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.first_line_indent = Inches(0.4)  # 1 cm first-line indent
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        _add_run(p, line, font_size=12)

        i += 1

    if identity_rows:
        _create_identity_table(doc, identity_rows)

    base_name = os.path.splitext(source_filename)[0]
    out_filename = f"{doc_type.upper()}_{base_name}.docx"
    out_path = os.path.join(WORKSPACE_DIR, out_filename)
    doc.save(out_path)
    return out_filename

def _add_run(paragraph, text: str, bold: bool = False, italic: bool = False, center: bool = False, font_size: int = 12):
    if center:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(font_size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor(0, 0, 0)
    return run

def _create_identity_table(doc, rows_data: List[Tuple[str, str]]):
    """
    Creates a clean 2-column academic identity table with proper column widths
    and cell padding matching cjr.docx Table 1.
    """
    if not rows_data:
        return
    table = doc.add_table(rows=len(rows_data), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Table Grid'

    col_widths = [Inches(1.8), Inches(4.7)]  # Col 1: ~4.5 cm, Col 2: ~12 cm

    for r_idx, (k, v) in enumerate(rows_data):
        row = table.rows[r_idx]
        
        # Col 1: Parameter (Bold)
        c0 = row.cells[0]
        c0.width = col_widths[0]
        p0 = c0.paragraphs[0]
        p0.paragraph_format.line_spacing = 1.15
        p0.paragraph_format.space_after = Pt(2)
        p0.paragraph_format.space_before = Pt(2)
        r0 = p0.add_run(k)
        r0.font.name = 'Times New Roman'
        r0.font.size = Pt(12)
        r0.bold = True

        # Col 2: Value
        c1 = row.cells[1]
        c1.width = col_widths[1]
        p1 = c1.paragraphs[0]
        p1.paragraph_format.line_spacing = 1.15
        p1.paragraph_format.space_after = Pt(2)
        p1.paragraph_format.space_before = Pt(2)
        r1 = p1.add_run(f": {v}" if not v.startswith(":") else v)
        r1.font.name = 'Times New Roman'
        r1.font.size = Pt(12)

    doc.add_paragraph()  # Blank spacing after table
