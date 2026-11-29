"""
Created on Wed Nov  18 19:25:03 2026

@author: Pasco
"""

# from accounts.models import User
from django.conf import settings
from django.db import models

# Create your models here.
class LongevityScore(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    nutrition_score = models.IntegerField()
    sleep_score = models.IntegerField()
    activity_score = models.IntegerField()
    cardio_score = models.IntegerField()
    final_score = models.IntegerField()