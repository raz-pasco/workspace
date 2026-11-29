# -*- coding: utf-8 -*-
"""
Created on Sat Nov  21 13:17:03 2025

@author: Pasco
"""

from django import forms
from django.utils import timezone

from .models import Meal


class MealForm(forms.ModelForm):
    eaten_at = forms.DateTimeField(
        initial=timezone.localtime,
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(
            format="%Y-%m-%dT%H:%M",
            attrs={
                "class": "form-control",
                "type": "datetime-local",
            },
        ),
    )

    class Meta:
        model = Meal
        fields = ("meal_type", "eaten_at", "photo")
        widgets = {
            "meal_type": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Meal type",
            }),
            "photo": forms.ClearableFileInput(attrs={
                "class": "form-control",
            }),
        }