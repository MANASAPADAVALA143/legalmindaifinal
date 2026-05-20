#!/usr/bin/env python3
"""
Legal Knowledge Base Ingestion Script

Modes:
    python scripts/ingest_legal_kb.py                    # Pinecone markdown KB (default)
    python scripts/ingest_legal_kb.py --mode uae         # ChromaDB UAE PDF laws
    python scripts/ingest_legal_kb.py --mode us          # Pinecone, namespace us
    python scripts/ingest_legal_kb.py --mode india       # Pinecone, namespace india
"""

import argparse
import asyncio
import logging
import sys
import uuid
from pathlib import Path
from typing import Any, Dict, List

sys.path.insert(0, str(Path(__file__).parent.parent))

import pdfplumber

from app.core.config import settings
from app.services.chroma_uae import (
    chunk_text,
    collection_stats,
    embed_texts,
    get_uae_collection,
)
from app.services.rag_service import RAGService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

UAE_LAW_SOURCES: Dict[str, Dict[str, str]] = {
    "DIFC_Contract_Law.pdf": {
        "jurisdiction": "DIFC",
        "law_type": "Contract",
        "doc_name": "DIFC Contract Law No.6 2004",
        "effective_date": "2004",
        "source_url": "https://www.difclaw.org",
    },
    "DIFC_Employment_Law.pdf": {
        "jurisdiction": "DIFC",
        "law_type": "Employment",
        "doc_name": "DIFC Employment Law",
        "effective_date": "",
        "source_url": "https://www.difclaw.org",
    },
    "DIFC_Court_Rules.pdf": {
        "jurisdiction": "DIFC",
        "law_type": "Procedural",
        "doc_name": "DIFC Court Rules",
        "effective_date": "",
        "source_url": "https://www.difc.ae/wps/portal/difc/home/courts",
    },
    "ADGM_Commercial_Licensing.pdf": {
        "jurisdiction": "ADGM",
        "law_type": "Commercial",
        "doc_name": "ADGM Commercial Licensing Regulations",
        "effective_date": "",
        "source_url": "https://www.adgm.com/en/setting-up",
    },
    "ADGM_Arbitration_Rules.pdf": {
        "jurisdiction": "ADGM",
        "law_type": "Arbitration",
        "doc_name": "ADGM Arbitration Regulations",
        "effective_date": "",
        "source_url": "https://www.adgm.com",
    },
    "UAE_Commercial_Companies_Law.pdf": {
        "jurisdiction": "UAE_Federal",
        "law_type": "Commercial",
        "doc_name": "UAE Commercial Companies Law (CCL)",
        "effective_date": "",
        "source_url": "https://uaelegislation.gov.ae",
    },
    "UAE_Labour_Law.pdf": {
        "jurisdiction": "UAE_Federal",
        "law_type": "Labour",
        "doc_name": "UAE Labour Law",
        "effective_date": "",
        "source_url": "https://uaelegislation.gov.ae",
    },
}

DEFAULT_UAE_META: Dict[str, str] = {
    "jurisdiction": "UAE_Federal",
    "law_type": "Commercial",
    "doc_name": "Unknown UAE Document",
    "effective_date": "",
    "source_url": "",
}


