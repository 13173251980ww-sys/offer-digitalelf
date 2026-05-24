"""
最终报告响应格式 (JSON Schema)

定义 FinalReportAgent 的结构化输出格式。
包含候选人信息、面试记录（问答 + 评分）、各维度平均分、情绪分析等。

注意：strict=False，因为报告生成时需要一定灵活性；
avg_scores 和 overall_avg 由程序实际计算后覆盖。
"""

FINAL_REPORT_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "candidate",           # 候选人信息
        "interview_records",   # 面试记录列表
        "avg_scores",          # 各维度平均分
        "overall_avg",         # 总平均分
        "summary",             # 总结评价
        "emotion_analysis",    # 情绪分析汇总
    ],
    "properties": {
        "candidate": {
            "type": "object",
            "additionalProperties": False,
            "required": ["name", "target_role"],
            "properties": {
                "name": {"type": "string"},
                "target_role": {"type": "string"},
                "years_experience": {"type": ["number", "null"]},
                "skills": {
                    "type": "array",
                    "items": {"type": "string"},
                },
            },
        },
        "interview_records": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["question_no", "question", "answer", "scores"],
                "properties": {
                    "question_no": {"type": "integer"},
                    "question": {"type": "string"},
                    "answer": {"type": "string"},
                    "scores": {
                        "type": "object",
                        "additionalProperties": False,
                        "required": [
                            "score_logic", "score_tech", "score_fluency",
                            "score_coverage", "score_confidence",
                        ],
                        "properties": {
                            "score_logic": {"type": "number", "minimum": 0, "maximum": 100},
                            "score_tech": {"type": "number", "minimum": 0, "maximum": 100},
                            "score_fluency": {"type": "number", "minimum": 0, "maximum": 100},
                            "score_coverage": {"type": "number", "minimum": 0, "maximum": 100},
                            "score_confidence": {"type": "number", "minimum": 0, "maximum": 100},
                        },
                    },
                    "emotion_notes": {"type": "string"},  # 该题的表情评语
                },
            },
        },
        "avg_scores": {
            "type": "object",
            "additionalProperties": False,
            "required": [
                "score_logic_avg", "score_tech_avg", "score_fluency_avg",
                "score_coverage_avg", "score_confidence_avg",
            ],
            "properties": {
                "score_logic_avg": {"type": "number"},
                "score_tech_avg": {"type": "number"},
                "score_fluency_avg": {"type": "number"},
                "score_coverage_avg": {"type": "number"},
                "score_confidence_avg": {"type": "number"},
            },
        },
        "overall_avg": {
            "type": "number",
        },
        "summary": {
            "type": "string",
        },
        "emotion_analysis": {
            "type": "object",
            "required": [
                "overall_dominant_emotion", "avg_confidence",
                "avg_nervousness", "avg_engagement",
            ],
            "properties": {
                "overall_dominant_emotion": {"type": "string"},  # 全程主导情绪
                "emotion_distribution": {"type": "object"},       # 情绪分布
                "avg_confidence": {"type": "number"},              # 平均自信度
                "avg_nervousness": {"type": "number"},             # 平均紧张度
                "avg_engagement": {"type": "number"},              # 平均参与度
                "comment": {"type": "string"},                     # 情绪总结
            },
        },
    },
}

FINAL_REPORT_FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "final_report",
        "strict": False,  # 非严格模式，报告需要一定灵活性
        "schema": FINAL_REPORT_SCHEMA,
    },
}

RESPONSE_FORMAT = FINAL_REPORT_FORMAT
