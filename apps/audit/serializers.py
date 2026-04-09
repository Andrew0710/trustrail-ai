"""
Serializers for TrustRail AI audit models.

Converts Django models to/from JSON for API responses.
"""

from rest_framework import serializers
from .models import SecurityAudit, RiskReport, Finding, RemediationSuggestion
from ..core.models import Project


class ProjectSerializer(serializers.ModelSerializer):
    """Serializer for Project model."""
    
    class Meta:
        model = Project
        fields = ['id', 'name', 'repository_url', 'provider', 'is_active', 'created_at']


class SecurityAuditSerializer(serializers.ModelSerializer):
    """Serializer for SecurityAudit model."""
    
    project_name = serializers.CharField(source='project.name', read_only=True)
    findings_summary = serializers.SerializerMethodField()
    
    class Meta:
        model = SecurityAudit
        fields = [
            'id', 'source_type', 'source_id', 'status', 'risk_score',
            'started_at', 'completed_at', 'created_at', 'updated_at',
            'project_name', 'findings_summary'
        ]
    
    def get_findings_summary(self, obj):
        """Get summary of findings."""
        return {
            'total': obj.findings.get('total_findings', 0),
            'by_category': obj.findings.get('by_category', {}),
            'by_severity': obj.findings.get('by_severity', {})
        }


class RiskReportSerializer(serializers.ModelSerializer):
    """Serializer for RiskReport model."""
    
    class Meta:
        model = RiskReport
        fields = [
            'id', 'category', 'severity', 'title', 'description',
            'location', 'remediation', 'ai_confidence', 'is_resolved',
            'resolved_at', 'created_at', 'updated_at'
        ]


class FindingSerializer(serializers.ModelSerializer):
    """Serializer for Finding model."""
    
    remediation_suggestion = serializers.SerializerMethodField()
    
    class Meta:
        model = Finding
        fields = [
            'id', 'type', 'title', 'description', 'location',
            'severity', 'confidence', 'evidence', 'created_at',
            'remediation_suggestion'
        ]
    
    def get_remediation_suggestion(self, obj):
        """Get remediation suggestion for this finding."""
        try:
            remediation = RemediationSuggestion.objects.get(finding=obj)
            return {
                'suggestion': remediation.suggestion,
                'code_example': remediation.code_example,
                'is_applied': remediation.is_applied
            }
        except RemediationSuggestion.DoesNotExist:
            return None


class RemediationSuggestionSerializer(serializers.ModelSerializer):
    """Serializer for RemediationSuggestion model."""
    
    class Meta:
        model = RemediationSuggestion
        fields = ['id', 'suggestion', 'code_example', 'is_applied', 'created_at']


class ScanRequestSerializer(serializers.Serializer):
    """Serializer for scan request."""
    
    content = serializers.CharField(
        help_text="Code, prompt, or agent conversation content to analyze"
    )
    source_type = serializers.ChoiceField(
        choices=['pr', 'commit', 'prompt', 'agent_action'],
        default='prompt',
        help_text="Type of source being analyzed"
    )
    source_id = serializers.CharField(
        required=False,
        help_text="Source identifier (PR number, commit SHA, etc.)"
    )
    project_id = serializers.UUIDField(
        required=False,
        help_text="Project ID to associate this scan with"
    )


class ScanResponseSerializer(serializers.Serializer):
    """Serializer for scan response."""
    
    audit_id = serializers.UUIDField(help_text="Unique identifier for this audit")
    risk_score = serializers.FloatField(help_text="Overall risk score (0.0 - 10.0)")
    status = serializers.CharField(help_text="Current status of the analysis")
    total_findings = serializers.IntegerField(help_text="Total number of findings")
    findings_by_category = serializers.DictField(help_text="Findings grouped by category")
    findings_by_severity = serializers.DictField(help_text="Findings grouped by severity")
    detailed_findings = serializers.ListField(help_text="Detailed list of findings")
    remediation_suggestions = serializers.ListField(help_text="Remediation suggestions")


class AuditResultsSerializer(serializers.Serializer):
    """Serializer for audit results response."""
    
    audit = SecurityAuditSerializer()
    risk_reports = RiskReportSerializer(many=True)
    findings = FindingSerializer(many=True)


class HealthCheckSerializer(serializers.Serializer):
    """Serializer for health check response."""
    
    status = serializers.CharField()
    service = serializers.CharField()
    version = serializers.CharField()
    timestamp = serializers.DateTimeField(read_only=True)