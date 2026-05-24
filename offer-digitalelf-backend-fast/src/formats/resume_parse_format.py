"""
简历解析响应格式 (JSON Schema)

定义 ResumeParseAgent 的结构化输出格式。
用于从简历图片中提取候选人基本信息、技能、工作经历、项目经验、教育背景等。
通过 LangChain 的 response_format 绑定强制模型按此 Schema 输出。
"""

# 简历解析 JSON Schema —— 定义模型必须输出的字段结构
RESUME_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "name",            # 姓名
        "phone",           # 电话
        "email",           # 邮箱
        "target_role",     # 目标岗位
        "years_experience",# 工作年限
        "skills",          # 技能列表
        "work_experience", # 工作经历
        "projects",        # 项目经验
        "education",       # 教育背景
        "summary",         # 个人概要
    ],
    "properties": {
        "name": {"type": ["string", "null"]},
        "phone": {"type": ["string", "null"]},
        "email": {"type": ["string", "null"]},
        "target_role": {"type": ["string", "null"]},
        "years_experience": {"type": ["number", "null"]},
        "skills": {
            "type": "array",
            "items": {"type": "string"},
        },
        "work_experience": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["company", "position", "start_date", "end_date", "description"],
                "properties": {
                    "company": {"type": ["string", "null"]},
                    "position": {"type": ["string", "null"]},
                    "start_date": {"type": ["string", "null"]},
                    "end_date": {"type": ["string", "null"]},
                    "description": {"type": ["string", "null"]},
                },
            },
        },
        "projects": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["name", "role", "description", "tech_stack"],
                "properties": {
                    "name": {"type": ["string", "null"]},
                    "role": {"type": ["string", "null"]},
                    "description": {"type": ["string", "null"]},
                    "tech_stack": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                },
            },
        },
        "education": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["school", "degree", "major", "graduation_year"],
                "properties": {
                    "school": {"type": ["string", "null"]},
                    "degree": {"type": ["string", "null"]},
                    "major": {"type": ["string", "null"]},
                    "graduation_year": {"type": ["string", "null"]},
                },
            },
        },
        "summary": {"type": ["string", "null"]},
    },
}

# LangChain response_format 包装 —— 绑定到 ChatTongyi 输出约束
RESPONSE_FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "resume_extract",
        "strict": True,  # strict=True 强制模型严格遵守 Schema
        "schema": RESUME_SCHEMA,
    },
}
