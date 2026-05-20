RESUME_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "name",
        "phone",
        "email",
        "target_role",
        "years_experience",
        "skills",
        "work_experience",
        "projects",
        "education",
        "summary",
    ],
    "properties": {
        "name": {"type": ["string", "null"]},
        "phone": {"type": ["string", "null"]},
        "email": {"type": ["string", "null"]},
        "target_role": {"type": ["string", "null"]},
        "years_experience": {"type": ["number", "null"]},
        "skills": {
            "type": "array",
            "items": {"type": "string"},
        },
        "work_experience": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["company", "position", "start_date", "end_date", "description"],
                "properties": {
                    "company": {"type": ["string", "null"]},
                    "position": {"type": ["string", "null"]},
                    "start_date": {"type": ["string", "null"]},
                    "end_date": {"type": ["string", "null"]},
                    "description": {"type": ["string", "null"]},
                },
            },
        },
        "projects": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["name", "role", "description", "tech_stack"],
                "properties": {
                    "name": {"type": ["string", "null"]},
                    "role": {"type": ["string", "null"]},
                    "description": {"type": ["string", "null"]},
                    "tech_stack": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                },
            },
        },
        "education": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["school", "degree", "major", "graduation_year"],
                "properties": {
                    "school": {"type": ["string", "null"]},
                    "degree": {"type": ["string", "null"]},
                    "major": {"type": ["string", "null"]},
                    "graduation_year": {"type": ["string", "null"]},
                },
            },
        },
        "summary": {"type": ["string", "null"]},
    },
}

RESPONSE_FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "resume_extract",
        "strict": True,
        "schema": RESUME_SCHEMA,
    },
}