"""
Audit models for TrustRail AI platform.

Contains models for security audits, risk reports, and findings.
"""

from django.db import models
from django.utils import timezone
import uuid


class SecurityAudit(models.Model):
    """
    Represents a comprehensive security analysis of AI-generated content.
    
    Tracks the analysis of code, prompts, or agent actions for security issues.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source_type = models.CharField(
        max_length=20,
        choices=[
            ('pr', 'Pull Request'),
            ('commit', 'Commit'),
            ('prompt', 'Prompt'),
            ('agent_action', 'Agent Action'),
        ],
        help_text="Type of source being analyzed"
    )
    source_id = models.CharField(max_length=200, help_text="Source identifier (PR number, commit SHA, etc.)")
    content = models.TextField(help_text="Code, prompt, or agent conversation content")
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('analyzing', 'Analyzing'),
            ('completed', 'Completed'),
            ('failed', 'Failed'),
        ],
        default='pending',
        help_text="Current status of the analysis"
    )
    risk_score = models.FloatField(
        default=0.0,
        help_text="Overall risk score (0.0 - 10.0)"
    )
    findings = models.JSONField(
        default=dict,
        help_text="Detailed analysis results"
    )
    started_at = models.DateTimeField(null=True, blank=True, help_text="When analysis started")
    completed_at = models.DateTimeField(null=True, blank=True, help_text="When analysis completed")
    created_at = models.DateTimeField(default=timezone.now, help_text="When audit was created")
    updated_at = models.DateTimeField(auto_now=True, help_text="When audit was last updated")
    
    # Relationships
    project = models.ForeignKey(
        'core.Project',
        on_delete=models.CASCADE,
        related_name='security_audits',
        help_text="Project this audit belongs to"
    )

    class Meta:
        db_table = 'trustrail_security_audits'
        verbose_name = 'Security Audit'
        verbose_name_plural = 'Security Audits'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['source_type']),
            models.Index(fields=['risk_score']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"Audit {self.id} - {self.source_type} - {self.status}"

    def calculate_risk_score(self):
        """Calculate overall risk score based on findings."""
        if not self.findings:
            return 0.0
        
        # Simple risk calculation based on severity counts
        severity_weights = {
            'critical': 4.0,
            'high': 3.0,
            'medium': 2.0,
            'low': 1.0,
            'info': 0.5
        }
        
        total_weight = 0.0
        for finding in self.findings.values():
            severity = finding.get('severity', 'info').lower()
            total_weight += severity_weights.get(severity, 0.5)
        
        # Cap at 10.0
        return min(total_weight, 10.0)

    def mark_started(self):
        """Mark audit as started."""
        self.status = 'analyzing'
        self.started_at = timezone.now()
        self.save()

    def mark_completed(self, findings=None, risk_score=None):
        """Mark audit as completed."""
        if findings is not None:
            self.findings = findings
        if risk_score is not None:
            self.risk_score = risk_score
        self.status = 'completed'
        self.completed_at = timezone.now()
        self.save()

    def mark_failed(self, error_message=None):
        """Mark audit as failed."""
        self.status = 'failed'
        self.completed_at = timezone.now()
        if error_message:
            self.findings['error'] = error_message
        self.save()


class RiskReport(models.Model):
    """
    Aggregated risk assessment and compliance report.
    
    Individual findings from security audits with detailed information.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    category = models.CharField(
        max_length=20,
        choices=[
            ('security', 'Security'),
            ('compliance', 'Compliance'),
            ('pii', 'PII'),
            ('secrets', 'Secrets'),
            ('policy', 'Policy'),
        ],
        help_text="Category of the risk"
    )
    severity = models.CharField(
        max_length=20,
        choices=[
            ('critical', 'Critical'),
            ('high', 'High'),
            ('medium', 'Medium'),
            ('low', 'Low'),
            ('info', 'Info'),
        ],
        help_text="Severity level of the finding"
    )
    title = models.CharField(max_length=200, help_text="Brief title of the finding")
    description = models.TextField(help_text="Detailed description of the finding")
    location = models.CharField(max_length=200, help_text="Location (file:line or prompt section)")
    remediation = models.TextField(help_text="Suggested fix for the issue")
    ai_confidence = models.FloatField(
        default=0.0,
        help_text="AI confidence in the finding (0.0 - 1.0)"
    )
    is_resolved = models.BooleanField(default=False, help_text="Whether the issue has been resolved")
    resolved_at = models.DateTimeField(null=True, blank=True, help_text="When issue was resolved")
    created_at = models.DateTimeField(default=timezone.now, help_text="When report was created")
    updated_at = models.DateTimeField(auto_now=True, help_text="When report was last updated")
    
    # Relationships
    audit = models.ForeignKey(
        SecurityAudit,
        on_delete=models.CASCADE,
        related_name='risk_reports',
        help_text="Security audit this report belongs to"
    )

    class Meta:
        db_table = 'trustrail_risk_reports'
        verbose_name = 'Risk Report'
        verbose_name_plural = 'Risk Reports'
        ordering = ['-severity', '-created_at']
        indexes = [
            models.Index(fields=['category']),
            models.Index(fields=['severity']),
            models.Index(fields=['is_resolved']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.title} ({self.severity})"

    def resolve(self):
        """Mark the report as resolved."""
        self.is_resolved = True
        self.resolved_at = timezone.now()
        self.save()


class Finding(models.Model):
    """
    Individual security finding from analysis.
    
    Detailed information about a specific security issue detected.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    type = models.CharField(max_length=50, help_text="Type of finding (e.g., 'hardcoded_secret', 'pii_exposure')")
    title = models.CharField(max_length=200, help_text="Brief title of the finding")
    description = models.TextField(help_text="Detailed description")
    location = models.CharField(max_length=200, help_text="Location in code or prompt")
    severity = models.CharField(
        max_length=20,
        choices=[
            ('critical', 'Critical'),
            ('high', 'High'),
            ('medium', 'Medium'),
            ('low', 'Low'),
            ('info', 'Info'),
        ],
        help_text="Severity level"
    )
    confidence = models.FloatField(
        default=0.0,
        help_text="Confidence in the finding (0.0 - 1.0)"
    )
    evidence = models.TextField(help_text="Evidence or code snippet showing the issue")
    created_at = models.DateTimeField(default=timezone.now, help_text="When finding was created")
    
    # Relationships
    audit = models.ForeignKey(
        SecurityAudit,
        on_delete=models.CASCADE,
        related_name='audit_findings',
        help_text="Security audit this finding belongs to"
    )

    class Meta:
        db_table = 'trustrail_findings'
        verbose_name = 'Finding'
        verbose_name_plural = 'Findings'
        ordering = ['-severity', '-created_at']
        indexes = [
            models.Index(fields=['type']),
            models.Index(fields=['severity']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.title} ({self.severity})"


class RemediationSuggestion(models.Model):
    """
    AI-generated remediation suggestions for findings.
    
    Provides actionable guidance for fixing security issues.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    suggestion = models.TextField(help_text="Detailed remediation suggestion")
    code_example = models.TextField(blank=True, help_text="Example of fixed code")
    is_applied = models.BooleanField(default=False, help_text="Whether suggestion has been applied")
    created_at = models.DateTimeField(default=timezone.now, help_text="When suggestion was created")
    
    # Relationships
    finding = models.OneToOneField(
        Finding,
        on_delete=models.CASCADE,
        related_name='remediation_suggestion',
        help_text="Finding this suggestion addresses"
    )

    class Meta:
        db_table = 'trustrail_remediation_suggestions'
        verbose_name = 'Remediation Suggestion'
        verbose_name_plural = 'Remediation Suggestions'
        ordering = ['-created_at']

    def __str__(self):
        return f"Remediation for {self.finding.title}"

    def mark_applied(self):
        """Mark suggestion as applied."""
        self.is_applied = True
        self.save()