"""
LangGraph 面试流程状态机 —— AI 面试系统的核心编排引擎

基于 LangGraph StateGraph (MIT License) 构建的面试流水线，支持：
  - 条件分支：根据评分结果自动决定追问/下一题/结束
  - 循环回退：追问后重新进入问答循环
  - 人工中断 (Interrupt)：每道题回答阶段暂停等待用户输入
  - 并行取答案：服务端语音识别与前端文本输入竞速，任一通道先返回即采纳

状态机流程：
  START → 简历解析 → 情绪分析启动 → 问题生成 → 提问 → 等待回答(Interrupt)
     → 评分分析 → 追问决策 → [追问 → 提问] 或 [下一题 → 提问] 或 [结束 → 最终报告]
     → 情绪停止 → END

关键依赖：
  - LangGraph (MIT License) - StateGraph 状态机、Interrupt 人机协作、MemorySaver 状态持久化
  - LangChain (MIT License) - LLM 调用抽象层
  - DashScope SDK (Apache 2.0) - 通义千问模型调用
"""

import asyncio
import json
from langgraph.graph import StateGraph, START, END
from typing import TypedDict
from ..agents.resume_parse_agent import ResumeParseAgent
from ..agents.question_generate_agent import QuestionGenerateAgent
from ..agents.score_analyze_agent import ScoreAnalyzeAgent
from ..agents.final_report_agent import FinalReportAgent
from ..agents.follow_up_agent import FollowUpAgent
from ..utils.tts import synthesize_bytes, compute_volume_frames
import winsound  # Windows 原生音频播放 API
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import MemorySaver


class AgentState(TypedDict, total=False):
    """LangGraph 面试状态定义，贯穿所有节点的共享状态字典"""
    resume_image_path: str
    resume_info: dict           # 简历解析结果（结构化 JSON）
    interview_questions: list[dict]  # 生成的面试题列表
    current_index: int          # 当前题目索引
    decision: str               # 路由决策：next / follow_up / end
    interview_log: list[dict]   # 完整问答记录（含评分）
    final_report: dict          # 最终面试报告
    trace: list[str]            # 调试追踪日志
    pending_follow_up: dict | None  # 待处理的追问信息
    follow_up_count: int        # 当前题目追问次数（上限 3 次）


def resume_parse_node(state: AgentState) -> AgentState:
    """节点1：简历解析 —— 使用 Qwen3-VL 多模态模型从简历图片中提取结构化信息"""
    resume_parse_agent = ResumeParseAgent()
    image_path = state.get("resume_image_path", "")
    resume_info = resume_parse_agent.invoke_with_image("图片为待提取的简历", image_path)
    resume_info = json.loads(resume_info)
    state["resume_info"] = resume_info
    state["trace"].append("[简历解析]")
    return state


def emotion_start_node(state: AgentState) -> AgentState:
    """节点2：启动实时表情分析 —— 开启摄像头采集 + VL 模型面部情绪识别"""
    from ..utils.emotion_analyzer import get_emotion_analyzer
    analyzer = get_emotion_analyzer()
    analyzer.start()
    state["trace"].append("[表情分析启动]")
    return state


def question_generate_node(state: AgentState) -> AgentState:
    """节点3：面试题生成 —— 根据简历中的项目经历和技术栈，调用 AI 生成个性化面试题"""
    resume_info = state.get("resume_info", {})
    question_generate_agent = QuestionGenerateAgent(enable_search=True)

    projects = resume_info.get("projects", [])
    query_parts = []
    for project in projects:
        description = project.get("description")
        tech_stack = project.get("tech_stack", [])
        if description:
            query_parts.append(description)
        query_parts.extend(tech_stack)
    query = " ".join(query_parts)
    print("生成面试题的查询语句：" + query)

    interview_questions = question_generate_agent.invoke(query)
    interview_questions = json.loads(interview_questions)

    interview_questions = [
        {
            "no": item["no"],
            "question": item["question"],
            "answer": item["answer"],
        }
        for item in interview_questions
    ]

    print("生成的面试题：" + str(interview_questions))

    state["interview_questions"] = interview_questions
    state["trace"].append("[面试题生成]")
    return state


