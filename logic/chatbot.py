import os
import docx2txt
import pptx
import fitz  # PyMuPDF
import pandas as pd
from werkzeug.utils import secure_filename

UPLOAD_FOLDER = "uploads"
CONTEXT_FILE = "logic/context.txt"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(os.path.dirname(CONTEXT_FILE), exist_ok=True)


def ingest_file(file_or_link, input_type="file"):
    """
    Ingest file or link and extract text content.
    Supports PDF, DOCX, PPTX, TXT, CSV, XLSX.
    """
    if input_type == "link":
        # TODO: Add scraping logic if needed
        text = f"Downloaded and processed link: {file_or_link}"
    else:
        filename = secure_filename(file_or_link.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file_or_link.save(filepath)

        ext = filename.lower().split(".")[-1]

        if ext == "pdf":
            text = extract_pdf(filepath)
        elif ext == "docx":
            text = docx2txt.process(filepath)
        elif ext == "pptx":
            text = extract_pptx(filepath)
        elif ext in ["txt", "md"]:
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
        elif ext in ["csv", "xlsx"]:
            text = extract_table_file(filepath)
        else:
            raise RuntimeError(f"Unsupported file type: {ext}")

    # Save context for later use
    with open(CONTEXT_FILE, "w", encoding="utf-8") as f:
        f.write(text)

    return text


def extract_pdf(filepath):
    """Extract text from PDF using PyMuPDF."""
    text = ""
    with fitz.open(filepath) as doc:
        for page in doc:
            text += page.get_text("text") + "\n"
    return text


def extract_pptx(filepath):
    """Extract text from PowerPoint file."""
    prs = pptx.Presentation(filepath)
    text_runs = []
    for slide in prs.slides:
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text_runs.append(shape.text)
    return "\n".join(text_runs)


def extract_table_file(filepath):
    """Extract text from CSV/Excel."""
    try:
        df = pd.read_excel(filepath)
    except Exception:
        df = pd.read_csv(filepath)
    return df.to_string(index=False)


def get_context():
    """Return stored context from ingested file."""
    if os.path.exists(CONTEXT_FILE):
        with open(CONTEXT_FILE, "r", encoding="utf-8") as f:
            return f.read()
    return ""


def process_user_query(query, context=None):
    """
    Process the user query against the ingested data.
    Currently: simple placeholder → echoes user query with context.
    Later: connect to OpenAI, LLaMA, or RAG pipeline.
    """
    if not context.strip():
        return "Please upload a file or provide a link first."

    response = f"User asked: {query}\n\nContext snippet:\n{context[:500]}..."
    return response
