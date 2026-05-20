from __future__ import annotations

import logging
from typing import Any, Dict, List, Tuple

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from pinecone import Pinecone

from ..core.config import settings


logger = logging.getLogger(__name__)


class RAGService:
    """
    Encapsulates the LangChain RAG pipeline for legal documents and case law.
    """

    def __init__(self) -> None:
        if not settings.OPENAI_API_KEY:
            logger.warning("OPENAI_API_KEY is not set; RAGService will not be functional.")
        if not settings.PINECONE_API_KEY:
            logger.warning("PINECONE_API_KEY is not set; RAGService will not be functional.")

        self._pc = Pinecone(api_key=settings.PINECONE_API_KEY) if settings.PINECONE_API_KEY else None
        self._index_name = settings.PINECONE_INDEX_NAME
        self._embeddings = OpenAIEmbeddings(
            api_key=settings.OPENAI_API_KEY,
            model=settings.OPENAI_MODEL_EMBEDDING,
        )
        self._llm = ChatOpenAI(
            api_key=settings.OPENAI_API_KEY,
            model=settings.OPENAI_MODEL_COMPLETION,
            temperature=0.1,
        )

    def _get_vector_store(self) -> PineconeVectorStore:
        if self._pc is None:
            raise RuntimeError("Pinecone client not configured")
        return PineconeVectorStore(
            index_name=self._index_name,
            embedding=self._embeddings,
            namespace="legalmind",
        )

    @staticmethod
    def chunk_document(text: str, *, chunk_size: int = 1200, chunk_overlap: int = 200) -> List[str]:
        """
        Chunk long legal documents into overlapping segments that preserve context.
        """
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ".", " "],
        )
        return splitter.split_text(text)

    async def index_document(
        self, *, document_id: int, title: str, text: str, metadata: Dict[str, Any]
    ) -> int:
        """
        Index a legal document into Pinecone with chunked segments.
        """
        chunks = self.chunk_document(text)
        if not chunks:
            return 0

        vs = self._get_vector_store()
        docs = [
            {
                "page_content": chunk,
                "metadata": {
                    **metadata,
                    "document_id": document_id,
                    "title": title,
                    "chunk_index": idx,
                },
            }
            for idx, chunk in enumerate(chunks)
        ]
        logger.info("Indexing document %s with %d chunks", document_id, len(docs))
        vs.add_texts(
            texts=[d["page_content"] for d in docs],
            metadatas=[d["metadata"] for d in docs],
        )
        return len(docs)

    async def search(
        self, *, query: str, k: int = 5
    ) -> Tuple[str, List[Dict[str, Any]]]:
        """
        Run retrieval-augmented generation for a legal query.

        Returns a tuple of (answer, citations).
        """
        vs = self._get_vector_store()
        logger.info("Running RAG search", extra={"query": query, "k": k})

        docs_and_scores = vs.similarity_search_with_score(query, k=k)
        contexts = []
        citations: List[Dict[str, Any]] = []

        for doc, score in docs_and_scores:
            contexts.append(doc.page_content)
            citations.append(
                {
                    "score": float(score),
                    "metadata": doc.metadata,
                }
            )

        system_prompt = (
            "You are an AI legal research assistant for Indian advocates. "
            "Answer the query using ONLY the provided context from Supreme Court judgments "
            "and uploaded documents. Always include citations to case names and citations "
            "when relevant. If the answer is not present, say you do not have enough "
            "information instead of guessing."
        )
        joined_context = "\n\n---\n\n".join(contexts)

        messages = [
            ("system", system_prompt),
            (
                "user",
                f"Context:\n{joined_context}\n\n"
                f"Query: {query}\n\n"
                "Answer in 2-4 concise paragraphs with bullet points where helpful, and clearly list citations at the end.",
            ),
        ]
        response = await self._llm.ainvoke(messages)  # type: ignore[arg-type]

        return response.content, citations


rag_service = RAGService()

