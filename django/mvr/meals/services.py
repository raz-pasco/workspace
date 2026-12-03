# -*- coding: utf-8 -*-
"""
Created on Sun Nov  22 11:25:03 2026

@author: Pasco
"""

import base64
import binascii
import json
from functools import lru_cache
from io import BytesIO
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from PIL import Image
from django.conf import settings

from nutrition.models import Food as Nutrition


@lru_cache(maxsize=1)
def _get_moondream_model():
    api_key = getattr(settings, "MOONDREAM_API_KEY", "")
    if not api_key:
        raise RuntimeError("MOONDREAM_API_KEY is not configured.")

    try:
        import moondream as md
    except ImportError as exc:
        raise RuntimeError(
            "The moondream package is not installed."
        ) from exc

    return md.vl(api_key=api_key)


def _ollama_generate(prompt, image_base64=None):
    payload = {
        "model": getattr(settings, "MOONDREAM_LOCAL_MODEL", "moondream"),
        "prompt": prompt,
        "stream": False,
    }
    if image_base64 is not None:
        payload["images"] = [image_base64]

    base_url = getattr(
        settings,
        "OLLAMA_BASE_URL",
        "http://localhost:11434",
    ).rstrip("/")
    request = Request(
        f"{base_url}/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(request, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"Ollama request failed with HTTP {exc.code}: {body}"
        ) from exc
    except URLError as exc:
        raise RuntimeError(f"Could not connect to Ollama: {exc.reason}") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError("Ollama returned invalid JSON.") from exc

    if not isinstance(result, dict) or not isinstance(result.get("response"), str):
        raise RuntimeError("Ollama returned no response.")
    return result["response"]


def _decode_image(image_base64):
    try:
        image_bytes = base64.b64decode(image_base64, validate=True)
        return Image.open(BytesIO(image_bytes)).convert("RGB")
    except (binascii.Error, OSError, ValueError) as exc:
        raise ValueError("The meal photo is not valid image data.") from exc


def _extract_json_object(text):
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start == -1 or end <= start:
            raise
        return json.loads(text[start:end + 1])


# identify foods
def identify_foods(image_base64):

    prompt = """
    Identify the foods visible in this image and estimate each quantity in grams.
    Return only valid JSON with this exact structure, without markdown or extra text:
    {"foods":[{"name":"food name","quantity":100}]}
    """

    image = _decode_image(image_base64)
    if getattr(settings, "MOONDREAM_PROVIDER", "local") == "cloud":
        result = _get_moondream_model().query(image, prompt)
        if "answer" not in result:
            raise RuntimeError("Moondream returned no answer.")
        answer = result["answer"]
    else:
        answer = _ollama_generate(prompt, image_base64)

    detected = _extract_json_object(answer)
    if not isinstance(detected, dict) or not isinstance(detected.get("foods"), list):
        raise RuntimeError("Moondream returned an invalid meal analysis.")

    return detected

# calculate nutrition
def calculate_nutrition(foods):

    calories = 0
    protein = 0
    carbs = 0
    fat = 0

    for food in foods:

        name = food["name"].lower()

        qty = food["quantity"]

        if name not in Nutrition.objects.values_list('name', flat=True):
            continue

        ref = Nutrition.objects.get(name=name)  

        factor = qty / 100

        calories += ref.calories * factor
        protein += ref.protein * factor
        carbs += ref.carbs * factor
        fat += ref.fats * factor

    return {
        "calories": round(calories, 1),
        "protein": round(protein, 1),
        "carbs": round(carbs, 1),
        "fat": round(fat, 1)
    }

# generate recommendations
def generate_recommendation(data):

    prompt = f"""
    Analyse :

    Calories : {data['calories']}
    Proteines : {data['protein']}
    Glucides : {data['carbs']}
    Lipides : {data['fat']}

    Tu es dieteticien.

    Donne 3 recommandations.
    """

    if getattr(settings, "MOONDREAM_PROVIDER", "local") == "cloud":
        result = _get_moondream_model().chat([
            {"role": "user", "content": prompt}
        ])
        message = result.get("message")
        if isinstance(message, dict) and isinstance(message.get("content"), str):
            return message["content"]
        if isinstance(result.get("answer"), str):
            return result["answer"]
        raise RuntimeError("Moondream returned no recommendation.")

    return _ollama_generate(prompt)

# analysis pipeline
def analyze_meal(image_base64):

    detected = identify_foods(image_base64)

    nutrition = calculate_nutrition(
        detected["foods"]
    )

    recommendation = (
        generate_recommendation(
            nutrition
        )
    )

    nutrition["recommendation"] = (
        recommendation
    )

    return nutrition