
import os
import groq
import json
from dotenv import load_dotenv


# --------------------------------------------------
# 1. ENVIRONMENT CONFIGURATION
# --------------------------------------------------

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("No valid API key present.")

client = groq.Groq(api_key=GROQ_API_KEY)


# --------------------------------------------------
# 2. FIRST GROQ API REQUEST
# --------------------------------------------------

def test_groq_request():

    response = client.chat.completions.create (

        model="openai/gpt-oss-120b",

        messages=[
            {
                "role": "system",
                "content": "You are DELVE, an educational quiz assistant."
            },
            {
                "role": "user",
                "content": "Generate exactly ONE challenging question about DNA replication. Give it difficulty score 8, exactly four options, one correct option and a one-line explanation."
            }
        ],
        response_format = {
            "type" : "json_schema",
            "json_schema" : {
                "name" : "delve_quiz",
                "strict" : True,
                "schema" : QUIZ_SCHEMA
            }
        },

        max_completion_tokens=1000
    )
    print("Token usage:", response.usage)
    return json.loads(response.choices[0].message.content)


# --------------------------------------------------
# 3. QUIZ JSON SCHEMA
# --------------------------------------------------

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

                        "required": [
                            "A",
                            "B",
                            "C",
                            "D"
                        ],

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




    