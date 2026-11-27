"""Synthetic connectivity proof; no external calls or private data."""
from datetime import datetime, timezone
from uuid import uuid4
import json


def make_ping() -> dict[str, str]:
    result = {
        "status": "PONG",
        "proof_id": str(uuid4()),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }
    print(json.dumps(result), flush=True)
    return result
