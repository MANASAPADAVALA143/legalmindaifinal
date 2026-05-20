from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone

from app.db.session import AsyncSessionLocal
from app.services import vapi as vapi_tools


async def test_search_practice_areas() -> None:
    async with AsyncSessionLocal() as db:
        result = await vapi_tools.search_practice_areas(db=db, query="divorce and custody")
        print("search_practice_areas:", result)


async def test_check_lawyer_availability() -> None:
    async with AsyncSessionLocal() as db:
        result = await vapi_tools.check_lawyer_availability(
            db=db,
            practice_area="family law",
            date_range="tomorrow afternoon",
        )
        print("check_lawyer_availability:", result)


async def test_book_consultation() -> None:
    async with AsyncSessionLocal() as db:
        when = datetime.now(timezone.utc) + timedelta(days=1)
        result = await vapi_tools.book_consultation(
            db=db,
            lawyer_id=1,
            datetime_iso=when.isoformat(),
            client_name="Test Client",
            client_phone="+911234567890",
            case_type="family law",
        )
        print("book_consultation:", result)


async def test_qualify_case() -> None:
    details = {
        "summary": "Client has an upcoming Supreme Court appeal regarding a constitutional matter.",
        "jurisdiction": "Supreme Court of India",
        "amount_in_dispute": "High",
    }
    result = await vapi_tools.qualify_case(case_type="constitutional", details=details)
    print("qualify_case:", result)


async def test_search_knowledge_base() -> None:
    try:
        result = await vapi_tools.search_knowledge_base(query="right to privacy under Article 21")
        print("search_knowledge_base:", result)
    except Exception as exc:  # noqa: BLE001
        print("search_knowledge_base failed (check OpenAI/Pinecone config):", exc)


async def main() -> None:
    print("=== Testing VAPI tools ===")
    await test_search_practice_areas()
    await test_check_lawyer_availability()
    await test_book_consultation()
    await test_qualify_case()
    await test_search_knowledge_base()


if __name__ == "__main__":
    asyncio.run(main())

