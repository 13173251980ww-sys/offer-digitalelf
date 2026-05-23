import os
from datetime import datetime, timezone
import pymongo
from pymongo.collection import Collection

_client: pymongo.MongoClient | None = None


def _get_collection() -> Collection:
    global _client
    if _client is None:
        uri = os.getenv("MONGO_URI")
        if not uri:
            raise RuntimeError("MONGO_URI is required")
        _client = pymongo.MongoClient(uri, serverSelectionTimeoutMS=5000)
        _client.admin.command("ping")
    return _client["offer_digital_elf"]["interviews"]


def save_report(session_id: str, report: dict) -> str:
    doc = {
        "session_id": session_id,
        **report,
        "created_at": datetime.now(timezone.utc),
    }
    col = _get_collection()
    result = col.insert_one(doc)
    return str(result.inserted_id)
