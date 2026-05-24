"""
MongoDB 报告持久化 —— 通过 Express API 将面试报告保存到 MongoDB

FastAPI 后端不直接连接数据库，而是通过 Express 后端的 REST API 进行数据持久化。
这种设计保持了 AI 计算层的无状态特性。

关键依赖：
  - urllib (Python 标准库) - HTTP 请求
  - Express REST API (MIT License) - 数据持久化服务
"""

import os
import json
from datetime import datetime, timezone
import urllib.request
import urllib.error

# Express 数据后端地址，默认本地 3001 端口
EXPRESS_BASE = os.getenv("EXPRESS_API_BASE", "http://127.0.0.1:3001")


def save_report(session_id: str, report: dict) -> str:
    """通过 Express API 的 POST /api-node/summaries 持久化面试报告。

    Args:
        session_id: 面试会话唯一标识
        report: 完整的最终报告字典

    Returns:
        MongoDB 文档的 session_id（由 Express API 返回）
    """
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
