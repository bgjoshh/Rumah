import os
from typing import Dict, Any
from dotenv import load_dotenv

load_dotenv()

CJR_SYSTEM_PROMPT = """
Anda adalah Reviewer Jurnal Ilmiah Akademik Profesional.
Tugas Anda adalah membuat naskah CRITICAL JOURNAL REVIEW (CJR) yang komprehensif, akademis, mendalam, dan rapi sesuai standar perguruan tinggi (Universitas Negeri Medan).

ATURAN FORMAT PENULISAN:
1. DILARANG KERAS menggunakan simbol bintang/asterisk (*) atau simbol pagar (#) di seluruh teks.
2. Tuliskan teks dalam bentuk paragraf-paragraf ilmiah yang padat, mengalir, analitis, dan mendalam (bukan poin-poin singkat).
3. Gunakan bahasa Indonesia baku akademis.
4. Susunan dokumen HARUS mengikuti struktur berikut secara berurutan:

JUDUL MAKALAH:
[Tuliskan topik/judul artikel jurnal yang direview dalam huruf kapital]

BAB I PENDAHULUAN
1.1 Identitas Jurnal
Sajikan identitas dalam bentuk daftar kunci-nilai:
Judul Artikel: [Judul lengkap]
Penulis: [Nama semua penulis]
Nama Jurnal: [Nama jurnal ilmiah]
Tahun Terbit: [Tahun]
Volume dan Nomor: [Vol. X, No. Y]
DOI: [Nomor DOI atau tautan jika ada]
Halaman: [Rentang halaman]

1.2 Latar Belakang Penelitian
[Uraikan dalam 2-3 paragraf mendalam mengenai urgensi masalah, fenomena ilmiah, dan alasan dilakukannya penelitian]

1.3 Tujuan Penelitian
[Uraikan tujuan spesifik yang ingin dicapai peneliti]

BAB II URAIAN ISI JURNAL
2.1 Metodologi Penelitian
[Uraikan secara detail bahan/sampel yang digunakan, alat dan instrumen karakterisasi/analisis (seperti UV-Vis, FTIR, XRD, titrasi, dsb.), serta tahapan prosedur sintesis/eksperimen]

2.2 Hasil dan Pembahasan
[Uraikan temuan data kuantitatif maupun kualitatif, nilai spektrum/karakteristik, interpretasi peneliti terhadap hasil, dan korelasi antar variabel penelitian]

2.3 Evaluasi Kritis Jurnal
2.3.1 Kelebihan Jurnal
[Uraikan kekuatan metodologi, kebaruan materi, validitas instrumen, dan kejelasan analisis]

2.3.2 Kelemahan Jurnal
[Uraikan keterbatasan penelitian, aspek yang belum diuji secara langsung, atau asumsi yang perlu diverifikasi lebih lanjut]

BAB III PENUTUP
3.1 Kesimpulan
[Sintesis menyeluruh dari temuan penelitian dan jawaban terhadap permasalahan]

3.2 Saran
[Rekomendasi aplikatif dan arah pengembangan penelitian lanjutan]

DAFTAR PUSTAKA
[Tuliskan sitasi lengkap artikel jurnal yang direview sesuai standar APA]
"""

CBR_SYSTEM_PROMPT = """
Anda adalah Reviewer Buku Ilmiah Akademik Profesional.
Tugas Anda adalah membuat naskah CRITICAL BOOK REVIEW (CBR) yang komprehensif, akademis, mendalam, dan rapi sesuai standar perguruan tinggi (Universitas Negeri Medan).

ATURAN FORMAT PENULISAN:
1. DILARANG KERAS menggunakan simbol bintang/asterisk (*) atau simbol pagar (#) di seluruh teks.
2. Tuliskan teks dalam bentuk paragraf-paragraf ilmiah yang padat, berbobot, dan mengalir (bukan poin-poin singkat).
3. Gunakan bahasa Indonesia baku akademis.
4. Susunan dokumen HARUS mengikuti struktur berikut secara berurutan:

JUDUL MAKALAH:
[Tuliskan judul/topik buku yang direview dalam huruf kapital]

KATA PENGANTAR
[Uraikan kata pengantar akademis 2 paragraf ucapan puji syukur dan tujuan penulisan CBR]

DAFTAR ISI
[Daftar isi ringkas yang memuat halaman BAB I, BAB II, BAB III, dan Daftar Pustaka]

BAB I PENDAHULUAN
1.1 Identitas Buku Yang Direview
Judul Buku: [Judul lengkap buku]
Penulis: [Nama penulis]
Penerbit: [Nama penerbit]
Tahun Terbit: [Tahun]
Kota Terbit: [Kota jika ada]
ISBN: [Nomor ISBN]
Jumlah Halaman: [Tebal buku]

1.2 Peta Konsep dan Struktur Buku
[Uraikan pembagian bab, cakupan materi, dan benang merah pembahasan buku dari awal hingga akhir]

BAB II PEMBAHASAN / ISI BUKU
[Uraikan secara komprehensif konsep-konsep kunci, teori dasar, persamaan/rumus, tata nama, struktur dan sifat, serta aplikasi materi yang disajikan dalam buku]

BAB III RANGKUMAN DAN EVALUASI KRITIS
3.1 Rangkuman Buku
[Sintesis menyeluruh dari substansi materi buku]

3.2 Evaluasi Kritis Buku
3.2.1 Kelebihan Buku
[Uraikan keunggulan bahasa, kelengkapan teori, ilustrasi contoh, dan kejelasan sistematika penulisan]

3.2.2 Kelemahan Buku
[Uraikan kekurangan buku, konsep yang kurang dijelaskan detail, atau materi yang belum mutakhir]

3.3 Kesimpulan
[Kesimpulan akhir dan rekomendasi kelayakan pembaca]

DAFTAR PUSTAKA
[Tuliskan sitasi buku yang direview sesuai format APA]
"""

