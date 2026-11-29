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

from PIL import Image
from django.conf import settings

from nutrition.models import Food as Nutrition


@lru_cache(maxsize=1)
def _get_moondream_model():
    try:
        import moondream as md
    except ImportError as exc:
        raise RuntimeError(
            "The moondream package is not installed."
        ) from exc

    if getattr(settings, "MOONDREAM_PROVIDER", "local") == "cloud":
        api_key = getattr(settings, "MOONDREAM_API_KEY", "")
        if not api_key:
            raise RuntimeError("MOONDREAM_API_KEY is not configured.")
        return md.vl(api_key=api_key)

    model_name = getattr(
        settings,
        "MOONDREAM_LOCAL_MODEL",
        "moondream3.1-9B-A2B",
    )
    return md.photon(model_name)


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

    model = _get_moondream_model()
    image = _decode_image(image_base64)
    result = model.query(image, prompt)
    if "answer" not in result:
        raise RuntimeError("Moondream returned no answer.")
    answer = result["answer"]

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

    model = _get_moondream_model()
    result = model.chat([
        {"role": "user", "content": prompt}
    ])

    message = result.get("message")
    if isinstance(message, dict) and isinstance(message.get("content"), str):
        return message["content"]
    if isinstance(result.get("answer"), str):
        return result["answer"]

    raise RuntimeError("Moondream returned no recommendation.")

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