def question_ask_node(state: AgentState) -> AgentState:
    """节点4：提问 —— 发送当前题目或追问内容，若题库耗尽则标记结束"""
    pending = state.get("pending_follow_up")

    if pending:
        print("追问：" + pending["question"])
        state["trace"].append(f"[追问] 第{pending['original_question_no']}题追问: {pending['question']}")
        return state

    interview_questions = state.get("interview_questions", [])
    idx = state["current_index"]

    if idx < len(interview_questions):
        q = interview_questions[idx]
        print("当前面试题：" + str(q))
        state["trace"].append(f"[提问] 第{idx+1}题: {q['question']}")
    else:
        state["decision"] = "end"
        state["trace"].append("[提问] 题库已完成")

    return state


def answer_wait_node(state: AgentState) -> AgentState:
    """节点5：等待回答 —— LangGraph Interrupt 暂停，等待用户通过语音或文本输入答案。

    这是 LangGraph 人机协作模式的核心：graph 在此节点调用 interrupt() 挂起，
    外部通过 Command(resume=answer) 恢复执行并将用户答案注入状态机。
    """
    if state["decision"] == "end":
        return state

    pending = state.get("pending_follow_up")

    if pending:
        question_text = pending["question"]
        question_no = pending["original_question_no"]
        ref_answer = pending["reference_answer"]
    else:
        idx = state["current_index"]
        questions = state["interview_questions"]

        if idx < len(questions):
            current_q = questions[idx]
            question_text = current_q["question"]
            question_no = idx + 1
            ref_answer = current_q["answer"]
        else:
            state["decision"] = "end"
            return state

    answer = interrupt({
        "type": "answer_wait",
        "question_no": question_no,
        "question": question_text,
        "hint": "请输入你的回答",
    })

    entry = {
        "question_no": question_no,
        "question": question_text,
        "answer": answer,
        "reference_answer": ref_answer,
    }

    if pending:
        entry["type"] = "follow_up"
        entry["follow_up_to"] = question_no
        entry["follow_up_reason"] = pending.get("reason", "")

    state["interview_log"].append(entry)
    return state


def score_analyze_node(state: AgentState) -> AgentState:
    """节点6：评分分析 —— 结合答案内容 + 近30秒面部情绪数据，AI 五维评分（逻辑/技术/流畅度/覆盖度/自信）"""
    if state["decision"] == "end":
        return state

    log = state["interview_log"][-1]

    from ..utils.emotion_analyzer import get_emotion_analyzer
    analyzer = get_emotion_analyzer()
    emotion_data = analyzer.query_recent(seconds=30) if analyzer.is_running() else {}

    score_input = {
        **log,
        "emotion_data": emotion_data
    }

    score_analyze_agent = ScoreAnalyzeAgent()
    analysis = score_analyze_agent.invoke(json.dumps(score_input, ensure_ascii=False))

    analysis = json.loads(analysis)
    log["analysis"] = analysis
    log["emotion_data"] = emotion_data
    state["trace"].append(
        f"[分析] L={analysis.get('score_logic')} T={analysis.get('score_tech')} "
        f"F={analysis.get('score_fluency')} C={analysis.get('score_coverage')} "
        f"Conf={analysis.get('score_confidence')}"
    )

    print(f"[评分] 逻辑性={analysis.get('score_logic')} 技术正确性={analysis.get('score_tech')} "
          f"语言流畅度={analysis.get('score_fluency')} 关键词覆盖={analysis.get('score_coverage')} "
          f"自信表现={analysis.get('score_confidence')}")
    print(f"[优点] 优点：{'; '.join(analysis.get('pros', []))}")
    print(f"[不足] 不足：{'; '.join(analysis.get('cons', []))}")
    if analysis.get('emotion_notes'):
        print(f"[表情评价] {analysis['emotion_notes']}")
    return state


