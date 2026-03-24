from langchain_groq import ChatGroq
from Job_description.core.interfaces import LLMClient
from Job_description.core.config import LLMConfig


class GroqLLMClient(LLMClient):
    def __init__(self):
        self.client = ChatGroq(
            groq_api_key=LLMConfig.GROQ_API_KEY,
            model=LLMConfig.MODEL_NAME,
            temperature=LLMConfig.TEMPERATURE,
            max_tokens=LLMConfig.MAX_INPUT_CHARS
        )

    async def generate(self, prompt) -> str:
        if isinstance(prompt, list):
            prompt = "\n".join([f"{msg['role']}: {msg['content']}" for msg in prompt])
        response = await self.client.agenerate(messages=[{"role": "user", "content": prompt}])
        return response.generations[0][0].text