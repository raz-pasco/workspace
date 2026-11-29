"""
Created on Wed Nov  18 19:09:03 2026

@author: Pasco
"""

from django.conf import settings
from django.db import models
# from accounts.models import User

# Create your models here.
class Meal(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE )
    meal_type = models.CharField(
        max_length=50
    )
    eaten_at = models.DateTimeField()
    photo = models.ImageField(
        upload_to="meals/"
    )

class MealAnalysis(models.Model):
    meal = models.ForeignKey(Meal, on_delete=models.CASCADE)
    analysis_result = models.TextField()
    calories = models.FloatField()
    protein = models.FloatField()
    carbs = models.FloatField()
    fats = models.FloatField()
    recommendation = models.TextField()