def follow_up_node(state: AgentState) -> AgentState:
    """节点7：追问决策 —— 根据评分结果判断是否需要追问。

    追问保护机制：
      1. 追问的回复不再追问（避免无限循环）
      2. 每题最多追问 3 次
      3. AI 评分结果为 "follow_up" 且存在不足项时才生成追问
    """
    if state["decision"] == "end":
        return state

    log = state["interview_log"][-1]

    if log.get("type") == "follow_up":
        state["decision"] = "next"
        state["trace"].append("[追问决策] 已是追问回复，跳过追问")
        return state

    if state.get("follow_up_count", 0) >= 3:
        state["decision"] = "next"
        state["trace"].append("[追问决策] 追问次数已达上限(3次)，跳过追问")
        return state

    analysis = log.get("analysis", {})
    suggestion = analysis.get("suggestion", "")
    cons = analysis.get("cons", [])

    if suggestion != "follow_up" or not cons:
        state["decision"] = "next"
        state["trace"].append("[追问决策] 无需追问")
        return state

    follow_up_input = {
        "original_question": log["question"],
        "reference_answer": log["reference_answer"],
        "candidate_answer": log["answer"],
        "cons": cons,
        "pros": analysis.get("pros", []),
    }

    follow_up_agent = FollowUpAgent()
    result = follow_up_agent.invoke(json.dumps(follow_up_input, ensure_ascii=False))
    result = json.loads(result)

    if result.get("need_follow_up"):
        state["pending_follow_up"] = {
            "question": result["follow_up_question"],
            "reference_answer": result["follow_up_reference"],
            "original_question_no": log["question_no"],
            "reason": result.get("reason", ""),
        }
        state["follow_up_count"] = state.get("follow_up_count", 0) + 1
        state["decision"] = "follow_up"
        state["trace"].append(f"[追问决策] 生成追问({state['follow_up_count']}/3): {result.get('reason')}")
        print(f"[追问] {result['follow_up_question']}")
    else:
        state["decision"] = "next"
        state["trace"].append("[追问决策] 分析后决定不追问")

    return state


def decision_node(state: AgentState) -> AgentState:
    """节点8：题号推进 —— 递增 current_index，清除 pending_follow_up，准备下一题"""
    if state["decision"] == "end":
        return state

    idx = state.get("current_index")
    state["current_index"] = idx + 1
    state["decision"] = "next"
    state["trace"].append(f"[决策] 进入第{idx+2}题")

    if state.get("pending_follow_up"):
        state["pending_follow_up"] = None

    return state


