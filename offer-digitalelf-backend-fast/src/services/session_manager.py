import asyncio
import os
import sys
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Optional

from fastapi import WebSocket


def _get_uploads_dir() -> Path:
    env_uploads = os.environ.get("UPLOADS_DIR")
    if env_uploads:
        return Path(env_uploads)
    if getattr(sys, 'frozen', False):
        uploads = Path(os.environ.get("TEMP", ".")) / "offer-digitalelf" / "uploads"
    else:
        uploads = Path(__file__).resolve().parent.parent.parent / "uploads"
    uploads.mkdir(parents=True, exist_ok=True)
    return uploads


UPLOADS_DIR = _get_uploads_dir()


@dataclass
class InterviewSession:
    session_id: str
    image_path: str
    config: Dict[str, Any]
    phase: str = "waiting_ws"  # waiting_ws | in_progress | ended
    created_at: float = field(default_factory=time.time)
    last_active: float = field(default_factory=time.time)
    current_question: Optional[Dict[str, Any]] = None
    total_questions: int = 0
    current_index: int = 0

    # 通信队列（服务端 → 客户端单向推送）
    server_queue: asyncio.Queue = field(default_factory=asyncio.Queue)

    # 客户端 → 服务端答案队列（前端文本/语音输入）
    client_queue: asyncio.Queue = field(default_factory=asyncio.Queue)

    # WebSocket 连接引用
    ws: Optional[WebSocket] = None
    ws_connected: asyncio.Event = field(default_factory=asyncio.Event)


class SessionManager:
    _sessions: Dict[str, InterviewSession] = {}
    _cleanup_task: Optional[asyncio.Task] = None
    SESSION_TIMEOUT = 300  # 5分钟超时

    @classmethod
    def create_session(cls, image_path: str) -> InterviewSession:
        session_id = uuid.uuid4().hex[:16]
        UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

        session = InterviewSession(
            session_id=session_id,
            image_path=image_path,
            config={"configurable": {"thread_id": session_id}},
        )
        cls._sessions[session_id] = session
        cls._ensure_cleanup()
        return session

    @classmethod
    def get_session(cls, session_id: str) -> Optional[InterviewSession]:
        session = cls._sessions.get(session_id)
        if session:
            session.last_active = time.time()
        return session

    @classmethod
    def remove_session(cls, session_id: str):
        cls._sessions.pop(session_id, None)

    @classmethod
    def attach_ws(cls, session_id: str, ws: WebSocket):
        session = cls._sessions.get(session_id)
        if session:
            session.ws = ws
            session.ws_connected.set()

    @classmethod
    def detach_ws(cls, session_id: str):
        session = cls._sessions.get(session_id)
        if session:
            session.ws = None
            session.ws_connected.clear()

    @classmethod
    def _ensure_cleanup(cls):
        if cls._cleanup_task is None or cls._cleanup_task.done():
            cls._cleanup_task = asyncio.create_task(cls._cleanup_loop())

    @classmethod
    async def _cleanup_loop(cls):
        while True:
            await asyncio.sleep(60)
            now = time.time()
            expired = [
                sid for sid, s in cls._sessions.items()
                if now - s.last_active > cls.SESSION_TIMEOUT
            ]
            for sid in expired:
                cls._sessions.pop(sid, None)
