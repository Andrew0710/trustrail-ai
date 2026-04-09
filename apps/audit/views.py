"""
API views for TrustRail AI audit endpoints.

Provides REST API for security scanning and analysis.
"""

import uuid
from rest_framework import status, viewsets, views
from rest_framework.response import Response
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.parsers import JSONParser
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from .models import SecurityAudit, RiskReport, Finding, RemediationSuggestion
from .serializers import (
    SecurityAuditSerializer,
    RiskReportSerializer,
    ScanRequestSerializer,
    ScanResponseSerializer
)
from .services import AnalysisService
from ..core.models import Project


@api_view(['POST'])
@permission_classes([AllowAny])  # Allow unauthenticated for demo
def scan_code(request):
    """
    Main scan endpoint for analyzing code/prompts.
    
    Accepts code content and returns security analysis results.
    """
    serializer = ScanRequestSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response({
            'error': 'Invalid request',
            'details': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        content = serializer.validated_data['content']
        source_type = serializer.validated_data.get('source_type', 'prompt')
        source_id = serializer.validated_data.get('source_id', str(uuid.uuid4()))
        
        # Get or create default project
        project, created = Project.objects.get_or_create(
            name='Demo Project',
            defaults={
                'repository_url': 'https://github.com/demo/trustrail-demo',
                'provider': 'github',
                'is_active': True,
                'owner': None
            }
        )
        
        # Perform analysis
        analysis_service = AnalysisService()
        audit = analysis_service.analyze_content(
            content=content,
            source_type=source_type,
            source_id=source_id,
            project=project
        )
        
        # Prepare response
        response_data = {
            'audit_id': str(audit.id),
            'risk_score': audit.risk_score,
            'status': audit.status,
            'total_findings': audit.findings.get('total_findings', 0),
            'findings_by_category': audit.findings.get('by_category', {}),
            'findings_by_severity': audit.findings.get('by_severity', {}),
            'detailed_findings': [],
            'remediation_suggestions': []
        }
        
        # Add detailed findings from the database
        for finding in audit.audit_findings.all():
            response_data['detailed_findings'].append({
                'id': str(finding.id),
                'type': finding.type,
                'title': finding.title,
                'description': finding.description,
                'severity': finding.severity,
                'location': finding.location,
                'confidence': finding.confidence,
                'evidence': finding.evidence
            })
            
            # Add remediation suggestions if available
            try:
                remediation = RemediationSuggestion.objects.get(finding=finding)
                response_data['remediation_suggestions'].append({
                    'finding_id': str(finding.id),
                    'suggestion': remediation.suggestion,
                    'code_example': remediation.code_example
                })
            except RemediationSuggestion.DoesNotExist:
                pass
        
        return Response(response_data, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'error': 'Analysis failed',
            'message': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])  # Allow unauthenticated for demo
def get_audit_results(request, audit_id):
    """
    Retrieve results of a previous audit.
    """
    try:
        audit = SecurityAudit.objects.get(id=audit_id)
        serializer = SecurityAuditSerializer(audit)
        
        # Get related risk reports
        risk_reports = RiskReport.objects.filter(audit=audit)
        reports_serializer = RiskReportSerializer(risk_reports, many=True)
        
        return Response({
            'audit': serializer.data,
            'risk_reports': reports_serializer.data
        }, status=status.HTTP_200_OK)
        
    except SecurityAudit.DoesNotExist:
        return Response({
            'error': 'Audit not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([AllowAny])  # Allow unauthenticated for demo
def list_audits(request):
    """
    List all security audits (for demo purposes).
    """
    audits = SecurityAudit.objects.all()[:10]  # Limit to 10 for demo
    serializer = SecurityAuditSerializer(audits, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([AllowAny])  # Allow unauthenticated for demo
def quick_scan(request):
    """
    Quick scan endpoint for demo purposes.
    
    Simplified version that returns immediate results.
    """
    content = request.data.get('content', '')
    
    if not content:
        return Response({
            'error': 'Content is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Perform quick analysis
    analysis_service = AnalysisService()
    
    # Get or create demo project
    project, created = Project.objects.get_or_create(
        name='Quick Scan Demo',
        defaults={
            'repository_url': 'https://github.com/demo/quick-scan',
            'provider': 'github',
            'is_active': True,
            'owner': None
        }
    )
    
    # Analyze content
    audit = analysis_service.analyze_content(
        content=content,
        source_type='prompt',
        source_id=f'quick-{uuid.uuid4()}',
        project=project
    )
    
    return Response({
        'audit_id': str(audit.id),
        'risk_score': audit.risk_score,
        'status': audit.status,
        'total_findings': audit.findings.get('total_findings', 0),
        'findings_by_severity': audit.findings.get('by_severity', {}),
        'message': 'Analysis completed successfully'
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """
    Health check endpoint.
    """
    return Response({
        'status': 'healthy',
        'service': 'TrustRail AI',
        'version': '1.0.0'
    })