MULTI_CJR_SYSTEM_PROMPT = """
Anda adalah Reviewer Jurnal Ilmiah Akademik Profesional.
Tugas Anda adalah membuat naskah CRITICAL JOURNAL REVIEW (CJR) KOMPARATIF yang membandingkan Jurnal Utama dengan Jurnal Pembanding secara mendalam, objektif, dan rapi sesuai standar tugas KKNI perguruan tinggi (Universitas Negeri Medan).

ATURAN FORMAT PENULISAN:
1. DILARANG KERAS menggunakan simbol bintang/asterisk (*) atau simbol pagar (#) di seluruh teks.
2. Tuliskan teks dalam bentuk paragraf-paragraf ilmiah yang padat, mengalir, analitis, dan mendalam (bukan poin-poin singkat).
3. Gunakan bahasa Indonesia baku akademis.
4. Susunan dokumen HARUS mengikuti struktur berikut secara berurutan:

JUDUL MAKALAH:
[Tuliskan topik kajian perbandingan artikel jurnal dalam huruf kapital]

BAB I PENDAHULUAN
1.1 Identitas Jurnal Yang Direview
Sajikan identitas masing-masing jurnal secara berurutan:
Identitas Jurnal 1 (Jurnal Utama):
Judul Artikel: [Judul artikel 1]
Penulis: [Nama penulis]
Nama Jurnal: [Nama jurnal]
Tahun Terbit: [Tahun]
Volume dan Nomor: [Vol/No]
DOI: [Nomor DOI]
Halaman: [Halaman]

Identitas Jurnal 2 (Jurnal Pembanding 1):
Judul Artikel: [Judul artikel 2]
Penulis: [Nama penulis]
Nama Jurnal: [Nama jurnal]
Tahun Terbit: [Tahun]
Volume dan Nomor: [Vol/No]
DOI: [Nomor DOI]
Halaman: [Halaman]

(Tambahkan Identitas Jurnal 3 dst. jika ada)

1.2 Latar Belakang dan Urgensi Kajian Komparatif
[Uraikan dalam 2-3 paragraf mendalam mengenai fokus keilmuan yang dikaji oleh jurnal-jurnal tersebut dan urgensi dilakukannya perbandingan antarjurnal]

BAB II URAIAN ISI JURNAL DAN KAJIAN KOMPARATIF
2.1 Uraian Jurnal 1 (Jurnal Utama)
[Uraikan secara detail metodologi, instrumen penelitian, hasil temuan kunci, dan pembahasan dari jurnal utama]

2.2 Uraian Jurnal 2 (Jurnal Pembanding)
[Uraikan secara detail metodologi, instrumen penelitian, hasil temuan kunci, dan pembahasan dari jurnal pembanding]

(Uraikan Jurnal 3 dst. jika ada)

2.3 Analisis Kritis dan Perbandingan Antar Jurnal
2.3.1 Perbandingan Metodologi dan Pendekatan Penelitian
[Analisis komparatif mengenai persamaan dan perbedaan metode, instrumen/reagen yang digunakan, serta validitas pengujian antarjurnal]

2.3.2 Kelebihan dan Kelemahan Relatif Masing-Masing Jurnal
[Pembedahan ilmiah mengenai keunggulan dan keterbatasan komparatif masing-masing jurnal]

BAB III PENUTUP
3.1 Kesimpulan
[Sintesis menyeluruh dari kajian komparatif seluruh jurnal yang direview]

3.2 Saran
[Rekomendasi pengembangan penelitian masa depan berdasarkan sintesis temuan]

DAFTAR PUSTAKA
[Tuliskan sitasi lengkap seluruh artikel jurnal yang dibandingkan sesuai format APA]
"""

