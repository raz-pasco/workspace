"""
Created on Wed Nov  18 19:05:03 2026

@author: Pasco
"""

from django.contrib.auth.models import AbstractUser
from django.db import models

# Create your models here.
class User(AbstractUser):
    age = models.PositiveIntegerField()
    height = models.FloatField()
    gender = models.CharField(max_length=20)
    longevity_goal = models.BooleanField(
        default=True
    )
    REQUIRED_FIELDS = ["age", "height", "gender"]