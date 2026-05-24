"""
职位搜索 Agent（独立 API: /api-python/resume/job-search）

根据简历解析结果（目标岗位、技能、工作年限等），
在招聘网站（BOSS直聘、牛客网、猎聘、拉勾）上搜索匹配岗位。

关键依赖：
  - qwen-plus 模型 (DashScope / Apache 2.0 License)
  - 联网搜索能力 (enable_search=True)
"""
from .agent import create_agent, Agent


class JobSearchAgent(Agent):
    """职位搜索 Agent：简历信息 → 匹配招聘岗位推荐。

    独立于面试流程，通过 /api-python/resume/job-search 接口调用。
    启用联网搜索功能，自动查询主流招聘网站上的相关岗位。
    """

    def __init__(self, model_name: str = None, temperature: float = 0, enable_search: bool = True):
        """初始化职位搜索 Agent。

        Args:
            model_name: 模型名称，默认从 config.yaml 读取
            temperature: 采样温度
            enable_search: 是否启用联网搜索（默认开启）
        """
        if model_name is None:
            model_name = Agent.aliyun_config.get("job_search_model", "qwen-plus")
        agent = create_agent(model_name, "job_search", "job_search", temperature, enable_search)
        super().__init__(agent.client, agent.system_prompt)
