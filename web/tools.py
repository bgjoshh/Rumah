import os
import math
import datetime
try:
    from ddgs import DDGS
except ImportError:
    from duckduckgo_search import DDGS

WORKSPACE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "workspace")
os.makedirs(WORKSPACE_DIR, exist_ok=True)

def search_web(query: str) -> str:
    """
    Search the internet for real-time information, news, documentation, or facts.
    Args:
        query: The search keywords or question to search on the web.
    Returns:
        Summary of search results from the web.
    """
    try:
        results = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=5):
                results.append(f"Title: {r.get('title')}\nURL: {r.get('href')}\nSnippet: {r.get('body')}\n")
        if not results:
            return "No web results found for this query."
        return "\n---\n".join(results)
    except Exception as e:
        return f"Error while searching the web: {str(e)}"

def calculate_math(expression: str) -> str:
    """
    Safely evaluate a mathematical calculation or formula (e.g. '125 * 45 / 3' or 'sqrt(144) + 12').
    Args:
        expression: The mathematical expression to evaluate.
    Returns:
        The numerical result of the calculation.
    """
    allowed_names = {
        k: v for k, v in math.__dict__.items() if not k.startswith("__")
    }
    allowed_names.update({"abs": abs, "round": round, "min": min, "max": max})
    try:
        clean_expr = expression.strip()
        # Security: basic check to prevent arbitrary execution
        for forbidden in ["import", "exec", "eval", "compile", "open", "__", "globals", "locals"]:
            if forbidden in clean_expr:
                return "Security Error: Prohibited operation in math expression."
        
        result = eval(clean_expr, {"__builtins__": {}}, allowed_names)
        return f"Result: {result}"
    except Exception as e:
        return f"Error evaluating expression: {str(e)}"

def get_current_time() -> str:
    """
    Get the current local date, time, and day of the week.
    Returns:
        Current formatted date and time.
    """
    now = datetime.datetime.now()
    return now.strftime("Current local time is %A, %Y-%m-%d %H:%M:%S")

def save_note_or_file(filename: str, content: str) -> str:
    """
    Save or write text, notes, code, or data into a file in the agent workspace.
    Args:
        filename: Name of the file (e.g., 'notes.txt', 'summary.md', 'code.py').
        content: The text content to write into the file.
    Returns:
        Status confirmation of file creation.
    """
    try:
        # Sanitize filename to prevent directory traversal
        safe_name = os.path.basename(filename)
        if not safe_name:
            return "Invalid filename provided."
        filepath = os.path.join(WORKSPACE_DIR, safe_name)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Successfully saved file: {safe_name} ({len(content)} characters)."
    except Exception as e:
        return f"Error writing file: {str(e)}"

def read_workspace_file(filename: str) -> str:
    """
    Read the contents of an existing file in the agent workspace.
    Args:
        filename: Name of the file to read.
    Returns:
        The content of the file.
    """
    try:
        safe_name = os.path.basename(filename)
        filepath = os.path.join(WORKSPACE_DIR, safe_name)
        if not os.path.exists(filepath):
            return f"File '{safe_name}' does not exist in workspace."
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {str(e)}"

def list_workspace_files() -> str:
    """
    List all files currently saved in the agent's workspace folder.
    Returns:
        List of filenames.
    """
    try:
        files = os.listdir(WORKSPACE_DIR)
        if not files:
            return "The workspace directory is currently empty."
        return "Files in workspace:\n" + "\n".join(f"- {f}" for f in files)
    except Exception as e:
        return f"Error listing workspace files: {str(e)}"