def final_report_node(state: AgentState) -> AgentState:
    """节点9：最终报告 —— 汇总所有问答记录与情绪数据，生成综合评估报告。

    关键设计：AI 模型生成的 avg_scores 会被程序计算的实际数学平均值覆写，
    防止 LLM 数值幻觉导致的评分偏差。
    """
    logs = state["interview_log"]
    resume_info = state["resume_info"]

    keys = ["score_logic", "score_tech", "score_fluency", "score_coverage", "score_confidence"]

    # 从实际评分数据计算各维度平均分（而非依赖 AI 模型生成）
    scored_logs = [log for log in logs if log.get("analysis")]
    if scored_logs:
        computed_avg_scores = {
            f"{k}_avg": round(sum(log["analysis"].get(k, 0) for log in scored_logs) / len(scored_logs), 1)
            for k in keys
        }
        computed_overall_avg = round(sum(computed_avg_scores.values()) / len(keys), 1)
    else:
        computed_avg_scores = {f"{k}_avg": 0 for k in keys}
        computed_overall_avg = 0

    final_report_agent = FinalReportAgent()

    parts = []
    parts.append("【候选人信息】")
    parts.append(f"姓名: {resume_info.get('name', '未知')}")
    parts.append(f"应聘岗位: {resume_info.get('target_role', '未知')}")
    parts.append(f"工作年限: {resume_info.get('years_experience', '未知')}")
    skills = resume_info.get("skills", [])
    if skills:
        parts.append(f"技能: {', '.join(skills)}")

    education = resume_info.get("education", [])
    if education:
        edu_strs = [f"{e.get('school', '')} {e.get('major', '')} {e.get('degree', '')}" for e in education]
        parts.append(f"教育背景: {'; '.join(edu_strs)}")

    work_exp = resume_info.get("work_experience", [])
    if work_exp:
        parts.append("工作经历:")
        for exp in work_exp:
            parts.append(f"  - {exp.get('company', '')} | {exp.get('position', '')} | {exp.get('start_date', '')} ~ {exp.get('end_date', '')}")
            if exp.get('description'):
                parts.append(f"    描述: {exp['description']}")

    projects = resume_info.get("projects", [])
    if projects:
        parts.append("项目经历:")
        for proj in projects:
            parts.append(f"  - {proj.get('name', '')} | 角色: {proj.get('role', '')}")
            if proj.get('description'):
                parts.append(f"    描述: {proj['description']}")
            if proj.get('tech_stack'):
                parts.append(f"    技术栈: {', '.join(proj['tech_stack'])}")

    parts.append("\n【面试问答与评分】")
    for i, log in enumerate(logs):
        analysis = log.get("analysis", {})
        parts.append(f"\n--- 第{log.get('question_no', i+1)}题 ---")
        parts.append(f"问题: {log.get('question', '')}")
        parts.append(f"参考答案: {log.get('reference_answer', '')}")
        parts.append(f"考生回答: {log.get('answer', '')}")
        if analysis:
            parts.append(f"评分: 逻辑性={analysis.get('score_logic')} 技术={analysis.get('score_tech')} "
                         f"流畅度={analysis.get('score_fluency')} 覆盖度={analysis.get('score_coverage')} "
                         f"自信表现={analysis.get('score_confidence')}")
            if analysis.get('emotion_notes'):
                parts.append(f"表情评语: {analysis['emotion_notes']}")
            pros = analysis.get('pros', [])
            cons = analysis.get('cons', [])
            if pros:
                parts.append(f"优点: {'; '.join(pros)}")
            if cons:
                parts.append(f"不足: {'; '.join(cons)}")
            if analysis.get('summary'):
                parts.append(f"点评: {analysis['summary']}")

    # 传入计算好的平均分供 AI 参考
    parts.append(f"\n【各维度平均分（已计算，请直接使用以下数值）】")
    for k in keys:
        parts.append(f"{k}_avg: {computed_avg_scores[f'{k}_avg']:.1f}")
    parts.append(f"overall_avg: {computed_overall_avg:.1f}")

    from ..utils.emotion_analyzer import get_emotion_analyzer
    emotion_analyzer = get_emotion_analyzer()
    emotion_summary = emotion_analyzer.get_summary() if emotion_analyzer.is_running() else {}
    if emotion_summary:
        parts.append("\n【全程表情情感分析】")
        parts.append(f"主导情绪: {emotion_summary.get('overall_dominant_emotion', 'N/A')}")
        dist = emotion_summary.get('emotion_distribution', {})
        if dist:
            dist_str = ' '.join(f'{k}:{v*100:.0f}%' for k, v in dist.items())
            parts.append(f"情绪分布: {dist_str}")
        parts.append(f"平均自信度: {emotion_summary.get('avg_confidence', 0):.2f}")
        parts.append(f"平均紧张度: {emotion_summary.get('avg_nervousness', 0):.2f}")
        parts.append(f"平均参与度: {emotion_summary.get('avg_engagement', 0):.2f}")

    interview_summary = "\n".join(parts)
    summary = final_report_agent.invoke(interview_summary)
    state["final_report"] = json.loads(summary)

    # 用实际计算的数值覆盖 AI 模型可能编造的 avg_scores 和 overall_avg
    state["final_report"]["avg_scores"] = computed_avg_scores
    state["final_report"]["overall_avg"] = round(computed_overall_avg, 1)

    print("面试报告已生成" + str(state["final_report"]))
    return state


def emotion_stop_node(state: AgentState) -> AgentState:
    """节点10：关闭表情分析 —— 停止摄像头采集线程，释放硬件资源"""
    from ..utils.emotion_analyzer import get_emotion_analyzer
    analyzer = get_emotion_analyzer()
    if analyzer.is_running():
        analyzer.stop()
        state["trace"].append("[表情分析关闭]")
    return state


def route_after_follow_up(state: AgentState) -> str:
    """条件路由：追问后根据 decision 决定下一步 —— 追问(question_ask) / 下一题(decision) / 结束(final_report)"""
    decision = state.get("decision", "")
    if decision == "follow_up":
        return "question_ask"
    if decision == "end":
        return "final_report"
    return "decision"


