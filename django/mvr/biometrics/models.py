"""
Created on Wed Nov  18 19:20:03 2026

@author: Pasco
"""

from django.conf import settings
# from accounts.models import User
from django.db import models

# Create your models here.
class Biomarker(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    hdl = models.FloatField()
    ldl = models.FloatField()
    glucose = models.FloatField()
    created_at = models.DateField()