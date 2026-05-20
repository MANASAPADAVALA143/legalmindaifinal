from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Tuple

from .court_listener import court_listener_service
from .indian_kanoon import indian_kanoon_service
from .rag_service import rag_service
from .rationalisation_service import rationalisation_service

logger = logging.getLogger(__name__)


def _compose_query(base: str, extra_context: Optional[str]) -> str:
    base = base.strip()
    if extra_context and str(extra_context).strip():
        return f"{base}\n\nAdditional context:\n{str(extra_context).strip()}"
    return base


async def run_legal_research(
    *,
    query: str,
    jurisdiction: str,
    user_language: Optional[str] = None,
    firm_namespace: str = "public",
    extra_context: Optional[str] = None,
) -> Dict[str, Any]:
    """
    CourtListener / IndianKanoon → optional RAG fallback → rationalisation.
    Shared by /api/demo/query and /api/legal/research (voice layer).
    """
    query = _compose_query(query, extra_context)
    jurisdiction = jurisdiction.lower() if jurisdiction else "us"
    if jurisdiction not in ("us", "in"):
        jurisdiction = "us"

    retrieved_cases: List[Dict[str, Any]] = []
    database_source = "unknown"

    if jurisdiction == "us":
        real_cases = await court_listener_service.search_opinions(
            query=query,
            jurisdiction="us",
            max_results=8,
        )
        if real_cases:
            retrieved_cases = real_cases
            database_source = "CourtListener"
            logger.info("Retrieved %s US cases from CourtListener", len(real_cases))
    else:
        real_cases = await indian_kanoon_service.search_cases(query=query, max_results=8)
        if real_cases:
            retrieved_cases = real_cases
            database_source = "IndianKanoon"
            logger.info("Retrieved %s India cases from IndianKanoon", len(real_cases))

    chunks_confidence: Optional[Tuple[List[Any], float]] = None
    if not retrieved_cases:
        logger.warning("No real cases in %s, falling back to RAG", database_source)
        chunks, confidence = await rag_service.retrieve(
            query=query,
            firm_namespace=firm_namespace,
            k=8,
        )
        chunks_confidence = (chunks, confidence)
        if chunks:
            for chunk in chunks[:5]:
                retrieved_cases.append(
                    {
                        "content": chunk.content,
                        "citation": chunk.metadata.get("citation", chunk.metadata.get("title", "Unknown")),
                        "metadata": {
                            "court": chunk.metadata.get("court", ""),
                            "year": chunk.metadata.get("year", ""),
                            "citation": chunk.metadata.get("citation", ""),
                            "source": "RAG",
                            "verified": False,
                        },
                    }
                )
            database_source = "RAG (unverified)"

    if not retrieved_cases:
        return {
            "query": query,
            "conclusion": "Insufficient information",
            "confidence": 0,
            "reasoning": [
                f"No relevant cases found in {database_source if database_source != 'unknown' else 'legal databases'}.",
                "Please try rephrasing your query or consult with a licensed attorney.",
            ],
            "strategy": ["Please consult with a licensed attorney for legal advice."],
            "risks": ["No precedents found for this query."],
            "citations": [],
            "jurisdiction": jurisdiction,
            "database_source": database_source,
            "demo": False,
        }

    formatted_cases: List[Dict[str, Any]] = []
    for case in retrieved_cases[:5]:
        formatted_cases.append(
            {
                "content": case.get("content", ""),
                "citation": case.get("citation", case.get("case_name", "Unknown")),
                "metadata": {
                    "court": case.get("court", case.get("metadata", {}).get("court", "")),
                    "year": case.get("metadata", {}).get("year")
                    or (case.get("date", "")[:4] if case.get("date") else ""),
                    "citation": case.get("full_citation", case.get("citation", "")),
                    "source": case.get("metadata", {}).get("source", database_source),
                    "verified": case.get("metadata", {}).get("verified", False),
                    "full_text_url": case.get("full_text_url", ""),
                },
            }
        )

    try:
        analysis = await rationalisation_service.analyse(
            query=query,
            retrieved_cases=formatted_cases,
            jurisdiction=jurisdiction,
            user_language=user_language,
        )
        citation_urls: Dict[str, str] = {}
        for case in formatted_cases:
            citation = case.get("citation", "")
            url = case.get("metadata", {}).get("full_text_url", "")
            if citation and url:
                citation_urls[citation] = url

        return {
            "query": query,
            "conclusion": analysis.get("conclusion", ""),
            "confidence": analysis.get("confidence", 0),
            "reasoning": analysis.get("reasoning", []),
            "strategy": analysis.get("strategy", []),
            "risks": analysis.get("risks", []),
            "citations": analysis.get("citations", []),
            "citation_urls": citation_urls,
            "raw_analysis": analysis.get("raw_analysis", ""),
            "jurisdiction": jurisdiction,
            "database_source": database_source,
            "verified_cases": database_source in ["CourtListener", "IndianKanoon"],
            "demo": False,
        }
    except Exception as e:
        logger.error("Rationalisation engine error: %s", e, exc_info=True)
        conf = 0
        if chunks_confidence:
            _, conf = chunks_confidence
        return {
            "query": query,
            "conclusion": "Analysis unavailable",
            "confidence": int(conf * 100) if conf else 0,
            "reasoning": [str(c.get("content", ""))[:500] for c in formatted_cases[:3]],
            "strategy": ["Please review the retrieved cases above."],
            "risks": [],
            "citations": [c.get("citation", "Unknown") for c in formatted_cases[:5]],
            "jurisdiction": jurisdiction,
            "demo": False,
            "error": "Rationalisation engine unavailable, showing raw results",
        }


