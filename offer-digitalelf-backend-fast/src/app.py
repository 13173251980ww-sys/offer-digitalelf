"""
FastAPI 应用程序主模块

提供以下 API 接口：
  - GET  /                               服务健康检查
  - POST /api-python/interview/start     启动 AI 面试（上传简历图片）
  - WS   /api-python/ws/interview/{id}   面试 WebSocket 实时通信
  - POST /api-python/resume/optimize     简历优化
  - POST /api-python/resume/job-search   职位搜索

关键依赖：
  - FastAPI (MIT License) - Web 框架和 WebSocket 支持
  - uvicorn (BSD License) - ASGI 服务器
  - LangGraph (MIT License) - 面试流程状态机
"""
import asyncio
import json
import os
import shutil
import uuid
from datetime import datetime, timezone, timedelta

# FastAPI 框架 (MIT License)
from fastapi import FastAPI, UploadFile, File, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from .services.session_manager import SessionManager, UPLOADS_DIR
from .graph.graph import run_interview
from .agents.resume_parse_agent import ResumeParseAgent
from .agents.resume_optimize_agent import ResumeOptimizeAgent
from .agents.job_search_agent import JobSearchAgent

app = FastAPI(title="Offer Digital Elf - AI面试系统")

# 配置 CORS 跨域中间件，允许前端任意来源访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}  # 允许上传的图片格式
MAX_FILE_SIZE = 10 * 1024 * 1024  # 最大文件大小 10MB
TZ = timezone(timedelta(hours=8))  # 中国标准时间 UTC+8


@app.get("/")
def index():
    """服务健康检查接口。

    Returns:
        {"message": "Offer Digital Elf AI System"}
    """
    return {"message": "Offer Digital Elf AI System"}


@app.post("/api-python/interview/start")
async def interview_start(resume: UploadFile = File(...)):
    """启动 AI 面试 —— 上传简历图片，创建会话，后台启动 LangGraph 面试流程。

    Args:
        resume: 上传的简历图片文件（jpg/png/webp）

    Returns:
        JSON 响应，包含 session_id 和 created_at 时间戳

    流程：
        1. 校验文件类型（仅限 jpg/png/webp）
        2. 校验文件大小（最大 10MB）
        3. 创建面试会话并保存简历图片
        4. 异步启动 LangGraph 面试状态机
    """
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

    # 后台异步启动面试状态图（不阻塞当前请求响应）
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
    """面试 WebSocket 实时通信通道。

    前端通过此 WebSocket 接收面试流程的实时推送：
      - emotion: 实时表情分析数据
      - camera_error: 摄像头错误通知
      - score: 每道题的评分结果
      - speaking: TTS 音量帧（驱动 Live2D 口型）
      - question: 当前题目文本
      - answer: 识别到的用户回答
      - report: 最终面试报告
      - end: 面试结束通知
      - heartbeat: 心跳保活
      - error: 错误通知

    同时接收前端发送的文本答案（type: "answer"）。
    """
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

    # 实时情绪推送任务：每 3 秒检查新的表情分析数据并推送
    async def emotion_stream():
        from .utils.emotion_analyzer import get_emotion_analyzer
        analyzer = get_emotion_analyzer()
        last_sent_ts = 0.0
        error_sent = False
        try:
            while session.phase != "ended":
                await asyncio.sleep(3)
                # 检查摄像头错误并通知前端（仅通知一次）
                cam_error = analyzer.error
                if cam_error and not error_sent:
                    error_sent = True
                    try:
                        await websocket.send_json({
                            "type": "camera_error",
                            "data": {"message": cam_error}
                        })
                    except Exception:
                        break
                if not analyzer.is_running():
                    continue
                timeline = analyzer.get_full_timeline()
                if not timeline:
                    continue
                latest = timeline[-1]
                # 只有新的分析数据才推送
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

    # 接收前端消息任务：监听 WebSocket 文本输入（type: "answer"）
    async def receive_from_client():
        try:
            while session.phase != "ended":
                try:
                    raw = await asyncio.wait_for(websocket.receive_text(), timeout=1.0)
                    msg = json.loads(raw)
                    if msg.get("type") == "answer":
                        text = msg.get("text", "")
                        if text.strip():
                            # 将答案放入 client_queue，供 run_interview 消费
                            await session.client_queue.put(text.strip())
                except asyncio.TimeoutError:
                    continue
                except WebSocketDisconnect:
                    break
        except Exception:
            pass

    emotion_task = asyncio.create_task(emotion_stream())
    receive_task = asyncio.create_task(receive_from_client())

    try:
        while True:
            # 面试结束：排空剩余消息后退出
            if session.phase == "ended":
                while not session.server_queue.empty():
                    msg = session.server_queue.get_nowait()
                    try:
                        await websocket.send_json(msg)
                    except Exception:
                        pass
                break

            # 从 server_queue 取出消息并推送给前端（30 秒超时发送心跳）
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
        receive_task.cancel()
        emotion_task.cancel()
        SessionManager.detach_ws(session_id)
        # 面试结束后清理上传的简历文件
        if session.phase == "ended":
            upload_dir = UPLOADS_DIR / session.session_id
            if upload_dir.exists():
                shutil.rmtree(upload_dir, ignore_errors=True)


