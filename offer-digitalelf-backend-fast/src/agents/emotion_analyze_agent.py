from .agent import create_agent, Agent


class EmotionAnalyzeAgent(Agent):
    def __init__(self, model_name: str = None, temperature: float = 0):
        if model_name is None:
            model_name = Agent.aliyun_config.get("emotion_analyze_model", "qwen3-vl-plus")
        agent = create_agent(model_name, "emotion_analyze", "emotion_analyze", temperature)
        super().__init__(agent.client, agent.system_prompt)
