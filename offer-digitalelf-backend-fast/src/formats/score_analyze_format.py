"""
答案评分响应格式 (JSON Schema)

定义 ScoreAnalyzeAgent 的结构化输出格式。
包含 5 个维度的评分（0-100）、优点、不足、点评、建议等。
suggestion 字段用于指导后续流程：next_question / follow_up / end。

注意：strict=False，因为评分结果中某些字段可能根据实际情况灵活出现。
"""

SCORE_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "score_logic",       # 逻辑性评分
        "score_tech",        # 技术正确性评分
        "score_fluency",     # 语言流畅度评分
        "score_coverage",    # 关键点覆盖评分
        "score_confidence",  # 自信/表现评分（结合表情分析）
        "pros",              # 优点列表
        "cons",              # 不足列表
        "summary",           # 总结
        "emotion_notes",     # 表情/情绪表现评价
        "suggestion",        # 后续建议: next_question / follow_up / end
    ],
    "properties": {
        "score_logic": {
            "type": "number",
            "minimum": 0,
            "maximum": 100,
            "description": "逻辑性评分 0-100",
        },
        "score_tech": {
            "type": "number",
            "minimum": 0,
            "maximum": 100,
            "description": "技术正确性评分 0-100",
        },
        "score_fluency": {
            "type": "number",
            "minimum": 0,
            "maximum": 100,
            "description": "语言流畅度评分 0-100",
        },
        "score_coverage": {
            "type": "number",
            "minimum": 0,
            "maximum": 100,
            "description": "关键点覆盖评分 0-100",
        },
        "score_confidence": {
            "type": "number",
            "minimum": 0,
            "maximum": 100,
            "description": "基于表情分析的综合自信/表现评分 0-100",
        },
        "pros": {
            "type": "array",
            "items": {"type": "string"},
        },
        "cons": {
            "type": "array",
            "items": {"type": "string"},
        },
        "summary": {
            "type": "string",
        },
        "emotion_notes": {
            "type": "string",
            "description": "对候选人表情/情绪表现的文字评价",
        },
        "suggestion": {
            "type": "string",
            "enum": ["next_question", "follow_up", "end"],  # 限制只能是这三个值
        },
    },
}

SCORE_FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "score_analyze",
        "strict": False,  # 非严格模式，允许一定灵活性
        "schema": SCORE_SCHEMA,
    },
}

RESPONSE_FORMAT = SCORE_FORMAT
