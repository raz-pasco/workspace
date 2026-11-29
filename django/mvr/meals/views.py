import base64
import mimetypes

from rest_framework import status
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .form import MealForm
from .models import Meal, MealAnalysis
from .serializers import MealSerializer

from .services import analyze_meal


class MealUploadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        meal_id = request.data.get("meal_id")
        if not meal_id:
            return Response(
                {"error": "Please select a meal to analyze."},
                status=400,
            )

        meal = get_object_or_404(Meal, pk=meal_id, user=request.user)

        content_type, _ = mimetypes.guess_type(meal.photo.name)
        if content_type not in {
            "image/jpeg",
            "image/png",
            "image/gif",
            "image/webp",
        }:
            return Response(
                {"error": "The meal photo must be a JPEG, PNG, GIF, or WEBP image."},
                status=400,
            )

        with meal.photo.storage.open(meal.photo.name, "rb") as image_file:
            image_base64 = base64.b64encode(image_file.read()).decode("ascii")

        try:
            result = analyze_meal(image_base64)
        except (RuntimeError, ValueError) as exc:
            return Response(
                {"error": str(exc)},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        MealAnalysis.objects.create(
            meal=meal,
            calories=result["calories"],
            protein=result["protein"],
            carbs=result["carbs"],
            fats=result["fat"],
            analysis_result=result["recommendation"],
            recommendation=result["recommendation"],
        )

        return Response(result)

##############################


class MealListView(LoginRequiredMixin, ListView):
	model = Meal
	template_name = "meals/meal_list.html"
	context_object_name = "meals"

	def get_queryset(self):
		return Meal.objects.filter(user=self.request.user).order_by("-eaten_at")


class MealCreateView(LoginRequiredMixin, CreateView):
	model = Meal
	form_class = MealForm
	template_name = "meals/meal_form.html"
	success_url = reverse_lazy("meals:list")

	def form_valid(self, form):
		form.instance.user = self.request.user
		return super().form_valid(form)


class MealListCreateAPI(generics.ListCreateAPIView):
	serializer_class = MealSerializer
	permission_classes = [IsAuthenticated]

	def get_queryset(self):
		return Meal.objects.filter(user=self.request.user).order_by("-eaten_at")

	def perform_create(self, serializer):
		serializer.save(user=self.request.user)
