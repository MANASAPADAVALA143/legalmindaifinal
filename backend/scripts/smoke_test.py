# backend/scripts/smoke_test.py
# Run this before any demo: python scripts/smoke_test.py

import os
import sys
import json
from dotenv import load_dotenv

# Avoid UnicodeEncodeError on Windows consoles (cp1252)
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

load_dotenv()
print("\n=== LegalMind AI — Pre-Demo Smoke Test ===\n")

OK = "[OK]"
FAIL = "[FAIL]"
WARN = "[WARN]"

results = []

# ── 1. Env vars ────────────────────────────────────────────
required = ["ANTHROPIC_API_KEY", "SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY"]
missing = [k for k in required if not os.getenv(k)]
if missing:
    print(f"{FAIL}  ENV: missing {missing}")
    print("     → Add keys to backend/.env (see backend/.env.example)")
    results.append(False)
else:
    print(f"{OK}  ENV: all required vars present")
    results.append(True)

# ── 2. ChromaDB — UAE collection chunk count ───────────────
col = None
try:
    import chromadb

    persist_dir = os.getenv("CHROMA_PERSIST_DIR", "data/chroma")
    client = chromadb.PersistentClient(path=persist_dir)
    col = client.get_collection("uae_legal_kb")
    count = col.count()

    if count == 0:
        print(f"{FAIL}  CHROMA: uae_legal_kb collection is empty — run --mode uae ingest first")
        results.append(False)
    else:
        print(f"{OK}  CHROMA: uae_legal_kb has {count} chunks")
        # Show breakdown by jurisdiction
        sample = col.get(limit=500, include=["metadatas"])
        jurisdictions = {}
        for m in sample["metadatas"]:
            j = m.get("jurisdiction", "unknown")
            jurisdictions[j] = jurisdictions.get(j, 0) + 1
        for j, n in sorted(jurisdictions.items()):
            print(f"        {j}: {n} chunks (sample)")
        results.append(True)
except Exception as e:
    print(f"{FAIL}  CHROMA: {e}")
    results.append(False)
    col = None

# ── 3. Supabase — table exists and is reachable ────────────
try:
    if missing:
        raise RuntimeError("skipped — set SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY in .env")
    from supabase import create_client

    sb = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_SERVICE_ROLE_KEY"))
    resp = sb.table("contract_reviews").select("id").limit(1).execute()
    print(f"{OK}  SUPABASE: contract_reviews table reachable ({len(resp.data)} rows returned)")
    results.append(True)
except Exception as e:
    print(f"{FAIL}  SUPABASE: {e}")
    print("     → Did you run migrations/001_contract_reviews.sql in the SQL editor?")
    results.append(False)

# ── 4. Claude API — minimal call, no contract ──────────────
try:
    if missing:
        raise RuntimeError("skipped — set ANTHROPIC_API_KEY in .env")
    import anthropic

    c = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    msg = c.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=30,
        messages=[{"role": "user", "content": "Reply with the single word: ready"}],
    )
    reply = msg.content[0].text.strip().lower()
    if "ready" in reply:
        print(f"{OK}  CLAUDE API: reachable and responding")
        results.append(True)
    else:
        print(f"{WARN}  CLAUDE API: unexpected reply — '{reply}' (API works but check model string)")
        results.append(True)
except Exception as e:
    print(f"{FAIL}  CLAUDE API: {e}")
    results.append(False)

# ── 5. Contract parse — no Claude, just extraction ────────
try:
    import tempfile

    from docx import Document

    doc = Document()
    doc.add_paragraph("This Agreement is governed by the laws of the DIFC.")
    doc.add_paragraph("Clause 4.1: Liability of either party shall be unlimited.")
    doc.add_paragraph("Clause 7.2: This contract auto-renews for 5 years unless terminated.")

    with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as f:
        tmp_path = f.name
        doc.save(tmp_path)

    sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
    from app.services.contract_review import ContractReviewService

    svc = ContractReviewService()
    text = svc.extract_contract_text(tmp_path)
    os.unlink(tmp_path)

    assert "DIFC" in text and "Liability" in text
    print(f"{OK}  CONTRACT PARSE: DOCX extraction works ({len(text)} chars extracted)")
    results.append(True)
except Exception as e:
    print(f"{FAIL}  CONTRACT PARSE: {e}")
    results.append(False)

# ── 6. ChromaDB retrieval — semantic search sanity check ──
try:
    if col is None:
        raise RuntimeError("Chroma collection unavailable (check 2 failed)")
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
    from app.services.chroma_uae import embed_texts

    query = "governing law clause DIFC jurisdiction"
    hits = col.query(
        query_embeddings=embed_texts([query]),
        n_results=3,
        include=["documents", "metadatas"],
    )
    docs = hits["documents"][0]
    metas = hits["metadatas"][0]
    if docs:
        print(
            f"{OK}  CHROMA RETRIEVAL: top hit from '{metas[0].get('doc_name', '?')}' ({len(docs[0])} chars)"
        )
        results.append(True)
    else:
        print(f"{FAIL}  CHROMA RETRIEVAL: query returned no results")
        results.append(False)
except Exception as e:
    print(f"{FAIL}  CHROMA RETRIEVAL: {e}")
    results.append(False)

# ── Summary ────────────────────────────────────────────────
passed = sum(results)
total = len(results)
print(f"\n{'=' * 44}")
if passed == total:
    print(f"{OK}  ALL {total} CHECKS PASSED — safe to demo")
else:
    print(f"{WARN}  {passed}/{total} checks passed — fix failures above before demoing")
print("=" * 44 + "\n")

if passed != total:
    sys.exit(1)
