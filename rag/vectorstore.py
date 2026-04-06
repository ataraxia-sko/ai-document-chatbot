import json
import os
from collections import Counter

DATA_PATH = "data/vector_store.json"


def _load_store() -> list[dict]:
    if not os.path.exists(DATA_PATH):
        return []

    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_store(data: list[dict]) -> None:
    os.makedirs("data", exist_ok=True)
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def add_documents_to_vectorstore(chunks: list[str], source: str):
    store = _load_store()

    for i, chunk in enumerate(chunks):
        store.append({
            "id": f"{source}-{i}",
            "source": source,
            "chunk_index": i,
            "document": chunk
        })

    _save_store(store)

    return {
        "stored_count": len(chunks),
        "source": source,
        "total_count": len(store)
    }


def _tokenize(text: str) -> list[str]:
    text = text.lower()
    for ch in [".", ",", "!", "?", "\n", "\r", "\t", "(", ")", "[", "]", "{", "}", ":", ";", "\"", "'"]:
        text = text.replace(ch, " ")
    return [token for token in text.split() if token]


def _score(question: str, document: str) -> int:
    q_tokens = _tokenize(question)
    d_tokens = _tokenize(document)

    q_counter = Counter(q_tokens)
    d_counter = Counter(d_tokens)

    score = 0
    for token, count in q_counter.items():
        score += min(count, d_counter.get(token, 0))

    return score


def search_similar_documents(question: str, top_k: int = 3):
    store = _load_store()
    if not store:
        return []

    scored = []
    for item in store:
        score = _score(question, item["document"])
        scored.append({
            "score": score,
            "source": item["source"],
            "chunk_index": item["chunk_index"],
            "document": item["document"]
        })

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_k]