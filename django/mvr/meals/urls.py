from django.urls import path

from .views import MealUploadView, MealCreateView, MealListCreateAPI, MealListView

app_name = "meals"

urlpatterns = [
    path("upload/", MealUploadView.as_view(), name="upload"),
    path("", MealListView.as_view(), name="list"),
    path("create/", MealCreateView.as_view(), name="create"),
    path("api/", MealListCreateAPI.as_view(), name="api-list-create"),
]