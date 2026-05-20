import json
from langgraph.graph import StateGraph, START, END
from typing import TypedDict
from ..agents.resume_parse_agent import ResumeParseAgent
from ..agents.question_generate_agent import QuestionGenerateAgent
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import MemorySaver

class AgentState(TypedDict, total=False):
    resume_info: dict
    interview_questions: list[dict]
    current_index: int
    decision: str
    trace: list[str]

def resume_parse_node(state: AgentState) -> AgentState:
    resume_parse_agent = ResumeParseAgent()

    resume_info = resume_parse_agent.invoke_with_image("图片为待提取的简历",r"E:\山东省软件设计大赛\比赛情况\简历测试.jpg")
    resume_info = json.loads(resume_info)
    print("解析的简历信息："+(str)(resume_info))
    state["resume_info"] = resume_info
    state['trace'].append("[简历解析]")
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
    interview_questions=state.get("interview_questions", [])

    idx=state["current_index"]

    if idx < len(interview_questions):
        q=interview_questions[idx]
        print("当前面试题："+str(q))
        state['trace'].append(f"[提问] 第{idx+1}题: {q['question']}")
    else:
        state["decision"]="end"
        state['trace'].append("[提问] 题库已完成")

    return state

def answer_wait_node(state: AgentState) -> AgentState:
    if state["decision"] =="end":
        return state
    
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

    print(f"收到回答：{answer}")
    return state

def report_node(state: AgentState) -> AgentState:

    print("生成面试报告")
    return state
    
    
def decision_node(state: AgentState) -> AgentState:
    if state["decision"] =="end":
        return state
    
    idx=state.get("current_index")    

    state["current_index"] = idx + 1
    state["decision"] = "next"
    state["trace"].append(f"[决策] 进入第{idx+2}题")
    print(f">> 进入第{idx+2}题...")

    return state


def route_after_decision(state: AgentState) -> str:
    """决策后的路由：结束则生成报告，否则继续提问"""
    return "report" if state.get("decision") == "end" else "question_ask"

builder = StateGraph(AgentState)
builder.add_node("resume_parse",resume_parse_node)
builder.add_node("question_generate", question_generate_node)
builder.add_node("question_ask", question_ask_node)
builder.add_node("decision", decision_node)
builder.add_node("report", report_node)
builder.add_node("answer_wait", answer_wait_node)

builder.add_edge(START, "resume_parse")
builder.add_edge("resume_parse", "question_generate")
builder.add_edge("question_generate", "question_ask")
builder.add_edge("question_ask", "answer_wait")
builder.add_edge("answer_wait", "decision")
builder.add_conditional_edges("decision", route_after_decision, {
    "question_ask": "question_ask",
    "report": "report",
})
builder.add_edge("report",END)


graph = builder.compile(checkpointer=MemorySaver())

config = {"configurable": {"thread_id": "session-1"}}

# 首次运行，会停在第一个 interrupt
state = graph.invoke(
    {"trace": [], "current_index": 0, "decision": "next"},
    config=config,
)
print("最终状态：" + str(state))

# 循环：等待用户终端输入，然后恢复执行
while True:
    user_input = input("\n请输入你的回答（输入 quit 退出）: ")
    if user_input.lower() == "quit":
        break
    state = graph.invoke(Command(resume=user_input), config=config)
    print("最终状态：" + str(state))

    



