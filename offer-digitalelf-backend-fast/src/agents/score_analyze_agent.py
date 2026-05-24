"""
答案评分 Agent (LangGraph 节点: score_analyze)

对候选人的面试回答进行多维度评分，包括：
  - 逻辑性 (score_logic)
  - 技术正确性 (score_tech)
  - 语言流畅度 (score_fluency)
  - 关键点覆盖 (score_coverage)
  - 自信表现 (score_confidence，结合表情分析数据)

关键依赖：
  - qwen-plus 模型 (DashScope / Apache 2.0 License)
"""
from .agent import create_agent, Agent


class ScoreAnalyzeAgent(Agent):
    """答案评分 Agent：面试回答 + 表情数据 → 多维度评分。

    在 LangGraph 状态机中作为 score_analyze 节点执行。
    接收候选人的回答文本和实时表情分析数据，
    输出包含评分、优点、不足和建议的综合评估。
    """

    def __init__(self, model_name: str = None, temperature: float = 0):
        """初始化答案评分 Agent。

        Args:
            model_name: 模型名称，默认从 config.yaml 读取
            temperature: 采样温度，0 保证评分一致性
        """
        if model_name is None:
            model_name = Agent.aliyun_config.get("score_analyze_model")
        agent = create_agent(model_name, "score_analyze", "score_analyze", temperature)
        super().__init__(agent.client, agent.system_prompt)