async def load_markdown_file(file_path: Path) -> str:
    """Load text content from a markdown file."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        logger.error("Error reading %s: %s", file_path, e)
        raise


async def ingest_knowledge_base(
    base_path: Path = None,
    namespace: str = "public",
) -> None:
    """Ingest all markdown files from the knowledge base directory into Pinecone."""
    if base_path is None:
        base_path = Path(__file__).parent.parent / "knowledge_base" / "legal"

    if not base_path.exists():
        logger.error("Knowledge base directory not found: %s", base_path)
        return

    md_files = list(base_path.rglob("*.md"))

    if not md_files:
        logger.warning("No markdown files found in %s", base_path)
        return

    logger.info("Found %s documents to ingest", len(md_files))
    logger.info("Using namespace: %s", namespace)

    rag_service = RAGService()
    total_chunks = 0

    for idx, file_path in enumerate(md_files, start=1):
        try:
            logger.info("\n[%s/%s] Processing: %s", idx, len(md_files), file_path.name)

            text = await load_markdown_file(file_path)

            if not text.strip():
                logger.warning("Skipping empty file: %s", file_path.name)
                continue

            title = file_path.stem.replace("_", " ").title()
            first_line = text.split("\n")[0].strip()
            if first_line.startswith("#"):
                title = first_line.lstrip("#").strip()

            metadata: Dict[str, Any] = {
                "source": "knowledge_base",
                "file_path": str(file_path.relative_to(base_path)),
                "file_name": file_path.name,
                "file_type": "markdown",
                "category": file_path.parent.name if file_path.parent != base_path else "root",
            }

            chunks = await rag_service.index_document(
                firm_namespace=namespace,
                document_id=idx,
                title=title,
                text=text,
                metadata=metadata,
            )

            total_chunks += chunks
            logger.info("Indexed: %s (%s chunks)", file_path.name, chunks)

        except Exception as e:
            logger.error("Error processing %s: %s", file_path.name, e, exc_info=True)

    logger.info("\n%s", "=" * 50)
    logger.info("Ingestion successful!")
    logger.info("   Documents: %s", len(md_files))
    logger.info("   Total chunks: %s", total_chunks)
    logger.info("   Namespace: %s", namespace)
    logger.info("%s", "=" * 50)


def extract_pdf_text(file_path: Path) -> str:
    parts: List[str] = []
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                parts.append(page_text)
    return "\n\n".join(parts)


def ingest_uae_laws(directory: str) -> None:
    """
    Ingest UAE PDFs into ChromaDB collection 'uae_legal_kb'.
    Chunk size 800, overlap 150, batch insert 50.
    """
    base = Path(directory)
    if not base.exists():
        logger.error("UAE law directory not found: %s", base)
        return

    pdf_files = sorted(base.glob("*.pdf"))
    if not pdf_files:
        logger.warning("No PDF files found in %s", base)
        return

    collection = get_uae_collection()
    total_chunks = 0
    docs_ingested = 0

    for pdf_path in pdf_files:
        meta = UAE_LAW_SOURCES.get(pdf_path.name, {**DEFAULT_UAE_META, "doc_name": pdf_path.stem})
        doc_name = meta["doc_name"]

        try:
            text = extract_pdf_text(pdf_path)
        except Exception as e:
            logger.error("Failed to extract %s: %s", pdf_path.name, e)
            continue

        if not text.strip():
            logger.warning("Skipping empty PDF: %s", pdf_path.name)
            continue

        chunks = chunk_text(text, chunk_size=800, overlap=150)
        if not chunks:
            continue

        batch_ids: List[str] = []
        batch_docs: List[str] = []
        batch_metas: List[Dict[str, str]] = []

        for i, chunk in enumerate(chunks):
            batch_ids.append(f"{pdf_path.stem}_{i}_{uuid.uuid4().hex[:8]}")
            batch_docs.append(chunk)
            batch_metas.append(
                {
                    "jurisdiction": meta["jurisdiction"],
                    "law_type": meta["law_type"],
                    "doc_name": doc_name,
                    "effective_date": meta.get("effective_date", ""),
                    "source_url": meta.get("source_url", ""),
                    "source_file": pdf_path.name,
                    "chunk_index": str(i),
                }
            )

            if len(batch_ids) >= 50:
                embeddings = embed_texts(batch_docs)
                collection.add(
                    ids=batch_ids,
                    documents=batch_docs,
                    metadatas=batch_metas,
                    embeddings=embeddings,
                )
                total_chunks += len(batch_ids)
                batch_ids, batch_docs, batch_metas = [], [], []

        if batch_ids:
            embeddings = embed_texts(batch_docs)
            collection.add(
                ids=batch_ids,
                documents=batch_docs,
                metadatas=batch_metas,
                embeddings=embeddings,
            )
            total_chunks += len(batch_ids)

        docs_ingested += 1
        logger.info("Ingested %s chunks from %s", len(chunks), doc_name)

    stats = collection_stats()
    logger.info("\n%s", "=" * 50)
    logger.info("UAE ingestion complete")
    logger.info("   PDF documents: %s", docs_ingested)
    logger.info("   Total chunks this run: %s", total_chunks)
    logger.info("   Collection: %s", stats["name"])
    logger.info("   Collection total count: %s", stats["count"])
    logger.info("%s", "=" * 50)


async def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest legal knowledge base")
    parser.add_argument(
        "--mode",
        type=str,
        choices=["kb", "uae", "us", "india"],
        default="kb",
        help="Ingestion mode: kb (Pinecone markdown), uae (ChromaDB PDFs), us/india (Pinecone namespaces)",
    )
    parser.add_argument(
        "--path",
        type=str,
        default=None,
        help="Path to knowledge base directory (markdown or UAE PDFs depending on mode)",
    )
    parser.add_argument(
        "--namespace",
        type=str,
        default=None,
        help="Pinecone namespace for kb/us/india modes",
    )

    args = parser.parse_args()

    if args.mode == "uae":
        uae_path = args.path or str(Path(__file__).parent.parent / "knowledge_base" / "uae_law")
        ingest_uae_laws(uae_path)
        return

    namespace = args.namespace or ("us" if args.mode == "us" else "india" if args.mode == "india" else "public")
    base_path = Path(args.path) if args.path else None

    if not settings.OPENAI_API_KEY:
        logger.error("OPENAI_API_KEY not set in environment")
        return
    if not settings.PINECONE_API_KEY:
        logger.error("PINECONE_API_KEY not set in environment")
        return

    await ingest_knowledge_base(base_path=base_path, namespace=namespace)


if __name__ == "__main__":
    asyncio.run(main())
