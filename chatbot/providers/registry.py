import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Provider:
    id: str
    name: str
    api_key_env: str
    model_env: str

    @property
    def api_key(self):
        return os.getenv(self.api_key_env)

    @property
    def model(self):
        return os.getenv(self.model_env)

    @property
    def is_configured(self):
        return bool(self.api_key and self.model)

    @property
    def full_model(self):
        if not self.model:
            raise ValueError(f"Missing {self.model_env}")

        return f"{self.id}/{self.model}"


class ProviderRegistry:

    _providers = {
        "gemini": Provider(
            id="gemini",
            name="Google Gemini",
            api_key_env="GEMINI_API_KEY",
            model_env="GEMINI_MODEL",
        ),
        "groq": Provider(
            id="groq",
            name="Groq",
            api_key_env="GROQ_API_KEY",
            model_env="GROQ_MODEL",
        ),
        "openai": Provider(
            id="openai",
            name="OpenAI",
            api_key_env="OPENAI_API_KEY",
            model_env="OPENAI_MODEL",
        ),
        "anthropic": Provider(
            id="anthropic",
            name="Anthropic",
            api_key_env="ANTHROPIC_API_KEY",
            model_env="ANTHROPIC_MODEL",
        ),
        "openrouter": Provider(
            id="openrouter",
            name="OpenRouter",
            api_key_env="OPENROUTER_API_KEY",
            model_env="OPENROUTER_MODEL",
        ),
        "deepseek": Provider(
            id="deepseek",
            name="DeepSeek",
            api_key_env="DEEPSEEK_API_KEY",
            model_env="DEEPSEEK_MODEL",
        ),
    }

    @classmethod
    def get(cls, provider_id):
        if provider_id not in cls._providers:
            raise ValueError(f"Unsupported provider: {provider_id}")

        return cls._providers[provider_id]

    @classmethod
    def all(cls):
        return list(cls._providers.values())

    @classmethod
    def available(cls):
        return [
            provider
            for provider in cls.all()
            if provider.is_configured
        ]
