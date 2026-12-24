import os
import shutil
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import uvicorn
from dotenv import load_dotenv, set_key

from agent import run_agent_turn
from tools import AVAILABLE_TOOLS, WORKSPACE_DIR
from doc_processor import extract_text_from_file, detect_document_type, save_review_to_docx
from academic_agent import generate_review, generate_multi_review

load_dotenv()

app = FastAPI(title="AI Agent Web Studio")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

PROVIDER_MODELS = {
    "groq": [
        {"id": "openai/gpt-oss-120b", "name": "GPT-OSS 120B (Sangat Cerdas & Akurat)"},
        {"id": "openai/gpt-oss-20b", "name": "GPT-OSS 20B (Cepat & Ringan)"},
        {"id": "qwen/qwen3.8-27b", "name": "Qwen 3.8 27B"}
    ],
    "gemini": [
        {"id": "gemini-2.5-flash", "name": "Gemini 2.5 Flash (Terbaru & Cepat)"},
        {"id": "gemini-2.0-flash", "name": "Gemini 2.0 Flash"},
        {"id": "gemini-1.5-pro", "name": "Gemini 1.5 Pro"}
    ]
}

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    message: str
    history: Optional[List[ChatMessage]] = []
    api_key: Optional[str] = None
    provider: Optional[str] = "groq"
    model: Optional[str] = None

class SetKeyRequest(BaseModel):
    provider: str
    api_key: str

def mask_key(k: str) -> str:
    if not k or "your_" in k:
        return ""
    return k[:4] + "..." + k[-4:] if len(k) > 8 else "***"

@app.get("/api/config")
def get_config():
    groq_key = os.getenv("GROQ_API_KEY", "")
    gemini_key = os.getenv("GEMINI_API_KEY", "")
    
    has_groq = bool(groq_key and "your_" not in groq_key)
    has_gemini = bool(gemini_key and "your_" not in gemini_key)
    
    return {
        "providers": {
            "groq": {
                "has_key": has_groq,
                "masked_key": mask_key(groq_key),
                "models": PROVIDER_MODELS["groq"]
            },
            "gemini": {
                "has_key": has_gemini,
                "masked_key": mask_key(gemini_key),
                "models": PROVIDER_MODELS["gemini"]
            }
        },
        "default_provider": "groq" if has_groq or not has_gemini else "gemini"
    }

@app.post("/api/set-key")
def save_api_key(req: SetKeyRequest):
    provider = req.provider.lower()
    new_key = req.api_key.strip()
    if not new_key:
        raise HTTPException(status_code=400, detail="API Key cannot be empty.")
    
    env_var_name = "GROQ_API_KEY" if provider == "groq" else "GEMINI_API_KEY"
    env_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    
    if not os.path.exists(env_file):
        with open(env_file, "w", encoding="utf-8") as f:
            f.write(f"{env_var_name}={new_key}\nPORT=8000\n")
    else:
        set_key(env_file, env_var_name, new_key)
    
    os.environ[env_var_name] = new_key
    return {"status": "success", "message": f"{provider.capitalize()} API Key saved successfully."}

@app.get("/api/tools")
def get_tools():
    tool_list = []
    for tool in AVAILABLE_TOOLS:
        tool_list.append({
            "name": tool.__name__,
            "description": (tool.__doc__ or "").strip().split("\n")[0]
        })
    return {"tools": tool_list}

@app.get("/api/workspace")
def get_workspace():
    try:
        files = os.listdir(WORKSPACE_DIR)
        file_details = []
        for f in files:
            path = os.path.join(WORKSPACE_DIR, f)
            if os.path.isfile(path):
                file_details.append({
                    "name": f,
                    "size": os.path.getsize(path)
                })
        return {"files": file_details}
    except Exception as e:
        return {"files": [], "error": str(e)}

@app.get("/api/workspace/{filename}")
def get_file_content(filename: str):
    safe_name = os.path.basename(filename)
    path = os.path.join(WORKSPACE_DIR, safe_name)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="File not found")
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return {"filename": safe_name, "content": f.read()}

