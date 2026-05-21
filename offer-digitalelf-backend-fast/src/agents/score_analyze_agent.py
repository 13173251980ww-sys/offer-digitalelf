from .agent import create_agent, Agent

class ScoreAnalyzeAgent(Agent):
    def __init__(self, model_name: str = None, temperature: float = 0):
        if model_name is None:
            model_name = Agent.aliyun_config.get("score_analyze_model")
        agent = create_agent(model_name, "score_analyze", "score_analyze", temperature)
        super().__init__(agent.client, agent.system_prompt)