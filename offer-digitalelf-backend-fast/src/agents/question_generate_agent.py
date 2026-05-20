from .agent import create_agent, Agent


class QuestionGenerateAgent(Agent):
    def __init__(self, model_name: str = None, temperature: float = 0, enable_search: bool = False):
        if model_name is None:
            model_name = Agent.aliyun_config.get("question_generate_model")
        agent = create_agent(model_name, "question_generate", "question_generate", temperature, enable_search)
        super().__init__(agent.client, agent.system_prompt)
