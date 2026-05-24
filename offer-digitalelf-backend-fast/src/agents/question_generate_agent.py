"""
面试题生成 Agent (LangGraph 节点: question_generate)

根据简历解析结果（项目描述、技能栈等）生成 10 道个性化面试题，
每题包含问题、参考答案。支持联网搜索获取最新技术信息。

关键依赖：
  - qwen-plus 模型 (DashScope / Apache 2.0 License)
  - 联网搜索能力 (enable_search)
"""
from .agent import create_agent, Agent


class QuestionGenerateAgent(Agent):
    """面试题生成 Agent：简历信息 → 10 道面试题。

    在 LangGraph 状态机中作为 question_generate 节点执行。
    根据简历中的项目经验和技术栈生成针对性的面试问题。
    """

    def __init__(self, model_name: str = None, temperature: float = 0, enable_search: bool = False):
        """初始化面试题生成 Agent。

        Args:
            model_name: 模型名称，默认从 config.yaml 读取
            temperature: 采样温度
            enable_search: 是否启用联网搜索获取实时技术信息
        """
        if model_name is None:
            model_name = Agent.aliyun_config.get("question_generate_model")
        agent = create_agent(model_name, "question_generate", "question_generate", temperature, enable_search)
        super().__init__(agent.client, agent.system_prompt)
