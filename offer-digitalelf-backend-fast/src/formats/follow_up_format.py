FOLLOW_UP_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "need_follow_up",
        "follow_up_question",
        "follow_up_reference",
        "reason",
    ],
    "properties": {
        "need_follow_up": {
            "type": "boolean",
        },
        "follow_up_question": {
            "type": "string",
        },
        "follow_up_reference": {
            "type": "string",
        },
        "reason": {
            "type": "string",
        },
    },
}

FOLLOW_UP_FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "follow_up_analyze",
        "strict": True,
        "schema": FOLLOW_UP_SCHEMA,
    },
}

RESPONSE_FORMAT = FOLLOW_UP_FORMAT
