# 🤖 Gemini AI Agent Studio (Web UI)

Aplikasi AI Agent cerdas berbasis **Google Gemini API** dan **FastAPI**, dilengkapi dengan kemampuan **Tool Calling (Function Calling)** otonom dan antarmuka web modern yang responsif.

---

## ✨ Fitur Utama

- **Autonomous Tool Calling**:
  - 🔍 **Web Search**: Pencarian informasi aktual dan berita terkini via DuckDuckGo Search (tanpa perlu API key tambahan).
  - 🧮 **Math Calculator**: Evaluasi rumus dan perhitungan matematika secara akurat.
  - ⏰ **Real-time Clock**: Mengetahui tanggal, hari, dan waktu lokal.
  - 💾 **File Workspace Manager**: Menyimpan, membaca, dan membuat file catatan/kode ke folder `workspace/`.
- **Modern Web Interface**:
  - Antarmuka chat responsif bergaya dark-theme.
  - Visualisasi interaktif pemanggilan tools (bisa diinspeksi argumen dan keluarannya).
  - Penjelajah file workspace langsung di browser (bisa preview kode/file yang dibuat agen).
  - Modal pengaturan Google Gemini API Key langsung dari Web UI.
- **Model Engine**:
  - Dukungan Gemini 2.5 Flash, Gemini 2.0 Flash, dan Gemini 1.5 Pro.

---

## 🚀 Cara Menjalankan

1. **Jalankan Virtual Environment & Server:**
   ```powershell
   .\venv\Scripts\python.exe app.py
   ```
2. **Buka di Browser:**
   Akses `http://localhost:8000` di browser Anda.

3. **Masukkan Google Gemini API Key:**
   - Dapatkan API Key gratis di [Google AI Studio](https://aistudio.google.com/app/apikey).
   - Masukkan melalui tombol **"Pengaturan API Key"** di web UI, atau tuliskan langsung di file `.env`.
