"""
最终报告 Agent (LangGraph 节点: final_report)

汇总所有面试记录（问答、评分、表情分析）生成最终评估报告。
报告由程序计算各维度平均分，AI 模型负责生成总结性文字描述。

关键依赖：
  - qwen-turbo 模型 (DashScope / Apache 2.0 License)
"""
from .agent import create_agent, Agent


class FinalReportAgent(Agent):
    """最终报告 Agent：面试数据 → 综合评估报告。

    在 LangGraph 状态机中作为 final_report 节点执行。
    接收完整的面试记录、各维度平均分和表情分析数据，
    生成结构化的评估报告（包含候选人信息、问答记录、评分、情绪分析）。
    """

    def __init__(self, model_name: str = None, temperature: float = 0):
        """初始化最终报告 Agent。

        Args:
            model_name: 模型名称，默认从 config.yaml 读取
            temperature: 采样温度
        """
        if model_name is None:
            model_name = Agent.aliyun_config.get("final_report_model")
        agent = create_agent(model_name, "final_report", "final_report", temperature)
        super().__init__(agent.client, agent.system_prompt)
