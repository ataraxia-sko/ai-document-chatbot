import os
import uuid

from fastapi import APIRouter, UploadFile, File, HTTPException
from pypdf import PdfReader

from rag.splitter import split_text
from rag.vectorstore import add_documents_to_vectorstore

router = APIRouter()

UPLOAD_DIR = "data/uploads"


def extract_pdf_text(file_path: str) -> str:
    reader = PdfReader(file_path)
    texts = []

    for page in reader.pages:
        text = page.extract_text()
        if text:
            texts.append(text)

    return "\n".join(texts)


## 비동기 함수로 선언 -> 파일읽기나 외부 요청같은 I/O작업에 적합
## UploadFile -> 업로드 파일 객체
## ... -> 필수값이라는뜻?
@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="파일명이 없습니다.")

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="PDF 파일만 업로드 가능합니다.")

    os.makedirs(UPLOAD_DIR, exist_ok=True)

    saved_filename = f"{uuid.uuid4()}_{file.filename}"
    saved_path = os.path.join(UPLOAD_DIR, saved_filename)

    content = await file.read()
    with open(saved_path, "wb") as buffer:
        buffer.write(content)

    extracted_text = extract_pdf_text(saved_path)

    if not extracted_text.strip():
        raise HTTPException(status_code=400, detail="PDF에서 텍스트를 추출하지 못했습니다.")

    chunks = split_text(extracted_text)

    if not chunks:
        raise HTTPException(status_code=400, detail="텍스트를 추출했지만 저장할 chunk가 없습니다.")

    vector_result = add_documents_to_vectorstore(chunks, saved_filename)

    return {
        "message": "파일 업로드, 텍스트 추출, chunk 분할, 벡터 저장 성공",
        "original_filename": file.filename,
        "saved_filename": saved_filename,
        "saved_path": saved_path,
        "text_length": len(extracted_text),
        "chunk_count": len(chunks),
        "vectorstore_result": vector_result,
        "chunk_preview": chunks[:3]
    }