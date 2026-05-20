from .agent import create_agent, Agent


class ResumeParseAgent(Agent):
    def __init__(self, model_name: str = None, temperature: float = 0):
        if model_name is None:
            model_name = Agent.aliyun_config.get("resume_parse_model")
        agent = create_agent(model_name, "resume_parse", "resume_parse", temperature)
        super().__init__(agent.client, agent.system_prompt)
