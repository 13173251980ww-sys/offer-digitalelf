from .agent import create_agent, Agent


class FollowUpAgent(Agent):
    def __init__(self, model_name: str = None, temperature: float = 0):
        if model_name is None:
            model_name = Agent.aliyun_config.get("follow_up_model", "qwen-plus")
        agent = create_agent(model_name, "follow_up", "follow_up", temperature)
        super().__init__(agent.client, agent.system_prompt)