@app.post("/api-python/resume/optimize")
async def resume_optimize(resume: UploadFile = File(...)):
    """简历优化接口（独立于面试流程）。

    先解析简历图片，然后使用 AI 分析优化建议，
    返回优化后的简历内容和改进对比。

    Args:
        resume: 上传的简历图片文件

    Returns:
        JSON 响应，包含 original_resume（原始解析结果）、
        optimized_resume（优化版）、improvements（改进对比）、
        skills_analysis（技能分析）、overall_assessment（整体评估）、score（评分）
    """
    # 文件校验（同 interview_start）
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
        # 第一步：解析简历
        resume_agent = ResumeParseAgent()
        resume_json = resume_agent.invoke_with_image("图片为待提取的简历", image_path)
        resume_info = json.loads(resume_json)

        # 第二步：分析优化建议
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
        # 清理临时文件
        shutil.rmtree(upload_dir, ignore_errors=True)


@app.post("/api-python/resume/job-search")
async def resume_job_search(resume: UploadFile = File(...)):
    """职位搜索接口（独立于面试流程）。

    先解析简历图片，提取目标岗位、技能、工作年限等信息，
    然后通过 AI 联网搜索匹配的招聘岗位。

    Args:
        resume: 上传的简历图片文件

    Returns:
        JSON 响应，包含 resume_info（简历解析结果）、
        jobs（匹配岗位列表）、search_summary（搜索总结）
    """
    # 文件校验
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

    upload_dir = UPLOADS_DIR / "job_search" / str(uuid.uuid4())
    upload_dir.mkdir(parents=True, exist_ok=True)
    image_path = str(upload_dir / f"resume{ext}")
    with open(image_path, "wb") as f:
        f.write(content)

    try:
        # 第一步：解析简历
        resume_agent = ResumeParseAgent()
        resume_json = resume_agent.invoke_with_image("图片为待提取的简历", image_path)
        resume_info = json.loads(resume_json)

        # 第二步：构建搜索查询条件
        target_role = resume_info.get("target_role") or ""
        skills = resume_info.get("skills", [])
        projects = resume_info.get("projects", [])
        work_exp = resume_info.get("work_experience", [])
        years_exp = resume_info.get("years_experience", "")
        location = resume_info.get("location", "")

        search_query_parts = []
        if target_role:
            search_query_parts.append(f"目标岗位: {target_role}")
        if years_exp:
            search_query_parts.append(f"工作年限: {years_exp}年")
        if location:
            search_query_parts.append(f"期望城市: {location}")
        if skills:
            search_query_parts.append(f"技能: {', '.join(skills)}")
        if work_exp:
            exp_strs = [f"{e.get('company', '')} {e.get('position', '')}" for e in work_exp]
            search_query_parts.append(f"工作经历: {'; '.join(exp_strs)}")
        if projects:
            proj_strs = []
            for p in projects:
                name = p.get("name", "")
                desc = p.get("description", "")
                tech = ", ".join(p.get("tech_stack", []))
                proj_strs.append(f"{name}({desc}) 技术栈: {tech}")
            search_query_parts.append(f"项目经验: {'; '.join(proj_strs)}")

        search_query = "\n".join(search_query_parts)

        # 第三步：联网搜索匹配岗位
        job_agent = JobSearchAgent(enable_search=True)
        result = job_agent.invoke(
            f"请在BOSS直聘(zhipin.com)、牛客网(nowcoder.com)、猎聘(liepin.com)、拉勾(lagou.com)等招聘网站上，"
            f"搜索与以下候选人信息匹配的招聘岗位：\n\n{search_query}"
        )
        result = json.loads(result)

        return {
            "code": 1,
            "message": "success",
            "data": {
                "resume_info": resume_info,
                **result
            }
        }
    finally:
        shutil.rmtree(upload_dir, ignore_errors=True)
