from .agent import create_agent, Agent


class ResumeOptimizeAgent(Agent):
    def __init__(self, model_name: str = None, temperature: float = 0.3):
        if model_name is None:
            model_name = Agent.aliyun_config.get("resume_optimize_model")
        agent = create_agent(model_name, "resume_optimize", "resume_optimize", temperature)
        super().__init__(agent.client, agent.system_prompt)
