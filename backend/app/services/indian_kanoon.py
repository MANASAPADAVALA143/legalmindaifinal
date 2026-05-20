from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional
import re

import httpx

from ..core.config import settings

logger = logging.getLogger(__name__)


class IndianKanoonService:
    """
    Service for accessing IndianKanoon - real Indian legal database.
    
    IndianKanoon provides access to Supreme Court and High Court judgments
    from India. All citations are real and verifiable.
    
    API: https://api.indiankanoon.org (free tier available)
    Website: https://indiankanoon.org
    """

    BASE_URL = "https://api.indiankanoon.org"

    def __init__(self) -> None:
        self.api_key = settings.INDIAN_KANOON_API_KEY
        if not self.api_key:
            logger.warning("INDIAN_KANOON_API_KEY not set; IndianKanoonService will not be functional.")

    async def search_cases(
        self,
        query: str,
        *,
        court: Optional[str] = None,  # "sc" for Supreme Court, "hc" for High Court
        max_results: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        Search for real cases in IndianKanoon database.

        Args:
            query: Search query (case name, legal issue, section number, etc.)
            court: Optional court filter ("sc" for Supreme Court)
            max_results: Maximum number of results to return

        Returns:
            List of case dictionaries with real case data
        """
        if not self.api_key:
            logger.warning("IndianKanoon API key not configured")
            return []

        try:
            params: Dict[str, Any] = {
                "q": query,
                "format": "json",
                "page_size": min(max_results, 20),
            }

            if court == "sc":
                params["court"] = "sc"

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/search",
                    params=params,
                    headers={"X-API-Key": self.api_key} if self.api_key else {},
                )
                response.raise_for_status()
                data = response.json()

                cases = []
                for result in data.get("results", [])[:max_results]:
                    case = await self._format_case(result)
                    if case:
                        cases.append(case)

                logger.info(f"IndianKanoon found {len(cases)} cases for query: {query}")
                return cases

        except httpx.HTTPError as e:
            logger.error(f"IndianKanoon API error: {e}")
            return []
        except Exception as e:
            logger.error(f"Error searching IndianKanoon: {e}", exc_info=True)
            return []

    async def get_case_text(self, case_id: str) -> Optional[Dict[str, Any]]:
        """
        Get full text of a specific case.

        Args:
            case_id: IndianKanoon case ID

        Returns:
            Case data with full text
        """
        if not self.api_key:
            return None

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/doc/{case_id}",
                    headers={"X-API-Key": self.api_key} if self.api_key else {},
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            logger.error(f"Error fetching case {case_id}: {e}")
            return None

    async def _format_case(self, case_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Format IndianKanoon case into our standard format.
        """
        try:
            case_name = case_data.get("title", "Unknown")
            citation = case_data.get("citation", "")
            court = case_data.get("court", "")
            date = case_data.get("date", "")
            case_id = case_data.get("id", "")
            
            # Extract text snippet
            snippet = case_data.get("snippet", "") or case_data.get("text", "")

            # Build citation string
            citation_str = citation or f"{case_name} ({date[:4] if date else 'N/A'})"

            return {
                "id": case_id,
                "case_name": case_name,
                "citation": citation_str,
                "full_citation": citation,
                "court": court,
                "date": date,
                "content": snippet[:2000] if snippet else "",
                "full_text_url": f"https://indiankanoon.org/doc/{case_id}/",
                "metadata": {
                    "source": "IndianKanoon",
                    "verified": True,
                    "court": court,
                    "year": date[:4] if date else None,
                    "citation": citation,
                },
            }
        except Exception as e:
            logger.error(f"Error formatting case: {e}")
            return None


# Singleton instance
indian_kanoon_service = IndianKanoonService()
