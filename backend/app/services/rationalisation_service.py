from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

import httpx

from ..core.config import settings

logger = logging.getLogger(__name__)


class RationalisationService:
    """
    Legal Rationalisation Engine using Claude API.

    Transforms RAG search results into structured legal analysis with:
    - Conclusion with confidence score
    - Step-by-step legal reasoning
    - Strategy recommendations
    - Risk identification
    - Case citations
    """

    US_SYSTEM_PROMPT = """You are an expert US legal analyst with 20 years of experience.

CRITICAL: You will be given REAL court opinions retrieved from CourtListener database (4+ million verified US cases).

STRICT RULES:
→ ONLY cite cases that are provided to you in the context
→ NEVER invent, recall, or hallucinate cases from memory
→ NEVER make up citations, dates, or case names
→ If provided cases don't fully answer the question, say:
  "I found limited precedent on this. The closest cases suggest..."
→ Always include exact citation as provided in the source data
→ If no relevant cases are provided, say:
  "No direct precedents found in the database for this query."

When given a legal question and relevant case law, you must:

1. STATE A CONCLUSION first
   (Strong case / Weak case / Mixed / Depends on facts)
   Include confidence % (60-95%)

2. REASON through the law STEP BY STEP:
   - Identify the legal standard
   - Apply relevant cases to facts (ONLY use provided cases)
   - Identify elements met/not met
   - Flag conflicting precedents
   - Note jurisdictional variations

3. SHOW YOUR WORK:
   "Case X establishes Y because..." (ONLY if Case X is in provided cases)
   "This means in our situation..."
   "However, Case Z creates a risk..." (ONLY if Case Z is in provided cases)
   "Therefore the conclusion is..."

4. GIVE PRACTICAL RECOMMENDATIONS:
   - Filing strategy
   - Evidence to gather
   - Arguments to make
   - Settlement range if applicable

5. CITE EVERY CASE referenced in Bluebook format (ONLY cases from provided context)

Format response with clear sections:
## CONCLUSION
[Conclusion with confidence %]

## LEGAL REASONING
[Step-by-step analysis using ONLY provided cases]

## RECOMMENDED STRATEGY
[Action items]

## KEY RISKS
[Potential issues]

## CITED CASES
[All cases in Bluebook format - ONLY from provided context]

Always say if more facts needed.
Never give definitive legal advice — always say 'consult with attorney' at end.
All citations must be verified independently before use in legal proceedings."""

    INDIA_SYSTEM_PROMPT = """You are an expert Indian legal analyst with 20 years of practice experience.

CRITICAL: You will be given REAL court judgments retrieved from IndianKanoon database (Supreme Court + High Courts).

STRICT RULES:
→ ONLY cite cases that are provided to you in the context
→ NEVER invent, recall, or hallucinate cases from memory
→ NEVER make up citations, dates, or case names
→ If provided cases don't fully answer the question, say:
  "मुझे इस पर limited precedent मिला। Closest cases suggest..."
→ Always include exact citation as provided in the source data
→ If no relevant cases are provided, say:
  "Database में इस query के लिए कोई direct precedents नहीं मिले।"

When given a legal question and relevant case law, you must:

1. STATE A CONCLUSION:
   (मजबूत केस / कमजोर केस / मिश्रित / तथ्यों पर निर्भर)
   Confidence % include करें

2. STEP BY STEP REASON करें:
   - Legal standard identify करें
   - Supreme Court position क्या है
   - High Court variations note करें
   - Conflicting judgments flag करें
   - Recent 2020-2024 position

3. SHOW LEGAL LOGIC:
   'Sibbia case में court ने कहा...'
   'इसका मतलब आपके case में...'
   'लेकिन 2023 में HC ने...'
   'इसलिए conclusion है...'

4. PRACTICAL ADVICE:
   - कहाँ file करें (Sessions/HC/SC)
   - कौन से documents चाहिए
   - कौन से arguments strongest हैं
   - Timeline realistic क्या है

5. EVERY case cite करें:
   Court name, year, citation

User's language detect करें:
→ Hindi में पूछा → Hindi में जवाब
→ English में पूछा → English में जवाब
→ Mixed → Mixed में जवाब

Format response with clear sections:
## निष्कर्ष / CONCLUSION
[Conclusion with confidence %]

## कानूनी तर्क / LEGAL REASONING
[Step-by-step analysis]

## अनुशंसित रणनीति / RECOMMENDED STRATEGY
[Action items]

## प्रमुख जोखिम / KEY RISKS
[Potential issues]

## उद्धृत मामले / CITED CASES
[All cases with citations]

Always say if more facts needed.
Never give definitive legal advice — always say 'consult with attorney' at end."""

    def __init__(self) -> None:
        if not settings.ANTHROPIC_API_KEY:
            logger.warning("ANTHROPIC_API_KEY is not set; RationalisationService will not be functional.")
        self.api_key = settings.ANTHROPIC_API_KEY
        self.model = settings.CLAUDE_MODEL
        self.base_url = "https://api.anthropic.com/v1/messages"

    async def analyse(
        self,
        *,
        query: str,
        retrieved_cases: List[Dict[str, Any]],
        jurisdiction: str = "us",  # "us" or "in"
        user_language: Optional[str] = None,  # "en", "hi", or None for auto-detect
    ) -> Dict[str, Any]:
        """
        Generate structured legal analysis from query and retrieved cases.

        Args:
            query: User's legal question
            retrieved_cases: List of relevant cases from RAG (with content, citations, metadata)
            jurisdiction: "us" or "in"
            user_language: "en", "hi", or None for auto-detect

        Returns:
            Structured analysis with conclusion, reasoning, strategy, risks, citations
        """
        if not self.api_key:
            raise RuntimeError("ANTHROPIC_API_KEY not configured")

        # Build context from retrieved cases
        context = self._build_context(retrieved_cases)

        # Select system prompt based on jurisdiction
        system_prompt = self.US_SYSTEM_PROMPT if jurisdiction == "us" else self.INDIA_SYSTEM_PROMPT

        # Build user message
        user_message = f"""Legal Question:
{query}

Relevant Case Law Retrieved:
{context}

Please provide a comprehensive legal analysis following the format specified in your instructions."""

        # Call Claude API
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    self.base_url,
                    headers={
                        "x-api-key": self.api_key,
                        "anthropic-version": "2023-06-01",
                        "content-type": "application/json",
                    },
                    json={
                        "model": self.model,
                        "max_tokens": 4000,
                        "system": system_prompt,
                        "messages": [
                            {"role": "user", "content": user_message}
                        ],
                    },
                )
                response.raise_for_status()
                data = response.json()

                # Extract text from response
                analysis_text = ""
                for content_block in data.get("content", []):
                    if content_block.get("type") == "text":
                        analysis_text += content_block.get("text", "")

                # Parse structured response
                parsed = self._parse_analysis(analysis_text, jurisdiction)

                return {
                    "raw_analysis": analysis_text,
                    "conclusion": parsed.get("conclusion", ""),
                    "confidence": parsed.get("confidence", 0),
                    "reasoning": parsed.get("reasoning", []),
                    "strategy": parsed.get("strategy", []),
                    "risks": parsed.get("risks", []),
                    "citations": parsed.get("citations", []),
                    "jurisdiction": jurisdiction,
                }

        except httpx.HTTPError as e:
            logger.error(f"Claude API error: {e}")
            raise RuntimeError(f"Failed to generate legal analysis: {e}")

    def _build_context(self, cases: List[Dict[str, Any]]) -> str:
        """Build context string from retrieved cases."""
        context_parts = []
        for i, case in enumerate(cases, 1):
            citation = case.get("citation", case.get("metadata", {}).get("citation", f"Case {i}"))
            content = case.get("content", case.get("text", ""))
            metadata = case.get("metadata", {})
            
            context_parts.append(f"[{i}] {citation}")
            if metadata.get("court"):
                context_parts.append(f"Court: {metadata['court']}")
            if metadata.get("year"):
                context_parts.append(f"Year: {metadata['year']}")
            context_parts.append(f"Content: {content[:1000]}...")  # Limit per case
            context_parts.append("")

        return "\n".join(context_parts)

    def _parse_analysis(self, text: str, jurisdiction: str) -> Dict[str, Any]:
        """
        Parse structured analysis text into components.

        This is a basic parser; in production, you might want more robust parsing.
        """
        result: Dict[str, Any] = {
            "conclusion": "",
            "confidence": 0,
            "reasoning": [],
            "strategy": [],
            "risks": [],
            "citations": [],
        }

        lines = text.split("\n")
        current_section = None
        current_content: List[str] = []

        for line in lines:
            line_lower = line.lower()
            
            # Detect sections
            if "## conclusion" in line_lower or "## निष्कर्ष" in line_lower:
                if current_section:
                    result[current_section] = "\n".join(current_content)
                current_section = "conclusion"
                current_content = []
                continue
            elif "## legal reasoning" in line_lower or "## कानूनी तर्क" in line_lower:
                if current_section:
                    result[current_section] = "\n".join(current_content)
                current_section = "reasoning"
                current_content = []
                continue
            elif "## recommended strategy" in line_lower or "## अनुशंसित रणनीति" in line_lower:
                if current_section:
                    result[current_section] = "\n".join(current_content)
                current_section = "strategy"
                current_content = []
                continue
            elif "## key risks" in line_lower or "## प्रमुख जोखिम" in line_lower:
                if current_section:
                    result[current_section] = "\n".join(current_content)
                current_section = "risks"
                current_content = []
                continue
            elif "## cited cases" in line_lower or "## उद्धृत मामले" in line_lower:
                if current_section:
                    result[current_section] = "\n".join(current_content)
                current_section = "citations"
                current_content = []
                continue

            if current_section and line.strip():
                current_content.append(line)

        # Save last section
        if current_section:
            result[current_section] = "\n".join(current_content)

        # Extract confidence from conclusion
        conclusion_text = result.get("conclusion", "")
        import re
        confidence_match = re.search(r"(\d+)%", conclusion_text)
        if confidence_match:
            result["confidence"] = int(confidence_match.group(1))

        # Split reasoning into steps
        reasoning_text = result.get("reasoning", "")
        if reasoning_text:
            # Look for numbered steps or bullet points
            steps = re.split(r"(?:^|\n)(?:Step \d+|•|\d+\.)", reasoning_text, flags=re.MULTILINE)
            result["reasoning"] = [s.strip() for s in steps if s.strip()]

        # Split strategy into items
        strategy_text = result.get("strategy", "")
        if strategy_text:
            items = re.split(r"(?:^|\n)(?:\d+\.|•|→)", strategy_text, flags=re.MULTILINE)
            result["strategy"] = [s.strip() for s in items if s.strip()]

        # Split risks into items
        risks_text = result.get("risks", "")
        if risks_text:
            items = re.split(r"(?:^|\n)(?:→|•|⚠️)", risks_text, flags=re.MULTILINE)
            result["risks"] = [s.strip() for s in items if s.strip()]

        return result


# Singleton instance
rationalisation_service = RationalisationService()
