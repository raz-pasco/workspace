from django.test import TestCase
from django.test import override_settings
from types import ModuleType
from unittest.mock import Mock, patch

from .services import _get_moondream_model, identify_foods


class MoondreamMealTests(TestCase):
    def setUp(self):
        _get_moondream_model.cache_clear()
        self.addCleanup(_get_moondream_model.cache_clear)

    def test_identify_foods_returns_parsed_json(self):
        image_base64 = "not-used-by-the-local-query"
        image = object()

        with override_settings(MOONDREAM_PROVIDER="local"):
            with patch("meals.services._get_moondream_model") as get_model, patch(
                "meals.services._decode_image",
                return_value=image,
            ):
                get_model.return_value.query.return_value = {
                    "answer": '{"foods":[{"name":"rice","quantity":150}]}'
                }
                result = identify_foods(image_base64)

        get_model.return_value.query.assert_called_once()
        self.assertIs(get_model.return_value.query.call_args.args[0], image)
        self.assertEqual(result["foods"][0]["name"], "rice")

    def test_local_model_uses_photon_without_api_key(self):
        photon = Mock()
        sdk = ModuleType("moondream")
        sdk.photon = photon
        with override_settings(
            MOONDREAM_PROVIDER="local",
            MOONDREAM_LOCAL_MODEL="moondream3.1-9B-A2B",
            MOONDREAM_API_KEY="",
        ):
            with patch.dict("sys.modules", {"moondream": sdk}):
                _get_moondream_model()

        photon.assert_called_once_with("moondream3.1-9B-A2B")
