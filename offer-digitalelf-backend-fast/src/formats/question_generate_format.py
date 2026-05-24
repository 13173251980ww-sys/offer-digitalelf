"""
面试题生成响应格式 (JSON Schema)

定义 QuestionGenerateAgent 的结构化输出格式。
模型需要生成恰好 10 道面试题，每道题包含题号、问题文本和参考答案。
"""

# 面试题 JSON Schema —— 限定 10 道题 (minItems=maxItems=10)
INTERVIEW_QUESTION_SCHEMA = {
    "type": "array",
    "minItems": 10,
    "maxItems": 10,
    "items": {
        "type": "object",
        "additionalProperties": False,
        "required": ["no", "question", "answer"],
        "properties": {
            "no": {
                "type": "integer",
                "minimum": 1,
                "maximum": 10
            },
            "question": {
                "type": "string"
            },
            "answer": {
                "type": "string"
            }
        }
    }
}

INTERVIEW_RESPONSE_FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "interview_questions",
        "strict": True,
        "schema": INTERVIEW_QUESTION_SCHEMA,
    },
}


RESPONSE_FORMAT = INTERVIEW_RESPONSE_FORMAT
