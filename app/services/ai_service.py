
QUIZ_SCHEMA = {
    "type": "object",

    "properties": {
        "questions": {
            "type": "array",

            "items": {
                "type": "object",

                "properties": {

                    "question": {
                        "type": "string"
                    },

                    "difficulty_score": {
                        "type": "integer",
                        "minimum": 7,
                        "maximum": 10
                    },

                    "options": {
                        "type": "object",

                        "properties": {
                            "A": {"type": "string"},
                            "B": {"type": "string"},
                            "C": {"type": "string"},
                            "D": {"type": "string"}
                        },

                        "required": ["A", "B", "C", "D"],
                        "additionalProperties": False
                    },

                    "correct_option": {
                        "type": "string",
                        "enum": ["A", "B", "C", "D"]
                    },

                    "explanation": {
                        "type": "string"
                    }
                },

                "required": [
                    "question",
                    "difficulty_score",
                    "options",
                    "correct_option",
                    "explanation"
                ],

                "additionalProperties": False
            }
        }
    },

    "required": ["questions"],
    "additionalProperties": False
}
