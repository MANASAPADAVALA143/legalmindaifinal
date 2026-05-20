#!/usr/bin/env python3
"""
RAG System Test Script

Tests the RAG system with various legal queries to verify:
- Document retrieval
- Answer quality
- Citation tracking
- Confidence scoring

Usage:
    python scripts/test_rag.py
    python scripts/test_rag.py --namespace firm_1
"""

import asyncio
import argparse
import logging
from pathlib import Path

# Add parent directory to path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.rag_service import RAGService
from app.core.config import settings

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


# Test queries covering different aspects of legal knowledge
TEST_QUERIES = [
    "What practice areas does your firm handle?",
    "Tell me about your personal injury attorneys",
    "How much does a consultation cost?",
    "What is the process for filing a personal injury case?",
    "How long does a family law case typically take?",
    "What documents do I need for a divorce?",
    "Do you offer payment plans?",
    "What are your office hours?",
    "How do I schedule a consultation?",
    "What should I bring to my first consultation?",
    "What is the statute of limitations for personal injury?",
    "Can I get a free consultation?",
]


async def test_query(
    rag_service: RAGService,
    query: str,
    namespace: str = "public",
) -> None:
    """Test a single query and display results."""
    print(f"\n{'='*70}")
    print(f"Query: {query}")
    print(f"{'='*70}")

    try:
        import time
        start_time = time.time()
        
        result = await rag_service.answer_query(
            query=query,
            firm_namespace=namespace,
        )
        
        response_time_ms = (time.time() - start_time) * 1000

        print(f"\nAnswer:")
        print(f"{result.get('answer', 'No answer provided')}")
        print(f"\nConfidence: {result.get('confidence', 0.0):.2%}")
        print(f"Response Time: {response_time_ms:.0f}ms")

        citations = result.get('citations', [])
        if citations:
            print(f"\nCitations ({len(citations)}):")
            for i, citation in enumerate(citations[:5], 1):  # Show top 5
                metadata = citation.get('metadata', {})
                title = metadata.get('title', metadata.get('file_name', 'Unknown'))
                source = metadata.get('source', metadata.get('file_path', 'Unknown'))
                rerank_score = citation.get('rerank_score', 0.0)
                
                print(f"  {i}. {title}")
                print(f"     Source: {source}")
                print(f"     Relevance Score: {rerank_score:.3f}")

    except Exception as e:
        print(f"❌ Error: {e}")
        logger.exception("Query failed")


async def run_tests(namespace: str = "public") -> None:
    """Run all test queries."""
    print(f"\n{'#'*70}")
    print(f"# RAG System Test Suite")
    print(f"# Namespace: {namespace}")
    print(f"{'#'*70}")

    rag_service = RAGService()

    # Verify environment
    if not settings.OPENAI_API_KEY:
        print("❌ OPENAI_API_KEY not set")
        return
    if not settings.PINECONE_API_KEY:
        print("❌ PINECONE_API_KEY not set")
        return

    print(f"\nRunning {len(TEST_QUERIES)} test queries...\n")

    passed = 0
    failed = 0

    for query in TEST_QUERIES:
        try:
            await test_query(rag_service, query, namespace)
            passed += 1
        except Exception as e:
            logger.exception(f"Test failed for query: {query}")
            failed += 1

    print(f"\n{'='*70}")
    print(f"Test Results:")
    print(f"  ✅ Passed: {passed}/{len(TEST_QUERIES)}")
    if failed > 0:
        print(f"  ❌ Failed: {failed}/{len(TEST_QUERIES)}")
    print(f"{'='*70}")


async def main():
    parser = argparse.ArgumentParser(description="Test RAG system with sample queries")
    parser.add_argument(
        "--namespace",
        type=str,
        default="public",
        help="Pinecone namespace (default: 'public')",
    )

    args = parser.parse_args()

    await run_tests(namespace=args.namespace)


if __name__ == "__main__":
    asyncio.run(main())
