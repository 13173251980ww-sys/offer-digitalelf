"""
表情分析响应格式 (JSON Schema)

定义 EmotionAnalyzeAgent 的结构化输出格式。
从单帧摄像头画面中分析：情绪标签、置信度、紧张度、自信度、参与度。
"""

EMOTION_ANALYZE_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "emotion",           # 情绪标签
        "confidence",        # 分析置信度
        "nervousness_level", # 紧张度 (0.0 ~ 1.0)
        "confidence_level",  # 自信度 (0.0 ~ 1.0)
        "engagement_level",  # 参与/专注度 (0.0 ~ 1.0)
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
