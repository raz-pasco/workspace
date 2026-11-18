# -*- coding: utf-8 -*-
"""
Created on Sun Nov  18 08:02:03 2026

@author: Pasco
"""
from rest_framework import serializers
from .models import Question

class QuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ['id', 'question_text', 'pub_date']
