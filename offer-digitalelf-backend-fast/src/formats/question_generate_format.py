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
