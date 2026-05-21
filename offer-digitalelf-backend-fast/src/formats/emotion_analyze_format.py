EMOTION_ANALYZE_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "emotion",
        "confidence",
        "nervousness_level",
        "confidence_level",
        "engagement_level",
    ],
    "properties": {
        "emotion": {
            "type": "string",
            "enum": ["专注", "紧张", "自信", "思考", "平静", "困惑", "疲劳", "其他"],
        },
        "confidence": {
            "type": "number",
            "minimum": 0.0,
            "maximum": 1.0,
        },
        "nervousness_level": {
            "type": "number",
            "minimum": 0.0,
            "maximum": 1.0,
        },
        "confidence_level": {
            "type": "number",
            "minimum": 0.0,
            "maximum": 1.0,
        },
        "engagement_level": {
            "type": "number",
            "minimum": 0.0,
            "maximum": 1.0,
        },
    },
}

EMOTION_ANALYZE_FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "emotion_analyze",
        "strict": True,
        "schema": EMOTION_ANALYZE_SCHEMA,
    },
}

RESPONSE_FORMAT = EMOTION_ANALYZE_FORMAT
