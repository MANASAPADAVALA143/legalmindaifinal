#!/usr/bin/env python3
"""
Document Ingestion Script for Legal Knowledge Base

This script processes legal documents from the knowledge_base/legal directory
and indexes them into Pinecone via the RAG service.

Usage:
    python backend/scripts/ingest_documents.py
    python backend/scripts/ingest_documents.py --path backend/knowledge_base/legal/statutes
    python backend/scripts/ingest_documents.py --firm-id 1
"""

import asyncio
import argparse
from pathlib import Path
from typing import List

from app.services.rag_service import RAGService
from app.core.config import settings


async def ingest_documents(
    base_path: Path,
    firm_namespace: str = "public",
    file_extensions: List[str] = None,
) -> None:
    """Ingest all documents from a directory into the knowledge base."""
    if file_extensions is None:
        file_extensions = [".pdf", ".docx", ".txt", ".md", ".markdown"]

    rag_service = RAGService()

    # Find all matching files
    files = []
    for ext in file_extensions:
        files.extend(base_path.rglob(f"*{ext}"))

    if not files:
        print(f"No documents found in {base_path}")
        return

    print(f"Found {len(files)} documents to ingest")
    print(f"Using namespace: {firm_namespace}")

    for file_path in files:
        try:
            print(f"\nProcessing: {file_path.name}")
            await rag_service.index_document(
                file_path=str(file_path),
                firm_namespace=firm_namespace,
                metadata={
                    "source": "knowledge_base",
                    "file_path": str(file_path.relative_to(base_path)),
                    "file_name": file_path.name,
                    "file_type": file_path.suffix,
                },
            )
            print(f"✓ Indexed: {file_path.name}")
        except Exception as e:
            print(f"✗ Error processing {file_path.name}: {e}")

    print(f"\n✓ Completed! Ingested {len(files)} documents")


async def main():
    parser = argparse.ArgumentParser(description="Ingest legal documents into knowledge base")
    parser.add_argument(
        "--path",
        type=str,
        default="backend/knowledge_base/legal",
        help="Path to directory containing documents",
    )
    parser.add_argument(
        "--firm-id",
        type=int,
        default=None,
        help="Firm ID for namespace (default: 'public')",
    )
    parser.add_argument(
        "--namespace",
        type=str,
        default="public",
        help="Namespace for documents (default: 'public')",
    )

    args = parser.parse_args()

    base_path = Path(args.path)
    if not base_path.exists():
        print(f"Error: Directory {base_path} does not exist")
        return

    namespace = args.namespace
    if args.firm_id:
        namespace = f"firm_{args.firm_id}"

    await ingest_documents(base_path, firm_namespace=namespace)


if __name__ == "__main__":
    asyncio.run(main())