def review_document_file(filename: str) -> str:
    """
    Automatically review one or more documents (PDF, DOCX, or TXT).
    Supports single document review OR comparative review of 2-4 documents (separated by commas).
    Detects whether the files are Books (CBR) or Journal Articles (CJR),
    and exports a formatted Word (.docx) file with margin 4-3-3-3 to workspace.
    Args:
        filename: Name of file(s), e.g. 'cjr.docx' or 'buku1.pdf, buku2.pdf'
    Returns:
        The review summary and name of the generated Word file.
    """
    from doc_processor import extract_text_from_file, detect_document_type, save_review_to_docx, extract_identity_from_text
    from academic_agent import generate_review, generate_multi_review
    
    file_list = [f.strip() for f in re.split(r'[,;]+', filename) if f.strip()]
    if not file_list:
        return "Harap berikan minimal satu nama berkas untuk direview."

    # Extract identity info if embedded in request
    id_info = extract_identity_from_text(filename)

    # Multi-document mode
    if len(file_list) > 1:
        documents = []
        types_detected = []
        resolved_names = []

        for fn in file_list:
            clean_fn = fn.split()[0] if ' ' in fn and not os.path.exists(fn) else fn
            paths = [clean_fn, fn, os.path.join(WORKSPACE_DIR, clean_fn), os.path.join(WORKSPACE_DIR, fn), os.path.join(os.path.dirname(os.path.abspath(__file__)), clean_fn)]
            target = next((p for p in paths if os.path.exists(p) and os.path.isfile(p)), None)
            if not target:
                return f"Berkas '{fn}' tidak ditemukan di folder proyek ataupun workspace."
            
            txt, meta = extract_text_from_file(target)
            dtype = detect_document_type(txt, meta)
            documents.append({"text": txt, "metadata": meta})
            types_detected.append(dtype)
            resolved_names.append(os.path.basename(target))

        overall_type = "cbr" if types_detected.count("cbr") >= types_detected.count("cjr") else "cjr"
        label = "Critical Book Review (CBR) Komparatif" if overall_type == "cbr" else "Critical Journal Review (CJR) Komparatif"

        provider = os.getenv("DEFAULT_PROVIDER", "groq")
        review_text = generate_multi_review(
            documents=documents,
            doc_type=overall_type,
            provider=provider
        )

        prefix = "CBR_KOMPARATIF" if overall_type == "cbr" else "CJR_KOMPARATIF"
        b1 = os.path.splitext(resolved_names[0])[0][:12]
        b2 = os.path.splitext(resolved_names[1])[0][:12]
        combined_name = f"{prefix}_{b1}_vs_{b2}"
        docx_filename = save_review_to_docx(review_text, overall_type, combined_name, identity_info=id_info)

        return (
            f"✅ Berhasil membuat telaah komparatif {len(file_list)} berkas sebagai **{label}**.\n"
            f"📄 Berkas Word hasil komparasi telah disimpan: `{docx_filename}` di workspace.\n\n"
            f"{review_text}"
        )

    # Single-document mode
    single_file = file_list[0].split()[0] if ' ' in file_list[0] and not os.path.exists(file_list[0]) else file_list[0]
    paths_to_check = [
        single_file,
        os.path.join(WORKSPACE_DIR, single_file),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), single_file)
    ]
    target_path = next((p for p in paths_to_check if os.path.exists(p) and os.path.isfile(p)), None)
    if not target_path:
        return f"File '{single_file}' tidak ditemukan di folder proyek ataupun workspace."
        
    try:
        text, meta = extract_text_from_file(target_path)
        doc_type = detect_document_type(text, meta)
        
        provider = os.getenv("DEFAULT_PROVIDER", "groq")
        review_text = generate_review(
            document_text=text,
            doc_type=doc_type,
            metadata=meta,
            provider=provider
        )
        
        docx_filename = save_review_to_docx(review_text, doc_type, os.path.basename(target_path), identity_info=id_info)
        label = "Critical Book Review (CBR)" if doc_type == "cbr" else "Critical Journal Review (CJR)"
        
        return (
            f"✅ Berhasil mengidentifikasi dokumen sebagai **{label}**.\n"
            f"📄 Berkas Word telah dibuat dan disimpan: `{docx_filename}` di folder workspace.\n\n"
            f"{review_text}"
        )
    except Exception as e:
        return f"Gagal memproses review dokumen: {str(e)}"

# Registry of callable tools
AVAILABLE_TOOLS = [
    search_web,
    calculate_math,
    get_current_time,
    save_note_or_file,
    read_workspace_file,
    list_workspace_files,
    review_document_file,
]

TOOL_MAP = {func.__name__: func for func in AVAILABLE_TOOLS}

# Tool schema format for Groq / OpenAI
OPENAI_TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": "Search the internet for real-time information, news, documentation, or facts.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search keywords or question to search on the web."
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_math",
            "description": "Safely evaluate a mathematical calculation or formula (e.g. '125 * 45 / 3' or 'sqrt(144) + 12').",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "The mathematical expression to evaluate."
                    }
                },
                "required": ["expression"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current local date, time, and day of the week.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "save_note_or_file",
            "description": "Save or write text, notes, code, or data into a file in the agent workspace.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {
                        "type": "string",
                        "description": "Name of the file (e.g., 'notes.txt', 'summary.md', 'code.py')."
                    },
                    "content": {
                        "type": "string",
                        "description": "The text content to write into the file."
                    }
                },
                "required": ["filename", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_workspace_file",
            "description": "Read the contents of an existing file in the agent workspace.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {
                        "type": "string",
                        "description": "Name of the file to read."
                    }
                },
                "required": ["filename"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_workspace_files",
            "description": "List all files currently saved in the agent workspace folder.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "review_document_file",
            "description": "Automatically review a document (PDF, DOCX, or TXT). Detects whether it is a Book or a Journal Article, generates a complete CBR or CJR, and exports it to a Word (.docx) file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {
                        "type": "string",
                        "description": "The filename to review (e.g. 'cbr.pdf', 'cjr.docx', or a file in workspace)."
                    }
                },
                "required": ["filename"]
            }
        }
    }
]
