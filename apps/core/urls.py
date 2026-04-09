"""
URL configuration for core app.

Defines core API endpoints.
"""

from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('health/', views.health_check, name='health-check'),
]