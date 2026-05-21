FINAL_REPORT_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "candidate",
        "interview_records",
        "avg_scores",
        "overall_avg",
        "summary",
        "emotion_analysis",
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
                        "required": ["score_logic", "score_tech", "score_fluency", "score_coverage", "score_confidence"],
                        "properties": {
                            "score_logic": {"type": "integer", "minimum": 0, "maximum": 100},
                            "score_tech": {"type": "integer", "minimum": 0, "maximum": 100},
                            "score_fluency": {"type": "integer", "minimum": 0, "maximum": 100},
                            "score_coverage": {"type": "integer", "minimum": 0, "maximum": 100},
                            "score_confidence": {"type": "integer", "minimum": 0, "maximum": 100},
                        },
                    },
                    "emotion_notes": {"type": "string"},
                },
            },
        },
        "avg_scores": {
            "type": "object",
            "additionalProperties": False,
            "required": ["score_logic_avg", "score_tech_avg", "score_fluency_avg", "score_coverage_avg", "score_confidence_avg"],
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
            "required": ["overall_dominant_emotion", "avg_confidence", "avg_nervousness", "avg_engagement"],
            "properties": {
                "overall_dominant_emotion": {"type": "string"},
                "emotion_distribution": {"type": "object"},
                "avg_confidence": {"type": "number"},
                "avg_nervousness": {"type": "number"},
                "avg_engagement": {"type": "number"},
                "comment": {"type": "string"},
            },
        },
    },
}

FINAL_REPORT_FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "final_report",
        "strict": True,
        "schema": FINAL_REPORT_SCHEMA,
    },
}

RESPONSE_FORMAT = FINAL_REPORT_FORMAT