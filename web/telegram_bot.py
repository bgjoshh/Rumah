import os
import sys
import asyncio
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from telegram.request import HTTPXRequest

from doc_processor import extract_text_from_file, detect_document_type, save_review_to_docx, extract_identity_from_text
from academic_agent import generate_review

load_dotenv()

WORKSPACE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "workspace")
UPLOADS_DIR = os.path.join(WORKSPACE_DIR, "telegram_uploads")
os.makedirs(UPLOADS_DIR, exist_ok=True)

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    welcome_text = (
        "🎓 *Halo! Saya Bot Reviewer Akademik Otomatis (CBR & CJR)*\n\n"
        "Cukup kirimkan file dokumen (*PDF* atau *Word .docx*) ke chat ini.\n\n"
        "🔍 *Saya akan bekerja secara otomatis:*\n"
        "1. Mendeteksi apakah berkas tersebut **Buku** atau **Artikel Jurnal**.\n"
        "2. Menyusun **Critical Book Review (CBR)** jika Buku.\n"
        "3. Menyusun **Critical Journal Review (CJR)** jika Artikel Jurnal.\n"
        "4. Membuat file **Microsoft Word (.docx)** rapi berstandar UNIMED (Times New Roman 12pt, 1.5 spasi, tabel identitas, nol tanda bintang).\n"
        "5. Mengirimkan langsung file *.docx* hasil jadinya ke chat ini!\n\n"
        "Silakan kirimkan dokumen Anda sekarang 📎"
    )
    await update.message.reply_text(welcome_text, parse_mode="Markdown")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = (
        "📖 *Panduan Penggunaan Bot:*\n\n"
        "1. Klik ikon penjepit kertas (lampiran) di chat ini.\n"
        "2. Pilih dokumen berkas (*.pdf* atau *.docx*).\n"
        "3. Kirim, dan tunggu bot membaca serta mereview dokumen Anda.\n"
        "4. File dokumen Word (.docx) hasil review akan langsung dikirimkan kembali ke Anda."
    )
    await update.message.reply_text(help_text, parse_mode="Markdown")

async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    doc = update.message.document
    file_name = doc.file_name or "dokumen"
    ext = os.path.splitext(file_name)[1].lower()

    if ext not in [".pdf", ".docx", ".txt"]:
        await update.message.reply_text("⚠️ Format berkas tidak didukung. Harap kirimkan berkas berformat *.pdf*, *.docx*, atau *.txt*.")
        return

    status_msg = await update.message.reply_text(f"📥 Mengunduh dokumen `{file_name}`...")

    dest_path = os.path.join(UPLOADS_DIR, file_name)
    try:
        tg_file = await context.bot.get_file(doc.file_id)
        await tg_file.download_to_drive(custom_path=dest_path)

        await status_msg.edit_text(f"🔍 Berkas `{file_name}` berhasil diunduh.\nSedang membaca dan mengidentifikasi jenis dokumen...")

        # Extract text & classify
        text, metadata = extract_text_from_file(dest_path)
        doc_type = detect_document_type(text, metadata)
        doc_label = "Critical Book Review (CBR)" if doc_type == "cbr" else "Critical Journal Review (CJR)"

        await status_msg.edit_text(
            f"✅ Dokumen teridentifikasi sebagai: *{doc_label}*\n"
            f"⏳ Sedang menyusun ulasan akademis mendalam dan membuat dokumen Word...\n"
            f"*(Proses ini membutuhkan waktu 15–40 detik, mohon tunggu sebentar)*",
            parse_mode="Markdown"
        )

        # Generate review
        provider = os.getenv("DEFAULT_PROVIDER", "groq")
        review_markdown = generate_review(
            document_text=text,
            doc_type=doc_type,
            metadata=metadata,
            provider=provider
        )

        # Extract identity from caption if user specified prodi, nama, etc.
        caption_text = update.message.caption or ""
        id_info = extract_identity_from_text(caption_text)

        # Format and save to Word docx
        docx_filename = save_review_to_docx(review_markdown, doc_type, file_name, identity_info=id_info)
        docx_path = os.path.join(WORKSPACE_DIR, docx_filename)

        await status_msg.edit_text(
            f"✨ *Ulasan {doc_label} Selesai!*\n"
            f"Mengirimkan file Word `{docx_filename}` ke Anda sekarang...",
            parse_mode="Markdown"
        )

        # Send Word Document (.docx) back to user
        with open(docx_path, "rb") as docx_file:
            await update.message.reply_document(
                document=docx_file,
                filename=docx_filename,
                caption=f"📄 Berkas Word: {docx_filename}\nFormat: Times New Roman 12pt, 1.5 Spasi, Tabel Identitas Rapi (Standar Akademik)."
            )

    except Exception as e:
        await status_msg.edit_text(f"❌ Terjadi kesalahan saat memproses ulasan:\n`{str(e)}`", parse_mode="Markdown")

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text.strip()
    from agent import run_agent_turn
    try:
        res = run_agent_turn(user_text, provider="groq")
        reply = res.get("reply", "")
        # Clean stray markdown asterisks for telegram
        if len(reply) > 4000:
            reply = reply[:4000] + "..."
        await update.message.reply_text(reply)
    except Exception as e:
        await update.message.reply_text(
            f"Halo! Saya adalah Bot Reviewer Akademik.\n"
            f"Kirimkan dokumen (*PDF* atau *DOCX*) untuk saya buatkan review otomatis CBR / CJR-nya ya!"
        )

def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        print("Error: TELEGRAM_BOT_TOKEN belum diset di .env")
        sys.exit(1)

    print(">> Menghubungkan ke Telegram Bot...")
    request = HTTPXRequest(connect_timeout=30.0, read_timeout=60.0)
    app = Application.builder().token(token).request(request).build()

    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    print(f">> Bot Telegram Aktif! (@akademik_cbr_cjr_bot)")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
