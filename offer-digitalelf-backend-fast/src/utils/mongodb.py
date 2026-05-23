import os
import json
from datetime import datetime, timezone
import urllib.request
import urllib.error

EXPRESS_BASE = os.getenv("EXPRESS_API_BASE", "http://127.0.0.1:3001")


def save_report(session_id: str, report: dict) -> str:
    doc = {
        "session_id": session_id,
        **report,
        "created_at": datetime.now(timezone.utc),
    }

    payload = json.dumps(doc, ensure_ascii=False, default=str).encode("utf-8")
    req = urllib.request.Request(
        f"{EXPRESS_BASE}/api-node/summaries",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        result = json.loads(resp.read().decode("utf-8"))
        print(f"[MongoDB] 报告已通过 Express API 保存: session_id={session_id}")
        return str(result.get("data", {}).get("session_id", ""))
