"""
简历解析 Agent (LangGraph 节点: resume_parse)

使用视觉模型 qwen3-vl-plus 从简历图片中提取结构化信息，
包括姓名、联系方式、技能、工作经历、项目经验、教育背景等。

关键依赖：
  - qwen3-vl-plus 视觉理解模型 (DashScope / Apache 2.0 License)
"""
from .agent import create_agent, Agent


class ResumeParseAgent(Agent):
    """简历解析 Agent：图片 → 结构化 JSON。

    使用视觉语言模型从上传的简历图片中提取关键信息，
    作为后续面试流程的基础数据。
    """

    def __init__(self, model_name: str = None, temperature: float = 0):
        """初始化简历解析 Agent。

        Args:
            model_name: 模型名称，默认从 config.yaml 读取
            temperature: 采样温度，0 保证输出确定性
        """
        if model_name is None:
            model_name = Agent.aliyun_config.get("resume_parse_model")
        agent = create_agent(model_name, "resume_parse", "resume_parse", temperature)
        super().__init__(agent.client, agent.system_prompt)
