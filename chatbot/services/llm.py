from litellm import completion

from chatbot.providers.registry import ProviderRegistry


class LLMService:

    def __init__(self, provider):
        config = ProviderRegistry.get(provider)

        if not config.api_key:
            raise ValueError(
                f"Missing environment variable: {config.api_key_env}"
            )

        if not config.model:
            raise ValueError(
                f"Missing environment variable: {config.model_env}"
            )

        self.provider = config.id
        self.model = config.full_model
        self.api_key = config.api_key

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
