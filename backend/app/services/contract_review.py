from __future__ import annotations

import json
import logging
import re
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

import pdfplumber
from anthropic import Anthropic
from docx import Document as DocxDocument

from ..core.config import settings
from ..database import get_supabase, is_supabase_configured
from .chroma_uae import query_uae_kb

logger = logging.getLogger(__name__)

MAX_CONTRACT_CHARS = 12000
QUERY_CHARS = 3000


class ContractReviewService:
    def extract_contract_text(self, file_path: str) -> str:
        path = Path(file_path)
        suffix = path.suffix.lower()

        if suffix == ".pdf":
            parts: List[str] = []
            with pdfplumber.open(path) as pdf:
                page_count = len(pdf.pages)
                if page_count > 50:
                    logger.warning("Contract has %s pages; processing may be slow", page_count)
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        parts.append(text)
            return "\n\n".join(parts)

        if suffix in (".docx", ".doc"):
            doc = DocxDocument(path)
            return "\n".join(p.text for p in doc.paragraphs if p.text.strip())

        raise ValueError(f"Unsupported file type: {suffix}")

    def retrieve_uae_context(self, contract_text: str) -> List[Dict[str, Any]]:
        query = contract_text[:QUERY_CHARS]
        return query_uae_kb(query, n_results=8)

    def _truncate_contract(self, contract_text: str) -> str:
        if len(contract_text) <= MAX_CONTRACT_CHARS:
            return contract_text
        head = contract_text[:8000]
        tail = contract_text[-4000:]
        return f"{head}\n\n[... middle section truncated for analysis ...]\n\n{tail}"

    def _build_context_block(self, uae_context: List[Dict[str, Any]]) -> str:
        blocks: List[str] = []
        for i, row in enumerate(uae_context, 1):
            blocks.append(
                f"[{i}] {row.get('doc_name', 'Unknown')} "
                f"({row.get('jurisdiction', '')} / {row.get('law_type', '')})\n"
                f"{row.get('text', '')[:1200]}"
            )
        return "\n\n".join(blocks) if blocks else "No UAE law context retrieved."

    def analyze_contract(self, contract_text: str, uae_context: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not settings.ANTHROPIC_API_KEY:
            return {"error": "ANTHROPIC_API_KEY is not configured"}

        system_prompt = (
            "You are a senior DIFC-qualified commercial lawyer. "
            "You are reviewing a contract on behalf of a client. "
            "Your job is to identify clauses that create legal risk under UAE and DIFC law. "
            "Be specific. Cite the law. "
            "Do not give general advice — identify the EXACT clause number and the EXACT legal exposure."
        )

        context_block = self._build_context_block(uae_context)
        contract_body = self._truncate_contract(contract_text)

        user_prompt = f"""UAE / DIFC legal context (retrieved from knowledge base):
{context_block}

CONTRACT TEXT:
{contract_body}

Analyze this contract and return a JSON object with exactly this structure:
{{
  "summary": "3-sentence executive summary of the contract",
  "governing_law_analysis": {{
    "stated_governing_law": "string or null",
    "difc_jurisdiction_applicable": true/false,
    "conflict_detected": true/false,
    "conflict_detail": "string or null"
  }},
  "risk_flags": [
    {{
      "clause_number": "string",
      "clause_title": "string",
      "risk_level": "HIGH" | "MEDIUM" | "LOW",
      "risk_description": "string",
      "relevant_uae_law": "string",
      "recommended_action": "string"
    }}
  ],
  "missing_clauses": [
    {{
      "clause_type": "string",
      "why_required": "string",
      "applicable_law": "string"
    }}
  ],
  "overall_risk_score": 0-100 integer,
  "overall_risk_label": "HIGH" | "MEDIUM" | "LOW",
  "review_summary": "2-3 sentence conclusion"
}}

Return ONLY the JSON. No preamble. No explanation."""

        client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        message = client.messages.create(
            model=settings.CLAUDE_CONTRACT_MODEL,
            max_tokens=2000,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )

        raw = ""
        for block in message.content:
            if block.type == "text":
                raw += block.text

        try:
            parsed = self._parse_json_response(raw)
            return parsed
        except (json.JSONDecodeError, ValueError) as e:
            logger.error("Failed to parse Claude JSON: %s", e)
            return {"error": "Failed to parse analysis JSON", "raw_response": raw}

    def _parse_json_response(self, text: str) -> Dict[str, Any]:
        text = text.strip()
        if text.startswith("```"):
            text = re.sub(r"^```(?:json)?\s*", "", text)
            text = re.sub(r"\s*```$", "", text)
        return json.loads(text)

    def save_review(
        self,
        firm_id: str,
        contract_filename: str,
        contract_text: str,
        review_result: Dict[str, Any],
    ) -> str:
        if not is_supabase_configured():
            raise RuntimeError("Supabase is not configured")

        score = review_result.get("overall_risk_score")
        label = review_result.get("overall_risk_label")

        row = {
            "firm_id": firm_id,
            "filename": contract_filename,
            "contract_text": contract_text[:50000],
            "review_json": review_result,
            "overall_risk_score": score,
            "overall_risk_label": label,
        }

        supabase = get_supabase()
        result = supabase.table("contract_reviews").insert(row).execute()
        if not result.data:
            raise RuntimeError("Failed to save contract review")
        return str(result.data[0]["id"])

    def upload_to_storage(self, firm_id: str, file_path: str, original_filename: str) -> str:
        if not is_supabase_configured():
            return ""

        supabase = get_supabase()
        storage_path = f"{firm_id}/{original_filename}"
        with open(file_path, "rb") as f:
            supabase.storage.from_("contracts").upload(
                storage_path,
                f.read(),
                file_options={"content-type": "application/octet-stream", "upsert": "true"},
            )
        return storage_path

    def run_full_review(
        self,
        firm_id: str,
        file_path: str,
        original_filename: str,
    ) -> Dict[str, Any]:
        try:
            contract_text = self.extract_contract_text(file_path)
            if not contract_text.strip():
                return {"error": "Could not extract text from contract"}

            uae_context = self.retrieve_uae_context(contract_text)
            uae_sources = list({c.get("doc_name", "") for c in uae_context if c.get("doc_name")})

            analysis = self.analyze_contract(contract_text, uae_context)
            if analysis.get("error") and "raw_response" not in analysis:
                return {"error": analysis["error"]}

            storage_path = ""
            try:
                storage_path = self.upload_to_storage(firm_id, file_path, original_filename)
            except Exception as e:
                logger.warning("Supabase storage upload failed: %s", e)

            analysis_to_store = {**analysis, "uae_sources_used": uae_sources}
            review_id = self.save_review(
                firm_id=firm_id,
                contract_filename=original_filename,
                contract_text=contract_text,
                review_result=analysis_to_store,
            )

            return {
                "review_id": review_id,
                "filename": original_filename,
                "storage_path": storage_path,
                "analysis": analysis,
                "uae_sources_used": uae_sources,
            }
        except Exception as e:
            logger.exception("Contract review failed")
            return {"error": str(e)}


contract_review_service = ContractReviewService()
