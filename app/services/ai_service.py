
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
                "content": """
                Generate exactly 10 challenging questions about DNA replication.

                Difficulty distribution:
                - 8 questions with scores 7 or 8.
                - 2 questions with scores 9 or 10.

                Every question must contain:
                - Exactly four options (A, B, C, D).
                - Exactly one correct option.
                - A brief one-line explanation.

                Focus on application, analysis and multi-step reasoning.
                Avoid basic definition-based questions.
                """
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

        max_completion_tokens=6000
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

quiz_data = test_groq_request()

def validate_quiz_data(quiz_data, question_count):
        
    if not isinstance(quiz_data,dict):
        raise ValueError("Quiz data must be a Dictionary")

    questions = quiz_data.get("questions")
    if not isinstance(questions,list):
        raise ValueError("Questions must be presented in a list")
    
    if len(questions) != question_count:
        raise ValueError(f"Expected questions :{question_count} but Recieved : {len(questions)} questions")
    
    
    for question in questions:
        if not isinstance(question,dict):
            raise ValueError("Every Question must be a dictionary")
        
        required_fields = [
            "question",
            "difficulty_score",
            "options",
            "correct_option",
            "explanation"
        ]
        
        for field in required_fields:
            if field not in question:
              raise ValueError(f" {field} is missing")
        
        options = question.get("options")
        correct_option = question.get("correct_option")
        explanation = question.get("explanation")
        difficulty_score = question.get("difficulty_score")

        question_text = question.get("question")
        if not isinstance(question_text, str) or not question_text.strip():
            raise ValueError("Question must be a non-empty string.")
        
        
        if not isinstance(options, dict):
            raise ValueError("Options must be a dictionary.")
          
        if set(options.keys()) != {"A", "B", "C", "D"}:
            raise ValueError("Options must contain exactly A, B, C and D.")
        
        for option_text in options.values():
            if not isinstance(option_text,str) or not option_text.strip():
                raise ValueError("Options cant be empty")


        
        if correct_option not in ["A","B","C","D"]:
            raise ValueError (f"Correct option must be one among A/B/C/D ")

        
        
        if not isinstance(explanation,str) or not explanation.strip():
            raise ValueError("Explanation must be present")

        

        if not isinstance(difficulty_score, int) or isinstance(difficulty_score, bool):
            raise ValueError("Difficulty score must be an integer.")
        
        if difficulty_score not in range(7,11):
            raise ValueError("Quetion not accepted")


    return 





    