import json

from django.test import TestCase, override_settings
from unittest.mock import Mock, patch

from .services import _get_moondream_model, _ollama_generate, identify_foods


class MoondreamMealTests(TestCase):
    def setUp(self):
        _get_moondream_model.cache_clear()
        self.addCleanup(_get_moondream_model.cache_clear)

    def test_identify_foods_returns_parsed_json(self):
        image_base64 = "not-used-by-the-local-query"
        image = object()

        with override_settings(MOONDREAM_PROVIDER="local"):
            with patch("meals.services._decode_image", return_value=image), patch(
                "meals.services._ollama_generate",
                return_value='{"foods":[{"name":"rice","quantity":150}]}',
            ) as generate:
                result = identify_foods(image_base64)

        generate.assert_called_once()
        self.assertEqual(generate.call_args.args[1], image_base64)
        self.assertEqual(result["foods"][0]["name"], "rice")

    def test_ollama_request_uses_configured_model_and_image(self):
        response = Mock()
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=None)
        response.read.return_value = b'{"response":"ok"}'
        with override_settings(
            MOONDREAM_PROVIDER="local",
            MOONDREAM_LOCAL_MODEL="moondream",
            OLLAMA_BASE_URL="http://localhost:11434/",
        ):
            with patch("meals.services.urlopen", return_value=response) as open_url:
                result = _ollama_generate("describe", "encoded-image")

        request = open_url.call_args.args[0]
        self.assertEqual(request.full_url, "http://localhost:11434/api/generate")
        self.assertEqual(
            json.loads(request.data),
            {
                "model": "moondream",
                "prompt": "describe",
                "stream": False,
                "images": ["encoded-image"],
            },
        )
        self.assertEqual(result, "ok")
