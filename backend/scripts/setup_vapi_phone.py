from __future__ import annotations

import asyncio
import json
from pathlib import Path

from app.core.config import settings
from app.services.vapi_service import vapi_client


async def main() -> None:
    if not settings.VAPI_API_KEY:
        raise RuntimeError("VAPI_API_KEY is not set in environment")

    # Load assistant config from JSON and create or update assistant
    config_path = Path(__file__).resolve().parents[1] / "app" / "config" / "vapi_assistant_config.json"
    assistant_config = json.loads(config_path.read_text(encoding="utf-8"))

    assistant_id = settings.VAPI_ASSISTANT_ID
    if assistant_id:
        assistant = await vapi_client.update_assistant(assistant_id, assistant_config)
    else:
        assistant = await vapi_client.create_assistant(assistant_config)
        assistant_id = assistant.get("id")
        print(f"Created assistant with id={assistant_id}")

    # Purchase / provision phone number via VAPI (Twilio-backed)
    phone_payload = {
        "assistantId": assistant_id,
        "provider": "twilio",
        "country": "IN",
        "capabilities": ["voice"],
        "labels": ["AttorneyAI Receptionist"],
    }
    phone_number = await vapi_client.create_phone_number(phone_payload)
    print("Provisioned phone number:", phone_number)

    # Example: configure basic forwarding and emergency bypass (implementation depends on VAPI/Twilio config)
    # This placeholder shows where you'd wire forwarding rules; refer to VAPI docs for exact schema.
    print("Configure forwarding rules and emergency bypass via VAPI dashboard or additional API calls.")


if __name__ == "__main__":
    asyncio.run(main())

