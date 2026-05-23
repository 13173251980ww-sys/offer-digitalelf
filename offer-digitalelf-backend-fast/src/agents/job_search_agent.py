from .agent import create_agent, Agent


class JobSearchAgent(Agent):
    def __init__(self, model_name: str = None, temperature: float = 0, enable_search: bool = True):
        if model_name is None:
            model_name = Agent.aliyun_config.get("job_search_model", "qwen-plus")
        agent = create_agent(model_name, "job_search", "job_search", temperature, enable_search)
        super().__init__(agent.client, agent.system_prompt)
