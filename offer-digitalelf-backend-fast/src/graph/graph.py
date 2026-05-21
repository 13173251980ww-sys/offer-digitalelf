import json
from langgraph.graph import StateGraph, START, END
from typing import TypedDict
from ..agents.resume_parse_agent import ResumeParseAgent
from ..agents.question_generate_agent import QuestionGenerateAgent
from ..agents.score_analyze_agent import ScoreAnalyzeAgent
from ..agents.final_report_agent import FinalReportAgent
from ..agents.follow_up_agent import FollowUpAgent
from ..utils.tts import synthesize_and_play
from ..utils.speech_input import get_user_answer
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import MemorySaver

class AgentState(TypedDict, total=False):
    resume_info: dict
    interview_questions: list[dict]
    current_index: int
    decision: str
    interview_log: list[dict]
    final_report: dict
    trace: list[str]
    pending_follow_up: dict | None
    follow_up_count: int

def resume_parse_node(state: AgentState) -> AgentState:
    resume_parse_agent = ResumeParseAgent()

    resume_info = resume_parse_agent.invoke_with_image("图片为待提取的简历",r"E:\山东省软件设计大赛\比赛情况\简历测试.jpg")
    resume_info = json.loads(resume_info)
    state["resume_info"] = resume_info
    state['trace'].append("[简历解析]")
    return state
    
def emotion_start_node(state: AgentState) -> AgentState:
    from ..utils.emotion_analyzer import get_emotion_analyzer
    analyzer = get_emotion_analyzer()
    analyzer.start()
    state["trace"].append("[表情分析启动]")
    return state

def question_generate_node(state: AgentState) -> AgentState:
    resume_info=state.get("resume_info", {})
    question_generate_agent = QuestionGenerateAgent(enable_search=True)

    #拼接要搜索的问题
    projects = resume_info.get("projects", [])
    query_parts = []
    for project in projects:
        description = project.get("description")
        tech_stack = project.get("tech_stack", [])
        if description:
            query_parts.append(description)
        query_parts.extend(tech_stack)
    query = " ".join(query_parts)
    print("生成面试题的查询语句："+query)

    interview_questions=question_generate_agent.invoke(query)
    interview_questions=json.loads(interview_questions)

    interview_questions = [
    {
        "no": item["no"],
        "question": item["question"],
        "answer": item["answer"],
    }
    for item in interview_questions
    ]

    print("生成的面试题："+str(interview_questions))

    state["interview_questions"] = interview_questions
    state['trace'].append("[面试题生成]")
    return state

def question_ask_node(state: AgentState) -> AgentState:
    pending = state.get("pending_follow_up")

    if pending:
        print("追问："+pending["question"])
        synthesize_and_play(pending["question"])
        state['trace'].append(f"[追问] 第{pending['original_question_no']}题追问: {pending['question']}")
        return state

    interview_questions=state.get("interview_questions", [])

    idx=state["current_index"]

    if idx < len(interview_questions):
        q=interview_questions[idx]
        print("当前面试题："+str(q))
        synthesize_and_play(q["question"])
        state['trace'].append(f"[提问] 第{idx+1}题: {q['question']}")
    else:
        state["decision"]="end"
        state['trace'].append("[提问] 题库已完成")

    return state

