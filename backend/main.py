
from pathlib import Path
from uuid import uuid4
from backend.text_splitter import split_documents
from backend.vector_store import add_documents
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from backend.rag_chain import answer_question
from backend.pdf_loader import load_pdf
from typing import Literal
from pydantic import BaseModel
from pydantic import BaseModel, Field

app = FastAPI(
    title="DocuMind AI",
    description="Document Intelligence Platform",
    version="1.0.0"
)
class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class QuestionRequest(BaseModel):
    question: str
    chat_history: list[ChatMessage] = Field(default_factory=list)
UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 50* 1024 * 1024  # 50 MB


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

       # Step 1: Extract page-wise content
        documents = load_pdf(str(file_path))

        # Step 2: Split documents into smaller chunks
        chunks = split_documents(documents)

        # Step 3: Generate embeddings and store chunks in ChromaDB
        add_documents(chunks)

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
            "total_chunks": len(chunks),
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
@app.post("/ask")
def ask_question(request: QuestionRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    chat_history = [
        message.model_dump()
        for message in request.chat_history[-6:]
    ]

    try:
        result = answer_question(
            question,
            chat_history
        )

        return {
            "question": question,
            "rewritten_question": result["rewritten_question"],
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating answer: {str(error)}"
        )