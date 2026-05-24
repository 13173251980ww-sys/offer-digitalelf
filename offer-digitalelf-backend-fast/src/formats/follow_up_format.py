"""
追问决策响应格式 (JSON Schema)

定义 FollowUpAgent 的结构化输出格式。
判断是否需要追问，如果需要则生成追问问题、参考答案和原因说明。
"""

FOLLOW_UP_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "need_follow_up",       # 是否需要追问
        "follow_up_question",   # 追问问题
        "follow_up_reference",  # 追问参考答案
        "reason",               # 追问原因
    ],
    "properties": {
        "need_follow_up": {
            "type": "boolean",
        },
        "follow_up_question": {
            "type": "string",
        },
        "follow_up_reference": {
            "type": "string",
        },
        "reason": {
            "type": "string",
        },
    },
}

FOLLOW_UP_FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "follow_up_analyze",
        "strict": True,
        "schema": FOLLOW_UP_SCHEMA,
    },
}

RESPONSE_FORMAT = FOLLOW_UP_FORMAT