def answer_wait_node(state: AgentState) -> AgentState:
    if state["decision"] =="end":
        return state

    pending = state.get("pending_follow_up")

    if pending:
        question_text = pending["question"]
        question_no = pending["original_question_no"]
        ref_answer = pending["reference_answer"]
    else:
        idx=state["current_index"]
        questions = state["interview_questions"]

        if idx < len(questions):
            current_q=questions[idx]
            question_text=current_q["question"]
            question_no=idx+1
            ref_answer=current_q["answer"]
        else:
            state["decision"]="end"
            return state

    #暂停图执行，等待外部输入
    answer=interrupt({
        "type": "answer_wait",
        "question_no": question_no,
        "question": question_text,
        "hint": "请输入你的回答"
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
    if state["decision"] =="end":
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
    state["trace"].append(f"[分析] L={analysis.get('score_logic')} T={analysis.get('score_tech')} F={analysis.get('score_fluency')} C={analysis.get('score_coverage')} Conf={analysis.get('score_confidence')}")

    print(f"[评分] 逻辑性={analysis.get('score_logic')} 技术正确性={analysis.get('score_tech')} 语言流畅度={analysis.get('score_fluency')} 关键词覆盖={analysis.get('score_coverage')} 自信表现={analysis.get('score_confidence')}")
    print(f"[优点] 优点：{'; '.join(analysis.get('pros', []))}")
    print(f"[不足] 不足：{'; '.join(analysis.get('cons', []))}")
    if analysis.get('emotion_notes'):
        print(f"[表情评价] {analysis['emotion_notes']}")
    return state

def follow_up_node(state: AgentState) -> AgentState:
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
    if state["decision"] =="end":
        return state

    idx=state.get("current_index")
    state["current_index"] = idx + 1
    state["decision"] = "next"
    state["trace"].append(f"[决策] 进入第{idx+2}题")
    print(f">> 进入第{idx+2}题...")

    if state.get("pending_follow_up"):
        state["pending_follow_up"] = None

    return state

def final_report_node(state: AgentState) -> AgentState:
    logs = state["interview_log"]
    resume_info = state["resume_info"]
    #计算平均分（每道题取五维度评分，再对所有题取平均）
    keys = ["score_logic", "score_tech", "score_fluency", "score_coverage", "score_confidence"]
    per_question = [
        sum(log["analysis"].get(k, 0) for k in keys) / 5
        for log in logs if log.get("analysis")
    ]
    avg = sum(per_question) / len(per_question) if per_question else 0

    final_report_agent = FinalReportAgent()

    # 汇总面试信息
    parts = []

    # 候选人信息
    parts.append("【候选人信息】")
    parts.append(f"姓名: {resume_info.get('name', '未知')}")
    parts.append(f"应聘岗位: {resume_info.get('target_role', '未知')}")
    parts.append(f"工作年限: {resume_info.get('years_experience', '未知')}")
    skills = resume_info.get("skills", [])
    if skills:
        parts.append(f"技能: {', '.join(skills)}")

    # 教育背景
    education = resume_info.get("education", [])
    if education:
        edu_strs = [f"{e.get('school', '')} {e.get('major', '')} {e.get('degree', '')}" for e in education]
        parts.append(f"教育背景: {'; '.join(edu_strs)}")

    # 工作经历
    work_exp = resume_info.get("work_experience", [])
    if work_exp:
        parts.append("工作经历:")
        for exp in work_exp:
            parts.append(f"  - {exp.get('company', '')} | {exp.get('position', '')} | {exp.get('start_date', '')} ~ {exp.get('end_date', '')}")
            if exp.get('description'):
                parts.append(f"    描述: {exp['description']}")

    # 项目经历
    projects = resume_info.get("projects", [])
    if projects:
        parts.append("项目经历:")
        for proj in projects:
            parts.append(f"  - {proj.get('name', '')} | 角色: {proj.get('role', '')}")
            if proj.get('description'):
                parts.append(f"    描述: {proj['description']}")
            if proj.get('tech_stack'):
                parts.append(f"    技术栈: {', '.join(proj['tech_stack'])}")

    # 面试问答与分析
    parts.append("\n【面试问答与评分】")
    for i, log in enumerate(logs):
        analysis = log.get("analysis", {})
        parts.append(f"\n--- 第{log.get('question_no', i+1)}题 ---")
        parts.append(f"问题: {log.get('question', '')}")
        parts.append(f"参考答案: {log.get('reference_answer', '')}")
        parts.append(f"考生回答: {log.get('answer', '')}")
        if analysis:
            parts.append(f"评分: 逻辑性={analysis.get('score_logic')} 技术={analysis.get('score_tech')} 流畅度={analysis.get('score_fluency')} 覆盖度={analysis.get('score_coverage')} 自信表现={analysis.get('score_confidence')}")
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

    # 整体平均分
    parts.append(f"\n【综合平均分】{avg:.1f}/100")

    # 全程表情情感分析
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
    print("面试报告已生成"+str(state["final_report"]))
    return state

def emotion_stop_node(state: AgentState) -> AgentState:
    from ..utils.emotion_analyzer import get_emotion_analyzer
    analyzer = get_emotion_analyzer()
    if analyzer.is_running():
        analyzer.stop()
        state["trace"].append("[表情分析关闭]")
    return state

def route_after_follow_up(state: AgentState) -> str:
    """追问后的路由：追问→提问，结束→报告，其他→决策"""
    decision = state.get("decision", "")
    if decision == "follow_up":
        return "question_ask"
    if decision == "end":
        return "final_report"
    return "decision"

def route_after_decision(state: AgentState) -> str:
    """决策后的路由：结束则生成报告，否则继续提问"""
    return "final_report" if state.get("decision") == "end" else "question_ask"

builder = StateGraph(AgentState)
builder.add_node("resume_parse",resume_parse_node)
builder.add_node("emotion_start", emotion_start_node)
builder.add_node("question_generate", question_generate_node)
builder.add_node("question_ask", question_ask_node)
builder.add_node("decision", decision_node)
builder.add_node("final_report", final_report_node)
builder.add_node("emotion_stop", emotion_stop_node)
builder.add_node("answer_wait", answer_wait_node)
builder.add_node("score_analyze", score_analyze_node)
builder.add_node("follow_up", follow_up_node)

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

graph = builder.compile(checkpointer=MemorySaver())

config = {"configurable": {"thread_id": "session-1"}}

# 首次运行，会停在第一个 interrupt
state = graph.invoke(
    {"trace": [], "current_index": 0, "decision": "next", "interview_log": [], "follow_up_count": 0, "pending_follow_up": None},
    config=config,
)

# 循环：等待用户语音/键盘输入，然后恢复执行
while True:
    user_input = get_user_answer()
    if user_input.lower() == "quit":
        break
    state = graph.invoke(Command(resume=user_input), config=config)

    



