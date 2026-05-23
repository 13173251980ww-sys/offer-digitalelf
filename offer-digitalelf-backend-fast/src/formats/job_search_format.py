JOB_SEARCH_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["jobs", "search_summary"],
    "properties": {
        "jobs": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["title", "company", "location", "source", "match_reason"],
                "properties": {
                    "title": {"type": "string"},
                    "company": {"type": "string"},
                    "location": {"type": "string"},
                    "salary": {"type": ["string", "null"]},
                    "requirements": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                    "description": {"type": ["string", "null"]},
                    "source": {"type": "string"},
                    "url": {"type": ["string", "null"]},
                    "match_score": {"type": "number"},
                    "match_reason": {"type": "string"},
                },
            },
        },
        "search_summary": {"type": "string"},
    },
}

RESPONSE_FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "job_search_result",
        "strict": True,
        "schema": JOB_SEARCH_SCHEMA,
    },
}
