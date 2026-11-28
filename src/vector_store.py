import hashlib
import os
from datetime import datetime, timezone
from pathlib import Path

import chromadb

from src.embeddings import embed_texts

DB_PATH = str(Path(os.getenv("NEXARAG_CHROMA_PATH", "data/chroma")).expanduser())
COLLECTION_NAME = os.getenv("NEXARAG_COLLECTION_NAME", "nexarag_documents")
Path(DB_PATH).mkdir(parents=True, exist_ok=True)
_client = chromadb.PersistentClient(path=DB_PATH)


def get_collection():
    return _client.get_or_create_collection(name=COLLECTION_NAME, metadata={"hnsw:space": "cosine"})


def reset_collection():
    try:
        _client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass


def add_chunks(chunks):
    collection = get_collection()
    if not chunks:
        return 0
    existing_ids = set(collection.get(include=[]).get("ids", []))
    new_chunks, ids = [], []
    for chunk in chunks:
        text = str(chunk.get("text", "")).strip()
        source = str(chunk.get("source", "")).strip()
        if not text or not source:
            continue
        chunk_id = "chunk-" + hashlib.sha256(f"{source}::{chunk.get('page', 0)}::{text}".encode("utf-8")).hexdigest()
        if chunk_id not in existing_ids:
            normalized = dict(chunk)
            normalized.update({"text": text, "source": source})
            new_chunks.append(normalized)
            ids.append(chunk_id)
    if not new_chunks:
        return 0
    embeddings = embed_texts([chunk["text"] for chunk in new_chunks])
    now = datetime.now(timezone.utc).isoformat()
    metadatas = [{"source": c["source"], "page": c.get("page") or 0, "method": c.get("method", "text"), "added_at": now, "status": "active"} for c in new_chunks]
    collection.add(ids=ids, documents=[c["text"] for c in new_chunks], embeddings=embeddings, metadatas=metadatas)
    return len(new_chunks)


def search(query, top_k=10):
    if not isinstance(query, str) or not query.strip():
        return []
    if not isinstance(top_k, int) or top_k < 1:
        raise ValueError("top_k must be a positive integer.")
    collection = get_collection()
    count = collection.count()
    if count == 0:
        return []
    results = collection.query(query_embeddings=[embed_texts([query])[0]], n_results=min(top_k * 2, count), include=["documents", "metadatas", "distances"])
    items = []
    for i, document in enumerate(results["documents"][0]):
        metadata = results["metadatas"][0][i]
        if metadata.get("status", "active") == "quarantined":
            continue
        items.append({"text": document, "source": metadata.get("source", "Unknown"), "page": metadata.get("page", 0), "method": metadata.get("method", "text"), "added_at": metadata.get("added_at", ""), "status": metadata.get("status", "active"), "score": round(max(0.0, 1.0 - float(results["distances"][0][i])), 4)})
        if len(items) >= top_k:
            break
    return items


def get_all_chunks(limit=40):
    if limit < 1:
        return []
    collection = get_collection()
    count = collection.count()
    if count == 0:
        return []
    result = collection.get(limit=min(limit, count), include=["documents", "metadatas"])
    return [{"id": result["ids"][i], "text": result["documents"][i], "source": result["metadatas"][i].get("source", "Unknown"), "page": result["metadatas"][i].get("page", 0), "method": result["metadatas"][i].get("method", "text"), "added_at": result["metadatas"][i].get("added_at", ""), "status": result["metadatas"][i].get("status", "active")} for i in range(len(result["documents"]))]


def set_chunk_status(chunk_id, status, **extra_metadata):
    collection = get_collection()
    result = collection.get(ids=[chunk_id], include=["metadatas"])
    if not result.get("ids"):
        return False
    metadata = dict(result["metadatas"][0] or {})
    metadata.update({"status": status, **extra_metadata})
    collection.update(ids=[chunk_id], metadatas=[metadata])
    return True


def get_documents():
    collection = get_collection()
    if collection.count() == 0:
        return []
    result = collection.get(include=["metadatas"])
    docs = {}
    for metadata in result["metadatas"]:
        source = metadata.get("source", "Unknown")
        entry = docs.setdefault(source, {"source": source, "chunks": 0, "pages": set(), "methods": set(), "added_at": metadata.get("added_at", ""), "quarantined": 0})
        entry["chunks"] += 1
        if metadata.get("status") == "quarantined":
            entry["quarantined"] += 1
        if metadata.get("page", 0):
            entry["pages"].add(metadata["page"])
        entry["methods"].add(metadata.get("method", "text"))
    return [{"source": v["source"], "chunks": v["chunks"], "pages": len(v["pages"]), "methods": ", ".join(sorted(v["methods"])), "added_at": v["added_at"], "quarantined": v["quarantined"]} for v in docs.values()]


def delete_source(source):
    get_collection().delete(where={"source": source})


def get_stats():
    collection = get_collection()
    docs = get_documents()
    quarantined = sum(item["quarantined"] for item in docs)
    return {"chunks": collection.count() - quarantined, "documents": len(docs), "quarantined": quarantined}
