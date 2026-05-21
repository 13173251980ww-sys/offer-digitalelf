SCORE_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "score_logic",
        "score_tech",
        "score_fluency",
        "score_coverage",
        "score_confidence",
        "pros",
        "cons",
        "summary",
        "emotion_notes",
        "suggestion",
    ],
    "properties": {
        "score_logic": {
            "type": "integer",
            "minimum": 0,
            "maximum": 100,
        },
        "score_tech": {
            "type": "integer",
            "minimum": 0,
            "maximum": 100,
        },
        "score_fluency": {
            "type": "integer",
            "minimum": 0,
            "maximum": 100,
        },
        "score_coverage": {
            "type": "integer",
            "minimum": 0,
            "maximum": 100,
        },
        "score_confidence": {
            "type": "integer",
            "minimum": 0,
            "maximum": 100,
            "description": "基于表情分析的综合自信/表现评分",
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
            "enum": ["next_question", "follow_up", "end"],
        },
    },
}

SCORE_FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "score_analyze",
        "strict": True,
        "schema": SCORE_SCHEMA,
    },
}

RESPONSE_FORMAT = SCORE_FORMAT
