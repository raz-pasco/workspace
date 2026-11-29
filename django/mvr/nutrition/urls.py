"""
Created on Wed Nov  18 10:28:03 2026

@author: Pasco
"""

from rest_framework.routers import DefaultRouter
from .views import FoodViewSet

router = DefaultRouter()
router.register('foods', FoodViewSet)

urlpatterns = router.urls