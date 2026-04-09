"""
URL configuration for audit app.

Defines API endpoints for security scanning.
"""

from django.urls import path
from . import views

app_name = 'audit'

urlpatterns = [
    # Main scan endpoints
    path('scan/', views.scan_code, name='scan-code'),
    path('quick-scan/', views.quick_scan, name='quick-scan'),
    
    # Results endpoints
    path('audit/<uuid:audit_id>/', views.get_audit_results, name='get-audit-results'),
    path('audits/', views.list_audits, name='list-audits'),
    
    # Health check
    path('health/', views.health_check, name='health-check'),
]