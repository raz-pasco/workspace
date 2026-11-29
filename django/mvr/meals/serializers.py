from rest_framework import serializers

from .models import Meal


class MealSerializer(serializers.ModelSerializer):
    class Meta:
        model = Meal
        fields = ("id", "user", "meal_type", "eaten_at", "photo")
        read_only_fields = ("id", "user")