def route_after_decision(state: AgentState) -> str:
    """条件路由：题目推进后判断 —— 结束(final_report) 或继续下一题(question_ask)"""
    return "final_report" if state.get("decision") == "end" else "question_ask"


def build_graph():
    """构建并编译 LangGraph 面试状态图。

    节点拓扑（10 个节点 + 2 个条件路由）：

      START
        │
        ▼
      [resume_parse] ──→ [emotion_start] ──→ [question_generate]
                                                      │
                                                      ▼
      ┌──── [question_ask] ◄─────── [decision] ◄──────────────┐
      │         │                          ▲                    │
      │         ▼                          │ (next)             │
      │   [answer_wait] ◄─ Interrupt      │                    │
      │         │                          │                    │
      │         ▼                          │                    │
      │   [score_analyze]                  │                    │
      │         │                          │                    │
      │         ▼                          │                    │
      │   [follow_up] ──→ question_ask ────┘                    │
      │         │                                               │
      │         └──→ final_report ──→ [emotion_stop] ──→ END   │
      │                                                          │
      └──→ final_report ──→ [emotion_stop] ──→ END             │

    Returns:
        (compiled_graph, MemorySaver): 编译后的状态图及内存检查点存储器
    """
    checkpointer = MemorySaver()  # 内存检查点，存储 interrupt 挂起状态

    builder = StateGraph(AgentState)

    # 注册所有节点
    builder.add_node("resume_parse", resume_parse_node)
    builder.add_node("emotion_start", emotion_start_node)
    builder.add_node("question_generate", question_generate_node)
    builder.add_node("question_ask", question_ask_node)
    builder.add_node("decision", decision_node)
    builder.add_node("final_report", final_report_node)
    builder.add_node("emotion_stop", emotion_stop_node)
    builder.add_node("answer_wait", answer_wait_node)
    builder.add_node("score_analyze", score_analyze_node)
    builder.add_node("follow_up", follow_up_node)

    # 线性流程：简历解析 → 启动情绪分析 → 生成面试题 → 提问
    builder.add_edge(START, "resume_parse")
    builder.add_edge("resume_parse", "emotion_start")
    builder.add_edge("emotion_start", "question_generate")
    builder.add_edge("question_generate", "question_ask")
    builder.add_edge("question_ask", "answer_wait")
    builder.add_edge("answer_wait", "score_analyze")
    builder.add_edge("score_analyze", "follow_up")
    builder.add_conditional_edges("follow_up", route_after_follow_up, {
        "question_ask": "question_ask",
        "decision": "decision",
        "final_report": "final_report",
    })
    builder.add_conditional_edges("decision", route_after_decision, {
        "question_ask": "question_ask",
        "final_report": "final_report",
    })
    builder.add_edge("final_report", "emotion_stop")
    builder.add_edge("emotion_stop", END)

    graph = builder.compile(checkpointer=checkpointer)
    return graph, checkpointer


