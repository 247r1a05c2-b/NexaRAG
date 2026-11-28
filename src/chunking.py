def chunk_documents(documents, chunk_size=900, overlap=150):
    if not isinstance(chunk_size, int) or chunk_size < 1:
        raise ValueError("chunk_size must be a positive integer.")
    if not isinstance(overlap, int) or overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be an integer between 0 and chunk_size - 1.")
    chunks = []
    for document in documents:
        text = " ".join(document["text"].split())
        start = 0
        while start < len(text):
            end = min(start + chunk_size, len(text))
            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append({"text": chunk_text, "source": document["source"], "page": document.get("page")})
            if end >= len(text):
                break
            start = end - overlap
    return chunks
