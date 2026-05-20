from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from pinecone import Pinecone

from ..core.config import settings


logger = logging.getLogger(__name__)


@dataclass
class RetrievedChunk:
    content: str
    metadata: Dict[str, Any]
    vector_score: float
    keyword_score: float
    rerank_score: float


class RAGService:
    """
    Enterprise-grade RAG pipeline for legal knowledge bases.

    - Hybrid retrieval: vector similarity + lightweight keyword scoring
    - Re-ranking of candidate chunks
    - Citation + confidence scoring
    - Multi-tenant namespaces (by law firm, etc.)
    """

    def __init__(self) -> None:
        if not settings.OPENAI_API_KEY:
            logger.warning("OPENAI_API_KEY is not set; RAGService will not be functional.")
            self._embeddings = None
            self._llm = None
        else:
            # Use ada-002 for embeddings (1536-dim)
            self._embeddings = OpenAIEmbeddings(
                api_key=settings.OPENAI_API_KEY,
                model="text-embedding-ada-002",
            )

            self._llm = ChatOpenAI(
                api_key=settings.OPENAI_API_KEY,
                model=settings.OPENAI_MODEL_COMPLETION,
                temperature=0.1,
            )
        
        if not settings.PINECONE_API_KEY:
            logger.warning("PINECONE_API_KEY is not set; Pinecone vector store will not be functional.")
            self._pc = None
        else:
            self._pc = Pinecone(api_key=settings.PINECONE_API_KEY)

    def _get_vector_store(self, *, namespace: str) -> PineconeVectorStore:
        if self._pc is None:
            raise RuntimeError("Pinecone client not configured")

        index_name = "attorney-legal-kb"
        # Index is created outside of this service (via infra/migrations); we just bind to it.
        return PineconeVectorStore(
            index_name=index_name,
            embedding=self._embeddings,
            namespace=namespace,
        )

    # ---------- Document processing ----------

    @staticmethod
    def build_text_splitter(
        *, chunk_size: int = 1000, chunk_overlap: int = 100
    ) -> RecursiveCharacterTextSplitter:
        """
        Legal-aware chunking: prefer splitting on section headers, paragraphs, and sentences.
        """
        return RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=[
                "\n\nSECTION ",
                "\n\nArticle ",
                "\n\n§",
                "\n\n",
                "\n",
                ". ",
                " ",
            ],
        )

    def chunk_text(
        self,
        text: str,
        *,
        base_metadata: Optional[Dict[str, Any]] = None,
    ) -> List[Document]:
        splitter = self.build_text_splitter()
        raw_chunks = splitter.split_text(text)
        documents: List[Document] = []
        for idx, chunk in enumerate(raw_chunks):
            metadata = dict(base_metadata or {})
            metadata["chunk_index"] = idx
            documents.append(Document(page_content=chunk, metadata=metadata))
        return documents

    # ---------- Indexing ----------

    async def index_document(
        self,
        *,
        firm_namespace: str,
        document_id: int,
        title: str,
        text: str,
        metadata: Dict[str, Any],
    ) -> int:
        """
        Index a legal document into Pinecone with legal-aware chunking.

        firm_namespace: e.g. "firm-123" to keep tenants logically isolated.
        """
        namespace = firm_namespace
        docs = self.chunk_text(
            text,
            base_metadata={
                **metadata,
                "document_id": document_id,
                "title": title,
            },
        )
        if not docs:
            return 0

        vs = self._get_vector_store(namespace=namespace)
        logger.info("Indexing document %s with %d chunks in namespace=%s", document_id, len(docs), namespace)
        vs.add_documents(docs)
        return len(docs)

    # ---------- Retrieval ----------

    def _keyword_score(self, query: str, content: str) -> float:
        """
        Simple lexical score based on overlapping tokens between query and content.
        """
        q_tokens = {t.lower() for t in query.split() if len(t) > 3}
        c_tokens = {t.lower() for t in content.split() if len(t) > 3}
        if not q_tokens or not c_tokens:
            return 0.0
        overlap = q_tokens & c_tokens
        return len(overlap) / len(q_tokens)

    def _rerank(
        self,
        query: str,
        docs_and_scores: List[Tuple[Document, float]],
    ) -> List[RetrievedChunk]:
        if not docs_and_scores:
            return []

        max_vec = max(score for _, score in docs_and_scores) or 1.0
        chunks: List[RetrievedChunk] = []
        for doc, score in docs_and_scores:
            kw = self._keyword_score(query, doc.page_content)
            # Normalize vector score to 0-1 (assuming smaller distance is better; invert if needed)
            vec_norm = score / max_vec
            rerank_score = 0.7 * vec_norm + 0.3 * kw
            chunks.append(
                RetrievedChunk(
                    content=doc.page_content,
                    metadata=doc.metadata or {},
                    vector_score=float(score),
                    keyword_score=kw,
                    rerank_score=rerank_score,
                )
            )

        chunks.sort(key=lambda c: c.rerank_score, reverse=True)
        return chunks

    async def retrieve(
        self,
        *,
        query: str,
        firm_namespace: str,
        k: int = 8,
        metadata_filters: Optional[Dict[str, Any]] = None,
    ) -> Tuple[List[RetrievedChunk], float]:
        """
        Hybrid retrieval (vector + keyword) with re-ranking and confidence scoring.

        Returns (chunks, confidence_score).
        """
        namespace = firm_namespace
        vs = self._get_vector_store(namespace=namespace)
        logger.info(
            "Running hybrid RAG retrieval",
            extra={"query": query, "k": k, "namespace": namespace, "filters": metadata_filters},
        )

        search_kwargs: Dict[str, Any] = {}
        if metadata_filters:
            search_kwargs["filter"] = metadata_filters

        docs_and_scores = vs.similarity_search_with_score(query, k=k, **search_kwargs)
        reranked = self._rerank(query, docs_and_scores)

        # Confidence: heuristic based on top rerank score
        if not reranked:
            return [], 0.0
        top = reranked[0].rerank_score
        # Clamp to [0,1]
        confidence = max(0.0, min(1.0, top))
        return reranked, confidence

    # ---------- Answer generation ----------

    async def answer_query(
        self,
        *,
        query: str,
        firm_namespace: str,
        k: int = 8,
        metadata_filters: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Full RAG flow: retrieve → generate answer → return citations + confidence.
        """
        chunks, confidence = await self.retrieve(
            query=query,
            firm_namespace=firm_namespace,
            k=k,
            metadata_filters=metadata_filters,
        )

        if not chunks:
            return {
                "answer": (
                    "I could not find relevant information in the current legal knowledge base. "
                    "Please consult a human attorney for definitive advice."
                ),
                "citations": [],
                "confidence": 0.0,
            }

        context_blocks = [c.content for c in chunks[:k]]
        joined_context = "\n\n---\n\n".join(context_blocks)

        system_prompt = (
            "You are an AI legal research assistant for attorneys. "
            "Use ONLY the provided context from case law, statutes, and firm documents. "
            "Always cite cases, statutes, or document titles explicitly. "
            "If the answer is not clearly supported, say so and recommend consulting a lawyer."
        )

        messages = [
            ("system", system_prompt),
            (
                "user",
                f"Context:\n{joined_context}\n\n"
                f"Query: {query}\n\n"
                "Answer in 2–4 concise paragraphs with bullet points where helpful. "
                "At the end, list citations under a 'Citations' heading.",
            ),
        ]
        llm_response = await self._llm.ainvoke(messages)  # type: ignore[arg-type]

        # Build citation objects from retrieved chunks
        citations: List[Dict[str, Any]] = []
        for c in chunks[:k]:
            citations.append(
                {
                    "metadata": c.metadata,
                    "vector_score": c.vector_score,
                    "keyword_score": c.keyword_score,
                    "rerank_score": c.rerank_score,
                }
            )

        return {
            "answer": llm_response.content,
            "citations": citations,
            "confidence": confidence,
        }


rag_service = RAGService()

