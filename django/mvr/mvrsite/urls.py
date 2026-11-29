# -*- coding: utf-8 -*-
"""
Created on Sun Nov  1 13:40:03 2025

@author: Pasco
"""

"""
URL configuration for mvrsite project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .forms import CustomPasswordChangeView
from django.contrib.auth import views as auth_views
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    # path("accounts/password_reset/", auth_views.PasswordResetView.as_view(form_class=CustomPasswordChangeView)),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('accounts/', include('django.contrib.auth.urls')),
    path("users/", include("users.urls")),
    path("polls/", include("polls.urls")),
    path("meals/", include("meals.urls")),
    path('admin/', admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
