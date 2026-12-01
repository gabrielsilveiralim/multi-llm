import os
from litellm import completion

class LLMService:
    PROVIDERS = {
        "gemini": {
            "model": os.getenv("GEMINI_MODEL", "gemini-3.8-flash"),
            "api_key": "GEMINI_API_KEY",
        },
        "groq": {
            "model": os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
            "api_key": "GROQ_API_KEY",
        },
    }

    def __init__(self, provider):
        if provider not in self.PROVIDERS:
            raise ValueError("Unsupported provider.")

        config = self.PROVIDERS[provider]

        self.provider = provider
        self.model = f"{provider}/{config['model']}"
        self.api_key = os.getenv(config["api_key"])

        if not self.api_key:
            raise ValueError(
                f"Missing environment variable: {config['api_key']}"
            )

    def chat(self, messages):
        response = completion(
            model=self.model,
            messages=messages,
            api_key=self.api_key,
            stream=True,
            timeout=60,
        )

        for chunk in response:
            if chunk.choices:
                content = chunk.choices[0].delta.content

                if content:
                    yield content