async def run_interview(session) -> None:
    """后台执行面试 Graph 的主协程。

    在每个 Interrupt 点的处理流程：
      1. 发送上一轮的评分结果（如果有新的）
      2. 合成 TTS 音频 + 计算口型帧 → WebSocket 推送给前端 (Live2D 张嘴)
      3. 发送问题文本给前端
      4. 服务端本地播放 TTS 音频 (winsound)
      5. 并行等待用户答案：语音识别 vs 前端文本输入，任一通道先返回即采纳
      6. 推送识别的回答给前端展示
      7. 通过 Command(resume=answer) 恢复 graph 执行

    Args:
        session: SessionManager 管理的面试会话对象，包含 WebSocket 队列、config 等
    """
    from ..utils.speech_input import get_user_answer

    graph, _ = build_graph()
    loop = asyncio.get_event_loop()

    initial_state = {
        "trace": [],
        "current_index": 0,
        "decision": "next",
        "interview_log": [],
        "follow_up_count": 0,
        "pending_follow_up": None,
        "resume_image_path": session.image_path,
    }

    try:
        # 首次执行：从简历解析到第一个 interrupt
        state = await loop.run_in_executor(None, graph.invoke, initial_state, session.config)
        prev_log_len = 0

        while True:
            current_state = graph.get_state(session.config)

            if not current_state.interrupts:
                break

            interrupt_data = current_state.interrupts[0].value

            # 发送上一轮的评分（如果有新增的）
            interview_log = state.get("interview_log", [])
            new_logs = interview_log[prev_log_len:]
            for log_entry in new_logs:
                if log_entry.get("analysis"):
                    await session.server_queue.put({
                        "type": "score",
                        "data": {
                            "question_no": log_entry["question_no"],
                            "scores": {
                                "score_logic": log_entry["analysis"].get("score_logic"),
                                "score_tech": log_entry["analysis"].get("score_tech"),
                                "score_fluency": log_entry["analysis"].get("score_fluency"),
                                "score_coverage": log_entry["analysis"].get("score_coverage"),
                                "score_confidence": log_entry["analysis"].get("score_confidence"),
                            },
                            "pros": log_entry["analysis"].get("pros", []),
                            "cons": log_entry["analysis"].get("cons", []),
                        }
                    })
            prev_log_len = len(interview_log)

            # 发送当前问题
            session.total_questions = len(state.get("interview_questions", []))
            session.current_index = state.get("current_index", 0)
            session.phase = "in_progress"

            question_text = interrupt_data["question"]
            question_no = interrupt_data["question_no"]

            # 1. 合成 TTS 音频
            audio_bytes = await loop.run_in_executor(None, synthesize_bytes, question_text)

            # 2. 计算音量帧并通过 WebSocket 发给前端（驱动 Live2D 张嘴）
            volume_frames = await loop.run_in_executor(None, compute_volume_frames, audio_bytes, 100)
            await session.server_queue.put({
                "type": "speaking",
                "data": {
                    "question_no": question_no,
                    "frames": volume_frames,
                    "frame_duration_ms": 100,
                }
            })

            # 3. 发送问题文本给前端
            await session.server_queue.put({
                "type": "question",
                "data": {
                    "question_no": question_no,
                    "question": question_text,
                }
            })

            # 4. 服务端本地播放 TTS 音频
            await loop.run_in_executor(None, winsound.PlaySound, audio_bytes, winsound.SND_MEMORY)

            # 5. 并行等待答案：语音输入（默认）和前端文本输入 同时可用，谁先到用谁
            voice_task = asyncio.create_task(
                asyncio.wait_for(loop.run_in_executor(None, get_user_answer), timeout=120)
            )
            text_task = asyncio.create_task(session.client_queue.get())

            done, pending = await asyncio.wait(
                [voice_task, text_task],
                return_when=asyncio.FIRST_COMPLETED
            )

            for task in pending:
                task.cancel()

            if done:
                answer = list(done)[0].result()
            else:
                answer = ""

            # 推送识别到的回答给前端展示
            await session.server_queue.put({
                "type": "answer",
                "data": {
                    "question_no": interrupt_data["question_no"],
                    "text": answer,
                }
            })

            # 恢复 graph 执行
            state = await loop.run_in_executor(
                None, graph.invoke, Command(resume=answer), session.config
            )

        # 面试结束，发送报告
        final_report = state.get("final_report", {})
        if final_report:
            await session.server_queue.put({
                "type": "report",
                "data": final_report
            })

            # 持久化到 MongoDB
            try:
                from ..utils.mongodb import save_report
                doc_id = await loop.run_in_executor(None, save_report, session.session_id, final_report)
                print(f"[MongoDB] 报告已保存: {doc_id}")
            except Exception as e:
                print(f"[MongoDB] 保存报告失败: {e}")
        else:
            print("[警告] final_report 为空，跳过保存")

        await session.server_queue.put({
            "type": "end",
            "data": {"message": "面试结束，感谢您的参与！"}
        })
        session.phase = "ended"

    except Exception as e:
        import traceback
        traceback.print_exc()
        await session.server_queue.put({
            "type": "error",
            "data": {"message": f"面试流程异常: {str(e)}"}
        })
        session.phase = "ended"
