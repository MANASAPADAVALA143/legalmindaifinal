from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

import chromadb
from chromadb.config import Settings as ChromaSettings
from sentence_transformers import SentenceTransformer

from ..core.config import settings

logger = logging.getLogger(__name__)

UAE_COLLECTION_NAME = "uae_legal_kb"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

_model: Optional[SentenceTransformer] = None
_client: Optional[chromadb.PersistentClient] = None


def get_embedding_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL)
    return _model


def get_chroma_client() -> chromadb.PersistentClient:
    global _client
    if _client is None:
        persist_dir = Path(settings.CHROMA_PERSIST_DIR)
        persist_dir.mkdir(parents=True, exist_ok=True)
        _client = chromadb.PersistentClient(
            path=str(persist_dir),
            settings=ChromaSettings(anonymized_telemetry=False),
        )
    return _client


def get_uae_collection():
    client = get_chroma_client()
    return client.get_or_create_collection(
        name=UAE_COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


def embed_texts(texts: List[str]) -> List[List[float]]:
    model = get_embedding_model()
    return model.encode(texts, show_progress_bar=False).tolist()


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 150) -> List[str]:
    text = text.strip()
    if not text:
        return []
    chunks: List[str] = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        if end >= len(text):
            break
        start = end - overlap
    return chunks


def query_uae_kb(query: str, n_results: int = 8) -> List[Dict[str, Any]]:
    collection = get_uae_collection()
    embedding = embed_texts([query])[0]
    result = collection.query(
        query_embeddings=[embedding],
        n_results=n_results,
        include=["documents", "metadatas", "distances"],
    )
    rows: List[Dict[str, Any]] = []
    docs = result.get("documents") or [[]]
    metas = result.get("metadatas") or [[]]
    for doc, meta in zip(docs[0], metas[0]):
        meta = meta or {}
        rows.append(
            {
                "text": doc,
                "jurisdiction": meta.get("jurisdiction", ""),
                "law_type": meta.get("law_type", ""),
                "doc_name": meta.get("doc_name", ""),
                "effective_date": meta.get("effective_date", ""),
                "source_url": meta.get("source_url", ""),
            }
        )
    return rows


def collection_stats() -> Dict[str, Any]:
    collection = get_uae_collection()
    return {"name": UAE_COLLECTION_NAME, "count": collection.count()}
