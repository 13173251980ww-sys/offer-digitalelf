from .agent import create_agent, Agent

class FinalReportAgent(Agent):
    def __init__(self, model_name: str = None, temperature: float = 0):
        if model_name is None:
            model_name = Agent.aliyun_config.get("final_report_model")
        agent = create_agent(model_name, "final_report", "final_report", temperature)
        super().__init__(agent.client, agent.system_prompt)