@app.post("/api/chat")
def chat(req: ChatRequest):
    try:
        history_dicts = [{"role": m.role, "content": m.content} for m in req.history] if req.history else []
        result = run_agent_turn(
            user_message=req.message,
            conversation_history=history_dicts,
            api_key=req.api_key,
            provider=req.provider or "groq",
            model_name=req.model
        )
        return result
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/upload-and-review")
async def upload_and_review(
    files: List[UploadFile] = File(...),
    provider: Optional[str] = Form("groq"),
    model: Optional[str] = Form(None),
    nama: Optional[str] = Form(None),
    nim: Optional[str] = Form(None),
    kelas: Optional[str] = Form(None),
    dosen: Optional[str] = Form(None),
    prodi: Optional[str] = Form(None),
    jurusan: Optional[str] = Form(None),
    fakultas: Optional[str] = Form(None),
    universitas: Optional[str] = Form(None),
    tahun: Optional[str] = Form(None)
):
    try:
        if not files:
            raise HTTPException(status_code=400, detail="Tidak ada berkas yang diunggah.")

        raw_id = {
            "nama": nama, "nim": nim, "kelas": kelas, "dosen": dosen,
            "prodi": prodi, "jurusan": jurusan, "fakultas": fakultas,
            "universitas": universitas, "tahun": tahun
        }
        identity_info = {k: v.strip() for k, v in raw_id.items() if v and v.strip()}

        # Single Document Review
        if len(files) == 1:
            file = files[0]
            safe_filename = os.path.basename(file.filename)
            dest_path = os.path.join(WORKSPACE_DIR, safe_filename)
            with open(dest_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
                
            text, metadata = extract_text_from_file(dest_path)
            doc_type = detect_document_type(text, metadata)
            
            review_markdown = generate_review(
                document_text=text,
                doc_type=doc_type,
                metadata=metadata,
                provider=provider or "groq",
                model_name=model
            )
            
            docx_filename = save_review_to_docx(review_markdown, doc_type, safe_filename, identity_info=identity_info)
            
            return {
                "status": "success",
                "is_multi": False,
                "doc_type": doc_type,
                "doc_label": "Critical Book Review (CBR)" if doc_type == "cbr" else "Critical Journal Review (CJR)",
                "filename": safe_filename,
                "docx_filename": docx_filename,
                "review_markdown": review_markdown,
                "metadata": metadata
            }

        # Multi-Document Comparative Review (2 or more documents)
        else:
            documents = []
            types_detected = []
            file_names = []

            for f in files:
                safe_name = os.path.basename(f.filename)
                dest = os.path.join(WORKSPACE_DIR, safe_name)
                with open(dest, "wb") as buf:
                    shutil.copyfileobj(f.file, buf)

                txt, meta = extract_text_from_file(dest)
                dtype = detect_document_type(txt, meta)
                documents.append({"text": txt, "metadata": meta})
                types_detected.append(dtype)
                file_names.append(safe_name)

            # Determine dominant type
            cbr_count = types_detected.count("cbr")
            cjr_count = types_detected.count("cjr")
            overall_type = "cbr" if cbr_count >= cjr_count else "cjr"
            doc_label = "Critical Book Review (CBR) Komparatif" if overall_type == "cbr" else "Critical Journal Review (CJR) Komparatif"

            review_markdown = generate_multi_review(
                documents=documents,
                doc_type=overall_type,
                provider=provider or "groq",
                model_name=model
            )

            # Combined output filename
            prefix = "CBR_KOMPARATIF" if overall_type == "cbr" else "CJR_KOMPARATIF"
            base1 = os.path.splitext(file_names[0])[0][:12]
            base2 = os.path.splitext(file_names[1])[0][:12]
            combined_name = f"{prefix}_{base1}_vs_{base2}"
            docx_filename = save_review_to_docx(review_markdown, overall_type, combined_name, identity_info=identity_info)

            return {
                "status": "success",
                "is_multi": True,
                "doc_count": len(files),
                "doc_type": overall_type,
                "doc_label": doc_label,
                "filenames": file_names,
                "docx_filename": docx_filename,
                "review_markdown": review_markdown,
                "metadata": {"files": file_names, "total_docs": len(files)}
            }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal memproses ulasan: {str(e)}")

@app.get("/api/download/{filename}")
def download_file(filename: str):
    safe_name = os.path.basename(filename)
    path = os.path.join(WORKSPACE_DIR, safe_name)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="File tidak ditemukan")
    return FileResponse(
        path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=safe_name
    )

# Mount static files
static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
os.makedirs(static_dir, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/")
def index():
    return FileResponse(os.path.join(static_dir, "index.html"))

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    print(f">> AI Agent Server running at http://localhost:{port}")
    uvicorn.run("app:app", host="127.0.0.1", port=port, reload=True)
