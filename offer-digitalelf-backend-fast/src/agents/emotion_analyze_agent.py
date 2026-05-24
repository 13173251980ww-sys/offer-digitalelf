"""
表情分析 Agent (LangGraph 节点: emotion_start / emotion_stop)

通过摄像头实时采集候选人面部图像，使用视觉模型分析表情情绪。
分析维度包括：情绪标签、自信度、紧张度、参与度。

关键依赖：
  - qwen3-vl-plus 视觉模型 (DashScope / Apache 2.0 License)
  - OpenCV / opencv-python (Apache 2.0 License) - 摄像头采集
"""
from .agent import create_agent, Agent


class EmotionAnalyzeAgent(Agent):
    """表情分析 Agent：摄像头画面 → 情绪分析结果。

    在面试全程持续运行，每 3 秒分析一次候选人表情。
    分析结果通过 WebSocket 实时推送至前端，
    同时用于 score_analyze 节点作为自信表现评分的参考。
    """

    def __init__(self, model_name: str = None, temperature: float = 0):
        """初始化表情分析 Agent。

        Args:
            model_name: 模型名称，默认从 config.yaml 读取
            temperature: 采样温度
        """
        if model_name is None:
            model_name = Agent.aliyun_config.get("emotion_analyze_model", "qwen3-vl-plus")
        agent = create_agent(model_name, "emotion_analyze", "emotion_analyze", temperature)
        super().__init__(agent.client, agent.system_prompt)
