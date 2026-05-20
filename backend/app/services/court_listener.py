from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

import httpx

from ..core.config import settings

logger = logging.getLogger(__name__)


class CourtListenerService:
    """
    Service for accessing CourtListener API - real US court opinions database.
    
    CourtListener provides access to 4+ million verified US court opinions
    from Federal and State courts. All citations are real and verifiable.
    
    Free API: https://www.courtlistener.com/api/
    """

    # BASE_URL is now set from config in __init__

    def __init__(self) -> None:
        self.api_token = settings.COURT_LISTENER_TOKEN
        self.base_url = settings.COURT_LISTENER_BASE or "https://www.courtlistener.com/api/rest/v4"
        if not self.api_token:
            logger.warning("COURT_LISTENER_TOKEN not set; CourtListenerService will not be functional.")

    async def search_opinions(
        self,
        query: str,
        *,
        jurisdiction: str = "us",
        max_results: int = 10,
        court_type: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Search for real court opinions in CourtListener database using Opinions API.

        Uses the /search/ endpoint with type=o to get actual opinion text.

        Args:
            query: Search query (case name, legal issue, etc.)
            jurisdiction: "us" (all), "us-federal" (federal only), or state code
            max_results: Maximum number of results to return
            court_type: Optional court type filter

        Returns:
            List of opinion dictionaries with real case data including opinion text
        """
        if not self.api_token:
            logger.warning("CourtListener API token not configured")
            return []

        try:
            params: Dict[str, Any] = {
                "type": "o",  # opinions only
                "q": query,
                "order_by": "score desc",
                "stat_Precedential": "on",  # Only precedential opinions
                "page_size": min(max_results, 20),  # API limit
            }

            # Filter by court type if specified
            if jurisdiction == "us-federal":
                # Federal courts only
                params["court"] = "scotus ca1 ca2 ca3 ca4 ca5 ca6 ca7 ca8 ca9 ca10 ca11 cadc cafc"
            elif jurisdiction != "us":
                # State-specific (would need state court codes)
                pass

            async with httpx.AsyncClient(timeout=30.0) as client:
                # Use search endpoint for Opinions
                response = await client.get(
                    f"{self.base_url}/search/",
                    params=params,
                    headers={"Authorization": f"Token {self.api_token}"},
                )
                response.raise_for_status()
                data = response.json()

                opinions = []
                for result in data.get("results", [])[:max_results]:
                    # Get full opinion details if we have an ID
                    opinion_id = result.get("id")
                    if opinion_id:
                        # Fetch full opinion text
                        full_opinion = await self.get_opinion_text(opinion_id)
                        if full_opinion:
                            opinion = await self._format_opinion(full_opinion)
                        else:
                            # Fallback to search result data
                            opinion = await self._format_opinion(result)
                    else:
                        opinion = await self._format_opinion(result)
                    
                    if opinion:
                        opinions.append(opinion)

                logger.info(f"CourtListener found {len(opinions)} opinions for query: {query}")
                return opinions

        except httpx.HTTPError as e:
            logger.error(f"CourtListener API error: {e}")
            return []
        except Exception as e:
            logger.error(f"Error searching CourtListener: {e}", exc_info=True)
            return []

    async def get_opinion_text(self, opinion_id: int) -> Optional[Dict[str, Any]]:
        """
        Get full text of a specific opinion from Opinions API.

        Args:
            opinion_id: CourtListener opinion ID

        Returns:
            Opinion data with full text (plain_text field)
        """
        if not self.api_token:
            return None

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.base_url}/opinions/{opinion_id}/",
                    headers={"Authorization": f"Token {self.api_token}"},
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            logger.error(f"Error fetching opinion {opinion_id}: {e}")
            return None

    async def _format_opinion(self, opinion_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Format CourtListener opinion into our standard format.
        
        Extracts from Opinions API response:
        - case_name: Exact case title
        - citation: Official citation
        - court: Which court decided
        - date_filed: When decided
        - plain_text: Actual opinion text (what judge wrote)
        - absolute_url: Link to full case
        """
        try:
            # Extract key information from Opinions API
            case_name = opinion_data.get("case_name", "Unknown")
            citation = opinion_data.get("citation", "")
            court = opinion_data.get("court", "")
            date_filed = opinion_data.get("date_filed", "")
            precedential_status = opinion_data.get("precedential_status", "")
            
            # Get opinion text - this is the ACTUAL text of the decision
            # According to CourtListener docs: prefer html_with_citations over plain_text
            # html_with_citations is the most reliable field with citations linked
            opinion_text = (
                opinion_data.get("html_with_citations", "") 
                or opinion_data.get("plain_text", "") 
                or opinion_data.get("html", "")
            )
            
            # Get absolute URL for verification
            absolute_url = opinion_data.get("absolute_url", "")
            if not absolute_url and opinion_data.get("id"):
                absolute_url = f"https://www.courtlistener.com/opinion/{opinion_data.get('id')}/"
            
            # Build citation string
            citation_str = citation or f"{case_name} ({date_filed[:4] if date_filed else 'N/A'})"

            # Extract key text (first 500 words for context to Claude)
            # This contains the judge's reasoning and legal holdings
            text_snippet = opinion_text[:2000] if opinion_text else ""
            
            return {
                "id": opinion_data.get("id"),
                "case_name": case_name,
                "citation": citation_str,
                "full_citation": citation,
                "court": court,
                "date_filed": date_filed,
                "precedential_status": precedential_status,
                "content": text_snippet,  # Actual opinion text for Claude to read
                "full_text_url": absolute_url,
                "metadata": {
                    "source": "CourtListener",
                    "verified": True,
                    "court": court,
                    "year": date_filed[:4] if date_filed else None,
                    "citation": citation,
                    "has_opinion_text": bool(opinion_text),
                },
            }
        except Exception as e:
            logger.error(f"Error formatting opinion: {e}")
            return None


# Singleton instance
court_listener_service = CourtListenerService()
