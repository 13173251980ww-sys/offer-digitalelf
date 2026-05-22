RESUME_OPTIMIZE_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "optimized_resume",
        "improvements",
        "skills_analysis",
        "overall_assessment",
        "score",
    ],
    "properties": {
        "optimized_resume": {
            "type": "object",
            "additionalProperties": False,
            "required": [
                "name",
                "target_role",
                "years_experience",
                "skills",
                "summary",
                "work_experience",
                "projects",
                "education",
            ],
            "properties": {
                "name": {"type": "string"},
                "target_role": {"type": "string"},
                "years_experience": {"type": ["number", "null"]},
                "skills": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "summary": {"type": "string"},
                "work_experience": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "additionalProperties": False,
                        "required": ["company", "position", "start_date", "end_date", "description"],
                        "properties": {
                            "company": {"type": "string"},
                            "position": {"type": "string"},
                            "start_date": {"type": "string"},
                            "end_date": {"type": "string"},
                            "description": {"type": "string"},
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
                            "name": {"type": "string"},
                            "role": {"type": "string"},
                            "description": {"type": "string"},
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
                            "school": {"type": "string"},
                            "degree": {"type": "string"},
                            "major": {"type": "string"},
                            "graduation_year": {"type": "string"},
                        },
                    },
                },
            },
        },
        "improvements": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["section", "title", "original", "suggested", "reason"],
                "properties": {
                    "section": {
                        "type": "string",
                        "enum": ["summary", "skills", "work_experience", "projects", "education", "overall"],
                    },
                    "title": {"type": "string"},
                    "original": {"type": "string"},
                    "suggested": {"type": "string"},
                    "reason": {"type": "string"},
                },
            },
        },
        "skills_analysis": {
            "type": "object",
            "additionalProperties": False,
            "required": ["strengths", "missing_keywords", "suggested_additions"],
            "properties": {
                "strengths": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "missing_keywords": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "suggested_additions": {
                    "type": "array",
                    "items": {"type": "string"},
                },
            },
        },
        "overall_assessment": {"type": "string"},
        "score": {"type": "integer", "minimum": 0, "maximum": 100},
    },
}

RESPONSE_FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "resume_optimize",
        "strict": True,
        "schema": RESUME_OPTIMIZE_SCHEMA,
    },
}
