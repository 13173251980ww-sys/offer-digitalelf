"""
面试会话管理器

管理面试会话的全生命周期：创建、查询、WebSocket 绑定、超时清理。

关键依赖：
  - FastAPI (MIT License) - WebSocket 连接管理
  - asyncio - 异步消息队列
"""
import asyncio
import os
import sys
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Optional

from fastapi import WebSocket  # FastAPI WebSocket (MIT License)


def _get_uploads_dir() -> Path:
    """获取上传文件存储目录。

    优先级：环境变量 UPLOADS_DIR > PyInstaller 打包模式 TEMP 目录 > 项目根目录 uploads/
    """
    env_uploads = os.environ.get("UPLOADS_DIR")
    if env_uploads:
        return Path(env_uploads)
    if getattr(sys, 'frozen', False):
        # PyInstaller 打包后：使用系统临时目录
        uploads = Path(os.environ.get("TEMP", ".")) / "offer-digitalelf" / "uploads"
    else:
        # 开发模式：使用项目根目录下的 uploads/
        uploads = Path(__file__).resolve().parent.parent.parent / "uploads"
    uploads.mkdir(parents=True, exist_ok=True)
    return uploads


UPLOADS_DIR = _get_uploads_dir()


@dataclass
class InterviewSession:
    """面试会话数据类 —— 封装单个面试会话的所有状态。

    Attributes:
        session_id: 会话唯一标识（16位 hex）
        image_path: 简历图片路径
        config: LangGraph checkpointer 配置（thread_id）
        phase: 会话阶段 (waiting_ws | in_progress | ended)
        created_at: 创建时间戳
        last_active: 最后活跃时间（用于超时清理）
        server_queue: 服务端 → 客户端消息队列（单向推送）
        client_queue: 客户端 → 服务端答案队列（文本/语音输入）
        ws: WebSocket 连接引用
        ws_connected: WebSocket 连接就绪事件
    """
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
    """会话管理器：创建、查询、绑定 WebSocket、定时清理过期会话。

    使用类方法实现，所有会话存储在类变量 _sessions 中。
    超时时间 300 秒（5 分钟），每 60 秒清理一次过期会话。
    """
    _sessions: Dict[str, InterviewSession] = {}
    _cleanup_task: Optional[asyncio.Task] = None
    SESSION_TIMEOUT = 300  # 会话超时时间：5 分钟

    @classmethod
    def create_session(cls, image_path: str) -> InterviewSession:
        """创建新会话。

        Args:
            image_path: 简历图片路径

        Returns:
            新创建的 InterviewSession 实例
        """
        session_id = uuid.uuid4().hex[:16]  # 生成 16 位 hex 短 ID
        UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

        session = InterviewSession(
            session_id=session_id,
            image_path=image_path,
            config={"configurable": {"thread_id": session_id}},  # LangGraph 线程 ID
        )
        cls._sessions[session_id] = session
        cls._ensure_cleanup()
        return session

    @classmethod
    def get_session(cls, session_id: str) -> Optional[InterviewSession]:
        """根据 session_id 获取会话（同时刷新 last_active）。"""
        session = cls._sessions.get(session_id)
        if session:
            session.last_active = time.time()  # 刷新活跃时间
        return session

    @classmethod
    def remove_session(cls, session_id: str):
        """手动移除指定会话。"""
        cls._sessions.pop(session_id, None)

    @classmethod
    def attach_ws(cls, session_id: str, ws: WebSocket):
        """绑定 WebSocket 连接到指定会话。

        Args:
            session_id: 会话 ID
            ws: FastAPI WebSocket 连接实例
        """
        session = cls._sessions.get(session_id)
        if session:
            session.ws = ws
            session.ws_connected.set()  # 通知等待方 WebSocket 已就绪

    @classmethod
    def detach_ws(cls, session_id: str):
        """解除 WebSocket 绑定。"""
        session = cls._sessions.get(session_id)
        if session:
            session.ws = None
            session.ws_connected.clear()

    @classmethod
    def _ensure_cleanup(cls):
        """确保清理任务已启动（懒启动）。"""
        if cls._cleanup_task is None or cls._cleanup_task.done():
            cls._cleanup_task = asyncio.create_task(cls._cleanup_loop())

    @classmethod
    async def _cleanup_loop(cls):
        """后台清理循环：每 60 秒检查并移除超时（5 分钟无活动）的会话。"""
        while True:
            await asyncio.sleep(60)
            now = time.time()
            expired = [
                sid for sid, s in cls._sessions.items()
                if now - s.last_active > cls.SESSION_TIMEOUT
            ]
            for sid in expired:
                cls._sessions.pop(sid, None)