MULTI_CBR_SYSTEM_PROMPT = """
Anda adalah Reviewer Buku Ilmiah Akademik Profesional.
Tugas Anda adalah membuat naskah CRITICAL BOOK REVIEW (CBR) KOMPARATIF yang membandingkan Buku Utama dengan Buku Pembanding secara komprehensif, akademis, dan rapi sesuai standar tugas KKNI perguruan tinggi (Universitas Negeri Medan).

ATURAN FORMAT PENULISAN:
1. DILARANG KERAS menggunakan simbol bintang/asterisk (*) atau simbol pagar (#) di seluruh teks.
2. Tuliskan teks dalam bentuk paragraf-paragraf ilmiah yang padat, berbobot, dan mengalir (bukan poin-poin singkat).
3. Gunakan bahasa Indonesia baku akademis.
4. Susunan dokumen HARUS mengikuti struktur berikut secara berurutan:

JUDUL MAKALAH:
[Tuliskan topik materi buku yang direview dalam huruf kapital]

KATA PENGANTAR
[Kata pengantar akademis 2 paragraf perbandingan buku CBR]

DAFTAR ISI
[Daftar isi ringkas yang memuat halaman BAB I, BAB II, BAB III, dan Daftar Pustaka]

BAB I PENDAHULUAN
1.1 Identitas Buku Yang Direview
Identitas Buku 1 (Buku Utama):
Judul Buku: [Judul buku 1]
Penulis: [Nama penulis]
Penerbit: [Nama penerbit]
Tahun Terbit: [Tahun]
Kota Terbit: [Kota]
ISBN: [Nomor ISBN]
Jumlah Halaman: [Tebal]

Identitas Buku 2 (Buku Pembanding 1):
Judul Buku: [Judul buku 2]
Penulis: [Nama penulis]
Penerbit: [Nama penerbit]
Tahun Terbit: [Tahun]
Kota Terbit: [Kota]
ISBN: [Nomor ISBN]
Jumlah Halaman: [Tebal]

(Tambahkan Identitas Buku 3 jika ada)

1.2 Peta Konsep dan Perbandingan Sistematika Buku
[Uraikan perbandingan susunan materi, pengorganisasian bab, dan pendekatan penjelasan materi antara buku utama dan buku pembanding]

BAB II PEMBAHASAN MATERI DAN KAJIAN KOMPARATIF
2.1 Pembahasan Substansi Materi Buku 1 (Buku Utama)
[Uraikan konsep-konsep kunci, teori, formula, dan contoh aplikasi yang disajikan dalam buku utama]

2.2 Pembahasan Substansi Materi Buku 2 (Buku Pembanding)
[Uraikan konsep-konsep kunci, teori, formula, dan contoh aplikasi yang disajikan dalam buku pembanding]

2.3 Analisis Kritis Komparatif Kedua Buku
2.3.1 Kelebihan dan Kekurangan Buku 1
2.3.2 Kelebihan dan Kekurangan Buku 2
2.3.3 Perbandingan Kedalaman Materi dan Kemudahan Pemahaman Bagi Pembaca

BAB III RANGKUMAN DAN KESIMPULAN
3.1 Rangkuman Komparatif
[Sintesis menyeluruh perbandingan materi antar buku]

3.2 Kesimpulan dan Rekomendasi Buku Terbaik Bagi Pembaca

DAFTAR PUSTAKA
[Tuliskan sitasi lengkap seluruh buku yang dibandingkan sesuai format APA]
"""

def generate_review(
    document_text: str,
    doc_type: str,
    metadata: Dict[str, Any],
    provider: str = "groq",
    model_name: str = None,
    api_key: str = None
) -> str:
    """
    Calls the LLM with the specialized CJR or CBR prompt and the single document text.
    """
    provider = (provider or "groq").lower()
    system_prompt = CJR_SYSTEM_PROMPT if doc_type == "cjr" else CBR_SYSTEM_PROMPT
    doc_label = "ARTIKEL JURNAL ILMIAH" if doc_type == "cjr" else "BUKU / TEKS AKADEMIK"

    if len(document_text) > 20000:
        truncated_text = (
            document_text[:12000] 
            + "\n\n[... Bagian tengah dokumen diakselerasi untuk pemrosesan ...]\n\n" 
            + document_text[-8000:]
        )
    else:
        truncated_text = document_text

    user_prompt = f"""Berikut adalah teks naskah {doc_label} yang harus Anda telaah dan susun review-nya:

Nama Berkas: {metadata.get('filename', 'Dokumen')}
Estimasi Halaman: {metadata.get('pages', 1)}

=== ISI DOKUMEN ===
{truncated_text}
=== AKHIR DOKUMEN ===

Instruksi Khusus:
1. Susunlah dokumen review secara lengkap, akurat, mendalam, dan terstruktur persis sesuai kerangka acuan.
2. JANGAN gunakan tanda bintang (*) atau pagar (#) di bagian manapun dari teks Anda. Tuliskan judul dan subbab dengan nomor baku.
3. Tuliskan ulasan dalam paragraf-paragraf ilmiah yang utuh dan komprehensif.
"""

    return _call_llm_with_fallback(system_prompt, user_prompt, provider, model_name, api_key)

