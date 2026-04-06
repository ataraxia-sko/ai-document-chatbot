def split_text(text: str, chunk_size: int = 800, overlap: int = 100) -> list[str]:
    chunks = []
    start = 0
    text_length = len(text)

    if chunk_size <= overlap:
        raise ValueError("chunk_size는 overlap보다 커야 합니다.")

    while start < text_length:
        end = start + chunk_size
        chunk = text[start:end]

        if chunk.strip():
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks