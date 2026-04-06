from fastapi import FastAPI
from api.document import router as document_router
from api.chat import router as chat_router

## FastAPI를 사용하겠다
app = FastAPI(
    title="AI Document Chatbot",
    description="PDF 업로드 → 텍스트 추출 → Chunk 분할 → 로컬 저장 → 검색",
    version="1.0.0"
)

## document.py에 정의한 API들을 /documents 아래로 묶어서 등록한다
app.include_router(document_router, prefix="/documents", tags=["documents"])
app.include_router(chat_router, prefix="/chat", tags=["chat"])


@app.get("/")
def home():
    return {"message": "AI Document Chatbot Server Running"}