async def run_judge_profile(
    *,
    judge_name: str,
    court: Optional[str],
    jurisdiction: str,
) -> Dict[str, Any]:
    """
    Pull opinion snippets mentioning the judge, then summarise litigation-relevant patterns.
    """
    jurisdiction = jurisdiction.lower() if jurisdiction else "us"
    if jurisdiction not in ("us", "in"):
        jurisdiction = "us"

    q = f"{judge_name} {court or ''}".strip()
    if jurisdiction == "us":
        cases = await court_listener_service.search_opinions(query=q, jurisdiction="us", max_results=6)
    else:
        cases = await indian_kanoon_service.search_cases(query=q, max_results=6)

    if not cases:
        return {
            "judge_name": judge_name,
            "court": court,
            "jurisdiction": jurisdiction,
            "personality_profile": "No written opinions retrieved for this judge name. Verify spelling and court.",
            "tone_preferences": [],
            "past_ruling_patterns": [],
        }

    formatted: List[Dict[str, Any]] = []
    for case in cases[:5]:
        formatted.append(
            {
                "content": case.get("content", ""),
                "citation": case.get("citation", case.get("case_name", "Unknown")),
                "metadata": {
                    "court": case.get("court", case.get("metadata", {}).get("court", "")),
                    "citation": case.get("full_citation", case.get("citation", "")),
                    "source": case.get("metadata", {}).get("source", "database"),
                    "verified": case.get("metadata", {}).get("verified", True),
                    "full_text_url": case.get("full_text_url", ""),
                },
            }
        )

    profile_query = (
        f"Prepare attorney-facing notes about judicial tendencies for judge '{judge_name}' "
        f"at '{court or 'unspecified court'}'. "
        "Use ONLY the provided opinion excerpts. This is litigation preparation, not clinical psychology. "
        "Summarize: procedural rigor, evidentiary standards, tone from written opinions, and recurring themes."
    )

    try:
        analysis = await rationalisation_service.analyse(
            query=profile_query,
            retrieved_cases=formatted,
            jurisdiction=jurisdiction,
            user_language=None,
        )
        return {
            "judge_name": judge_name,
            "court": court,
            "jurisdiction": jurisdiction,
            "personality_profile": analysis.get("conclusion", ""),
            "tone_preferences": analysis.get("reasoning", [])[:5],
            "past_ruling_patterns": analysis.get("strategy", [])[:5],
            "raw_analysis": analysis.get("raw_analysis", ""),
            "citations": analysis.get("citations", []),
        }
    except Exception as e:
        logger.error("Judge profile rationalisation failed: %s", e, exc_info=True)
        return {
            "judge_name": judge_name,
            "court": court,
            "jurisdiction": jurisdiction,
            "personality_profile": "Profile generation failed; review source opinions manually.",
            "tone_preferences": [],
            "past_ruling_patterns": [c.get("citation", "") for c in formatted[:5]],
            "error": str(e),
        }
