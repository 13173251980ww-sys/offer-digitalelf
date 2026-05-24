"""
追问决策 Agent (LangGraph 节点: follow_up)

分析评分结果，判断是否需要对候选人的回答进行追问。
如果候选人的回答存在不足（cons），则自动生成追问问题。

关键依赖：
  - qwen-plus 模型 (DashScope / Apache 2.0 License)
"""
from .agent import create_agent, Agent


class FollowUpAgent(Agent):
    """追问决策 Agent：评分结果 → 追问判断 + 追问问题生成。

    在 LangGraph 状态机中作为 follow_up 节点执行。
    最多允许 3 轮追问，避免无限追问循环。
    """

    def __init__(self, model_name: str = None, temperature: float = 0):
        """初始化追问决策 Agent。

        Args:
            model_name: 模型名称，默认从 config.yaml 读取
            temperature: 采样温度
        """
        if model_name is None:
            model_name = Agent.aliyun_config.get("follow_up_model", "qwen-plus")
        agent = create_agent(model_name, "follow_up", "follow_up", temperature)
        super().__init__(agent.client, agent.system_prompt)
