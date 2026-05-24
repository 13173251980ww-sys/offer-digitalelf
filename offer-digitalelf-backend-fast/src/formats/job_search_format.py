"""
职位搜索响应格式 (JSON Schema)

定义 JobSearchAgent 的结构化输出格式。
包含匹配的职位列表（含公司、地点、薪资、匹配度等）和搜索总结。
"""

JOB_SEARCH_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["jobs", "search_summary"],
    "properties": {
        "jobs": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["title", "company", "location", "source", "match_reason"],
                "properties": {
                    "title": {"type": "string"},          # 职位名称
                    "company": {"type": "string"},        # 公司名称
                    "location": {"type": "string"},       # 工作地点
                    "salary": {"type": ["string", "null"]}, # 薪资范围
                    "requirements": {                     # 岗位要求
                        "type": "array",
                        "items": {"type": "string"},
                    },
                    "description": {"type": ["string", "null"]}, # 职位描述
                    "source": {"type": "string"},         # 来源网站
                    "url": {"type": ["string", "null"]},  # 职位链接
                    "match_score": {"type": "number"},    # 匹配评分
                    "match_reason": {"type": "string"},   # 匹配原因
                },
            },
        },
        "search_summary": {"type": "string"},  # 搜索总结
    },
}

RESPONSE_FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "job_search_result",
        "strict": True,
        "schema": JOB_SEARCH_SCHEMA,
    },
}
