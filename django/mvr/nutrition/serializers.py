"""
Created on Wed Nov  18 10:20:03 2026

@author: Pasco
"""
from rest_framework import serializers
from .models import Food

class FoodSerializer(serializers.ModelSerializer):
    class Meta:
        model = Food
        fields = ['id', 'name', 'calories', 'protein', 'carbs', 'fats', 'fibers']