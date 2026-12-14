
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, UploadFile, File, HTTPException

from backend.pdf_loader import load_pdf


app = FastAPI(
    title="DocuMind AI",
    description="Document Intelligence Platform",
    version="1.0.0"
)

UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 50* 1024 * 1024  # 10 MB


@app.get("/")
def home():
    return {"message": "Welcome to DocuMind AI API"}


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    # Validate file extension
    if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    # Read uploaded file
    contents = await file.read()

    # Validate file size
    if len(contents) == 0:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")

    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size must not exceed 50 MB."
        )

    # Generate a unique filename
    saved_filename = f"{uuid4().hex}.pdf"
    file_path = UPLOAD_DIR / saved_filename

    try:
        # Save PDF
        file_path.write_bytes(contents)

        # Extract page-wise content
        documents = load_pdf(str(file_path))

        # Prepare response
        pages = []

        for document in documents:
            pages.append({
                "page_number": document.metadata.get("page", 0) + 1,
                "text": document.page_content
            })

        return {
            "message": "PDF uploaded and processed successfully.",
            "filename": file.filename,
            "total_pages": len(pages),
            "pages": pages
        }

    except Exception as error:
        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail=f"Error processing PDF: {str(error)}"
        )

    finally:
        await file.close()
