
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel, Field
from typing import Literal

from backend.pdf_loader import load_pdf
from backend.text_splitter import split_documents
from backend.vector_store import add_documents
from backend.rag_chain import answer_question


app = FastAPI(
    title="DocuMind AI",
    description="Document Intelligence Platform",
    version="1.0.0"
)

UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 50 * 1024 * 1024


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class QuestionRequest(BaseModel):
    question: str
    document_id: str
    chat_history: list[ChatMessage] = Field(default_factory=list)


@app.get("/")
def home():
    return {"message": "Welcome to DocuMind AI API"}


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    contents = await file.read()

    if not contents:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size must not exceed 50 MB."
        )

    document_id = str(uuid4())

    saved_filename = f"{document_id}.pdf"
    file_path = UPLOAD_DIR / saved_filename

    try:
        file_path.write_bytes(contents)

        documents = load_pdf(str(file_path))

        chunks = split_documents(documents)

        # Attach document information to every chunk
        for chunk in chunks:
            chunk.metadata["document_id"] = document_id
            chunk.metadata["document_name"] = file.filename

        add_documents(chunks)

        return {
            "message": "PDF uploaded and processed successfully.",
            "document_id": document_id,
            "filename": file.filename,
            "total_pages": len(documents),
            "total_chunks": len(chunks)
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
            chat_history,
            request.document_id
        )

        return {
            "question": question,
            "document_id": request.document_id,
            "rewritten_question": result["rewritten_question"],
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating answer: {str(error)}"
        )
