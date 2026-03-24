import json

class JdPromptBuilder:

    @staticmethod
    def question_for_field(field: str, JdData: dict) -> str:
        return(
            "You are a profesional recruiter.\n"
            "Ask ONE clear and concise question to fill the missing field.\n\n"
            "Return ONLY valid JSON with this exact shape:\n"
            '{"question":"<your question>"}\n\n'
            f"Field: {field}\n"
            f"current Jd data:\n{json.dumps(JdData, indent=2)}"
        )

    @staticmethod
    def validate_answer(field: str, answer: str) -> str:
        return(
            "You are validating a candidate's answer to a question about a job description field.\n"
            "Return ONLY valid JSON with this exact shape:\n"
            '{"verdict":"YES"} or {"verdict":"NO"}\n\n'
            f"Field: {field}\n"
            f"User answer: {answer}\n"
        )

    @staticmethod
    def reask_question(field: str) -> str:
        return(
            "The previous answer was inappropriate or invalid.\n"
            "Politely re-ask the question for the field.\n"
            "Return ONLY valid JSON with this exact shape:\n"
            '{"question":"<your question>"}\n\n'
            f"Field: {field}\n"
        ) 