from __future__ import annotations

import os
import uuid
from typing import Dict

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.security import get_current_user
from ...db.session import get_db
from ...models.domain import Document
from ...schemas.auth import AuthenticatedUser
from ...schemas.common import DocumentUploadResponse
from ...services.rag_service import rag_service


router = APIRouter(prefix="/documents", tags=["documents"])

STORAGE_ROOT = os.getenv("DOCUMENT_STORAGE_ROOT", "/data/documents")


@router.post("/upload", response_model=DocumentUploadResponse, summary="Upload legal documents")
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user),
) -> DocumentUploadResponse:
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required")

    os.makedirs(STORAGE_ROOT, exist_ok=True)
    ext = os.path.splitext(file.filename)[1]
    doc_id = uuid.uuid4().hex
    path = os.path.join(STORAGE_ROOT, f"{doc_id}{ext}")

    contents = await file.read()
    with open(path, "wb") as f:
        f.write(contents)

    document = Document(
        owner_id=user.id,
        filename=file.filename,
        content_type=file.content_type or "application/octet-stream",
        storage_path=path,
        metadata={"original_filename": file.filename},
    )
    db.add(document)
    await db.commit()
    await db.refresh(document)

    # TODO: Extract text from PDF/docx; here we assume UTF-8 text for brevity
    try:
        text = contents.decode("utf-8", errors="ignore")
        await rag_service.index_document(
            firm_namespace=f"firm-{user.id}",
            document_id=document.id,
            title=document.filename,
            text=text,
            metadata={"document_id": document.id},
        )
    except Exception:
        # Indexing failure should not break upload
        pass

    return DocumentUploadResponse(
        document_id=document.id,
        filename=document.filename,
        content_type=document.content_type,
    )