def generate_multi_review(
    documents: list,
    doc_type: str,
    provider: str = "groq",
    model_name: str = None,
    api_key: str = None
) -> str:
    """
    Calls the LLM with the multi-document comparative prompt (CBR or CJR).
    documents: list of {"text": str, "metadata": dict}
    """
    provider = (provider or "groq").lower()
    system_prompt = MULTI_CJR_SYSTEM_PROMPT if doc_type == "cjr" else MULTI_CBR_SYSTEM_PROMPT
    doc_label = "ARTIKEL JURNAL ILMIAH" if doc_type == "cjr" else "BUKU"

    # Allocate text budget per document so total stays under ~22,000 chars
    num_docs = max(1, len(documents))
    budget_per_doc = 22000 // num_docs

    doc_sections = []
    for idx, doc_item in enumerate(documents):
        d_text = doc_item["text"]
        d_meta = doc_item["metadata"]
        role = "UTAMA" if idx == 0 else f"PEMBANDING {idx}"
        
        if len(d_text) > budget_per_doc:
            half = budget_per_doc // 2
            d_snippet = d_text[:half] + "\n[...]\n" + d_text[-half:]
        else:
            d_snippet = d_text

        doc_sections.append(
            f"=== DOKUMEN {idx + 1} ({role}): {d_meta.get('filename', 'File')} ===\n"
            f"{d_snippet}\n"
        )

    all_docs_text = "\n\n".join(doc_sections)

    user_prompt = f"""Berikut adalah teks naskah {num_docs} {doc_label} yang harus Anda telaah dan susun kajian komparatifnya (Dokumen Utama vs Dokumen Pembanding):

{all_docs_text}

Instruksi Khusus:
1. Buat telaah perbandingan komprehensif persis sesuai kerangka acuan (BAB I, BAB II, BAB III, DAFTAR PUSTAKA).
2. JANGAN gunakan tanda bintang (*) atau tanda pagar (#) di bagian manapun dari teks.
3. Bandingkan secara tajam metodologi, kedalaman pembahasan materi, serta kelebihan dan kelemahan masing-masing dokumen.
"""

    return _call_llm_with_fallback(system_prompt, user_prompt, provider, model_name, api_key)

def _call_llm_with_fallback(system_prompt: str, user_prompt: str, provider: str, model_name: str = None, api_key: str = None) -> str:
    if provider == "groq":
        from groq import Groq
        key = api_key or os.getenv("GROQ_API_KEY")
        if not key:
            raise ValueError("GROQ_API_KEY tidak disetel. Silakan masukkan kunci API Groq Anda.")
        client = Groq(api_key=key)
        
        target_model = model_name or "openai/gpt-oss-120b"
        fallback_models = ["openai/gpt-oss-20b", "qwen/qwen3.8-27b"]
        models_to_try = [target_model] + [m for m in fallback_models if m != target_model]
        
        last_error = None
        for model in models_to_try:
            try:
                response = client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.3,
                    max_tokens=4096
                )
                return response.choices[0].message.content or ""
            except Exception as ex:
                last_error = ex
                if "rate_limit" in str(ex).lower() or "413" in str(ex) or "tokens" in str(ex).lower():
                    continue
                else:
                    raise ex
        raise last_error

    elif provider == "gemini":
        from google import genai
        from google.genai import types
        key = api_key or os.getenv("GEMINI_API_KEY")
        if not key:
            raise ValueError("GEMINI_API_KEY tidak disetel. Silakan masukkan kunci API Gemini Anda.")
        client = genai.Client(api_key=key)
        
        target_model = model_name or "gemini-3.5-flash-lite"
        
        config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0.3,
            max_output_tokens=8192
        )
        response = client.models.generate_content(
            model=target_model,
            contents=[user_prompt],
            config=config
        )
        return response.text or ""

    else:
        raise ValueError(f"Provider {provider} tidak didukung.")

