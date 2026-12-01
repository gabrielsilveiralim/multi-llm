import os
from unittest.mock import patch

from django.test import SimpleTestCase

from chatbot.providers.registry import ProviderRegistry
from chatbot.services.llm import LLMService


class ProviderRegistryTests(SimpleTestCase):

    def test_registered_providers(self):
        expected = {
            "gemini",
            "groq",
            "openai",
            "anthropic",
            "openrouter",
            "deepseek",
        }

        providers = {
            provider.id
            for provider in ProviderRegistry.all()
        }

        self.assertEqual(providers, expected)

    def test_get_provider(self):
        provider = ProviderRegistry.get("gemini")

        self.assertEqual(provider.id, "gemini")
        self.assertEqual(provider.name, "Google Gemini")

    def test_invalid_provider(self):
        with self.assertRaises(ValueError):
            ProviderRegistry.get("invalid")

    @patch.dict(os.environ, {}, clear=True)
    def test_no_configured_providers(self):
        self.assertEqual(ProviderRegistry.available(), [])

    @patch.dict(os.environ, {
        "GEMINI_API_KEY": "test-key",
        "GEMINI_MODEL": "test-model",
    }, clear=True)
    def test_configured_provider(self):
        provider = ProviderRegistry.get("gemini")

        self.assertTrue(provider.is_configured)
        self.assertEqual(
            provider.full_model,
            "gemini/test-model",
        )

    @patch.dict(os.environ, {
        "GEMINI_API_KEY": "test-key",
    }, clear=True)
    def test_missing_model(self):
        provider = ProviderRegistry.get("gemini")

        self.assertFalse(provider.is_configured)

        with self.assertRaises(ValueError):
            _ = provider.full_model

    @patch.dict(os.environ, {
        "GROQ_API_KEY": "test-key",
        "GROQ_MODEL": "test-model",
    }, clear=True)
    def test_available_providers(self):
        providers = ProviderRegistry.available()

        self.assertEqual(len(providers), 1)
        self.assertEqual(providers[0].id, "groq")


class LLMServiceTests(SimpleTestCase):

    @patch.dict(os.environ, {}, clear=True)
    def test_missing_api_key(self):
        with self.assertRaises(ValueError):
            LLMService("gemini")

    @patch.dict(os.environ, {
        "GEMINI_API_KEY": "test-key",
    }, clear=True)
    def test_missing_model(self):
        with self.assertRaises(ValueError):
            LLMService("gemini")

    @patch.dict(os.environ, {
        "GEMINI_API_KEY": "test-key",
        "GEMINI_MODEL": "test-model",
    }, clear=True)
    def test_service_configuration(self):
        service = LLMService("gemini")

        self.assertEqual(service.provider, "gemini")
        self.assertEqual(service.model, "gemini/test-model")

    def test_unsupported_provider(self):
        with self.assertRaises(ValueError):
            LLMService("invalid")
