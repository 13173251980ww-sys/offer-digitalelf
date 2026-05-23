import os
import json
from datetime import datetime, timezone
import urllib.request
import urllib.error
import pymongo
from pymongo.collection import Collection

_client: pymongo.MongoClient | None = None

# Express API 地址（兜底保存）
EXPRESS_BASE = os.getenv("EXPRESS_API_BASE", "http://127.0.0.1:3001")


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

    # 优先直接写入 MongoDB
    try:
        col = _get_collection()
        result = col.insert_one(doc)
        return str(result.inserted_id)
    except Exception as e:
        print(f"[MongoDB] 直连失败({e})，尝试通过 Express API 保存...")

    # 兜底：通过 Express API 保存
    try:
        payload = json.dumps(doc, ensure_ascii=False, default=str).encode("utf-8")
        req = urllib.request.Request(
            f"{EXPRESS_BASE}/api-node/summaries",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            print(f"[Express API] 报告已保存: {result}")
            return str(result.get("data", {}).get("session_id", ""))
    except Exception as e2:
        print(f"[MongoDB] Express API 保存也失败: {e2}")
        raise RuntimeError(f"报告保存失败: 直连={e}, API={e2}")
