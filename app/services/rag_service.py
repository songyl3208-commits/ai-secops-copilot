from pathlib import Path
from typing import List, Dict, Any, Optional

import numpy as np
from sentence_transformers import SentenceTransformer

from app.core.config import settings


embed_model = SentenceTransformer(settings.EMBED_MODEL_NAME)

_CHUNKS_CACHE: Optional[List[Dict[str, str]]] = None
_EMBEDDINGS_CACHE: Optional[np.ndarray] = None


def read_kb_files() -> List[Dict[str, str]]:
    kb_dir = Path(settings.KB_DIR)
    docs = []

    if not kb_dir.exists():
        return docs

    for file_path in kb_dir.glob("*.txt"):
        text = file_path.read_text(encoding="utf-8").strip()
        if text:
            docs.append({
                "source": file_path.name,
                "text": text
            })

    return docs


def chunk_text(text: str, chunk_size: int = 220, overlap: int = 40) -> List[str]:
    chunks = []
    start = 0
    text = text.strip()

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += max(1, chunk_size - overlap)

    return chunks


def build_chunks() -> List[Dict[str, str]]:
    docs = read_kb_files()
    all_chunks = []

    for doc in docs:
        chunks = chunk_text(doc["text"])
        for idx, chunk in enumerate(chunks):
            all_chunks.append({
                "source": doc["source"],
                "chunk_id": f'{doc["source"]}#{idx}',
                "text": chunk
            })

    return all_chunks


def build_index(force_reload: bool = False):
    global _CHUNKS_CACHE, _EMBEDDINGS_CACHE

    if _CHUNKS_CACHE is not None and _EMBEDDINGS_CACHE is not None and not force_reload:
        return _CHUNKS_CACHE, _EMBEDDINGS_CACHE

    chunks = build_chunks()

    if not chunks:
        _CHUNKS_CACHE = []
        _EMBEDDINGS_CACHE = np.array([])
        return _CHUNKS_CACHE, _EMBEDDINGS_CACHE

    corpus_texts = [item["text"] for item in chunks]

    embeddings = embed_model.encode_document(
        corpus_texts,
        normalize_embeddings=True
    )

    _CHUNKS_CACHE = chunks
    _EMBEDDINGS_CACHE = embeddings

    return _CHUNKS_CACHE, _EMBEDDINGS_CACHE


def retrieve_relevant_chunks(
    query: str,
    top_k: int = None,
    min_score: float = None,
    score_gap: float = None
) -> List[Dict[str, Any]]:
    top_k = top_k or settings.RAG_TOP_K
    min_score = min_score if min_score is not None else settings.RAG_MIN_SCORE
    score_gap = score_gap if score_gap is not None else settings.RAG_SCORE_GAP

    chunks, doc_embeddings = build_index()

    if not chunks or doc_embeddings.size == 0:
        return []

    query_embedding = embed_model.encode_query(
        [query],
        normalize_embeddings=True
    )[0]

    scores = np.dot(doc_embeddings, query_embedding)
    ranked_idx = np.argsort(scores)[::-1]

    if len(ranked_idx) == 0:
        return []

    best_score = float(scores[ranked_idx[0]])

    results = []

    for idx in ranked_idx:
        score = float(scores[idx])

        if score < min_score:
            continue

        if best_score - score > score_gap:
            continue

        item = chunks[idx].copy()
        item["score"] = score
        results.append(item)

        if len(results) >= top_k:
            break

    return results


def reload_kb_index():
    return build_index(force_reload=True)