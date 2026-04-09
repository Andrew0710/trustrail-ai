"""
Views for core app.

Provides basic API endpoints and health checks.
"""

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json


@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """
    Health check endpoint for the entire application.
    """
    return Response({
        'status': 'healthy',
        'service': 'TrustRail AI',
        'version': '1.0.0',
        'timestamp': '2025-01-01T00:00:00Z'
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def api_info(request):
    """
    API information endpoint.
    """
    return Response({
        'name': 'TrustRail AI API',
        'version': '1.0.0',
        'description': 'AI-powered security analysis for code, prompts, and agent actions',
        'endpoints': {
            'scan': '/api/scan/ - POST - Analyze code/prompts for security issues',
            'quick_scan': '/api/quick-scan/ - POST - Quick analysis endpoint',
            'audit_results': '/api/audit/{id}/ - GET - Get detailed audit results',
            'list_audits': '/api/audits/ - GET - List recent audits',
            'health': '/api/health/ - GET - Health check',
        },
        'features': [
            'Secret detection',
            'PII exposure detection',
            'Code vulnerability analysis',
            'AI-powered analysis with Claude 3.5 Sonnet',
            'Risk scoring and remediation suggestions'
        ]
    })


@csrf_exempt
def demo_webhook(request):
    """
    Demo webhook endpoint for testing GitHub/GitLab integration.
    """
    if request.method == 'POST':
        try:
            payload = json.loads(request.body)
            
            # Log the webhook payload
            print(f"Webhook received: {payload}")
            
            return JsonResponse({
                'status': 'received',
                'message': 'Webhook processed successfully',
                'payload_keys': list(payload.keys()) if isinstance(payload, dict) else []
            })
            
        except json.JSONDecodeError:
            return JsonResponse({
                'status': 'error',
                'message': 'Invalid JSON payload'
            }, status=400)
    
    return JsonResponse({
        'status': 'ok',
        'message': 'Webhook endpoint ready'
    })