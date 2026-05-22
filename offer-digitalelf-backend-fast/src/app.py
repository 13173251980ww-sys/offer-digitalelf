import asyncio
import json
import os
import shutil
import uuid
from datetime import datetime, timezone, timedelta

from fastapi import FastAPI, UploadFile, File, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from .services.session_manager import SessionManager, UPLOADS_DIR
from .graph.graph import run_interview
from .agents.resume_parse_agent import ResumeParseAgent
from .agents.resume_optimize_agent import ResumeOptimizeAgent

app = FastAPI(title="Offer Digital Elf - AI面试系统")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
TZ = timezone(timedelta(hours=8))


@app.get("/")
def index():
    return {"message": "Offer Digital Elf AI System"}


@app.post("/api-python/interview/start")
async def interview_start(resume: UploadFile = File(...)):
    # 校验文件类型
    ext = os.path.splitext(resume.filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return {
            "code": 0,
            "message": f"不支持的文件类型: {ext}，仅支持 jpg/png/webp",
            "data": None
        }

    # 校验文件大小
    content = await resume.read()
    if len(content) > MAX_FILE_SIZE:
        return {
            "code": 0,
            "message": "文件大小超过 10MB 限制",
            "data": None
        }

    # 创建会话并保存文件
    session = SessionManager.create_session("")
    upload_dir = UPLOADS_DIR / session.session_id
    upload_dir.mkdir(parents=True, exist_ok=True)

    image_path = str(upload_dir / f"resume{ext}")
    with open(image_path, "wb") as f:
        f.write(content)
    session.image_path = image_path

    # 后台启动面试 graph
    asyncio.create_task(run_interview(session))

    return {
        "code": 1,
        "message": "success",
        "data": {
            "session_id": session.session_id,
            "created_at": datetime.now(TZ).isoformat(),
        }
    }


@app.websocket("/api-python/ws/interview/{session_id}")
async def interview_ws(websocket: WebSocket, session_id: str):
    await websocket.accept()

    session = SessionManager.get_session(session_id)
    if not session:
        await websocket.send_json({
            "type": "error",
            "data": {"message": "会话不存在或已过期，请重新上传简历"}
        })
        await websocket.close(code=4000)
        return

    SessionManager.attach_ws(session_id, websocket)

    # 实时情绪推送任务
    async def emotion_stream():
        from .utils.emotion_analyzer import get_emotion_analyzer
        analyzer = get_emotion_analyzer()
        last_sent_ts = 0.0
        try:
            while session.phase != "ended":
                await asyncio.sleep(3)
                if not analyzer.is_running():
                    continue
                timeline = analyzer.get_full_timeline()
                if not timeline:
                    continue
                latest = timeline[-1]
                if latest.get("timestamp", 0) > last_sent_ts:
                    last_sent_ts = latest["timestamp"]
                    try:
                        await websocket.send_json({
                            "type": "emotion",
                            "data": {
                                "emotion": latest.get("emotion", "未知"),
                                "confidence": latest.get("confidence", 0),
                                "nervousness_level": latest.get("nervousness_level", 0),
                                "confidence_level": latest.get("confidence_level", 0),
                                "engagement_level": latest.get("engagement_level", 0),
                            }
                        })
                    except Exception:
                        break
        except Exception:
            pass

    emotion_task = asyncio.create_task(emotion_stream())

    try:
        while True:
            if session.phase == "ended":
                while not session.server_queue.empty():
                    msg = session.server_queue.get_nowait()
                    try:
                        await websocket.send_json(msg)
                    except Exception:
                        pass
                break

            try:
                msg = await asyncio.wait_for(
                    session.server_queue.get(), timeout=30
                )
                await websocket.send_json(msg)
            except asyncio.TimeoutError:
                try:
                    await websocket.send_json({"type": "heartbeat", "data": {}})
                except Exception:
                    break

    except WebSocketDisconnect:
        pass
    except Exception:
        pass
    finally:
        emotion_task.cancel()
        SessionManager.detach_ws(session_id)
        if session.phase == "ended":
            upload_dir = UPLOADS_DIR / session.session_id
            if upload_dir.exists():
                shutil.rmtree(upload_dir, ignore_errors=True)


@app.post("/api-python/resume/optimize")
async def resume_optimize(resume: UploadFile = File(...)):
    ext = os.path.splitext(resume.filename or "")[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return {
            "code": 0,
            "message": f"不支持的文件类型: {ext}，仅支持 jpg/png/webp",
            "data": None
        }

    content = await resume.read()
    if len(content) > MAX_FILE_SIZE:
        return {
            "code": 0,
            "message": "文件大小超过 10MB 限制",
            "data": None
        }

    upload_dir = UPLOADS_DIR / "resume_optimize" / str(uuid.uuid4())
    upload_dir.mkdir(parents=True, exist_ok=True)
    image_path = str(upload_dir / f"resume{ext}")
    with open(image_path, "wb") as f:
        f.write(content)

    try:
        resume_agent = ResumeParseAgent()
        resume_json = resume_agent.invoke_with_image("图片为待提取的简历", image_path)
        resume_info = json.loads(resume_json)

        optimize_agent = ResumeOptimizeAgent()
        result = optimize_agent.invoke(json.dumps(resume_info, ensure_ascii=False))
        result = json.loads(result)

        return {
            "code": 1,
            "message": "success",
            "data": {
                "original_resume": resume_info,
                **result
            }
        }
    finally:
        shutil.rmtree(upload_dir, ignore_errors=True)
