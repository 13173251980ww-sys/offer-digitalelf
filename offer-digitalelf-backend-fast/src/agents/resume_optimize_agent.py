"""
简历优化 Agent（独立 API: /api-python/resume/optimize）

分析简历解析结果，提供改进建议，包括：
  - 优化版简历内容
  - 逐项改进对比
  - 技能分析（优势/缺失关键词/建议补充）
  - 整体评分

关键依赖：
  - qwen-plus 模型 (DashScope / Apache 2.0 License)
"""
from .agent import create_agent, Agent


class ResumeOptimizeAgent(Agent):
    """简历优化 Agent：原始简历 → 优化建议 + 改进对比。

    独立于面试流程，通过 /api-python/resume/optimize 接口调用。
    对简历各模块（概要、技能、工作经历、项目经验、教育背景）
    提供具体的改进建议和优化后的文本。
    """

    def __init__(self, model_name: str = None, temperature: float = 0.3):
        """初始化简历优化 Agent。

        Args:
            model_name: 模型名称，默认从 config.yaml 读取
            temperature: 采样温度，0.3 保证一定创造性
        """
        if model_name is None:
            model_name = Agent.aliyun_config.get("resume_optimize_model")
        agent = create_agent(model_name, "resume_optimize", "resume_optimize", temperature)
        super().__init__(agent.client, agent.system_prompt)
