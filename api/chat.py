from fastapi import APIRouter
from pydantic import BaseModel
from rag.vectorstore import search_similar_documents

router = APIRouter()


class QuestionRequest(BaseModel):
    question: str


@router.post("/question")
def ask_question(req: QuestionRequest):
    results = search_similar_documents(req.question, top_k=3)

    return {
        "question": req.question,
        "results": results
    }