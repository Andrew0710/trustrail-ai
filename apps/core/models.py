"""
Core models for TrustRail AI platform.

Contains base models for users, projects, and common entities.
"""

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid


class User(AbstractUser):
    """
    Custom user model extending Django's AbstractUser.
    
    Adds email as required field and additional user information.
    """
    email = models.EmailField(unique=True, help_text="User's email address")
    phone = models.CharField(max_length=20, blank=True, help_text="User's phone number")
    birth_date = models.DateField(null=True, blank=True, help_text="User's date of birth")
    is_verified = models.BooleanField(default=False, help_text="Whether user has verified their email")
    created_at = models.DateTimeField(default=timezone.now, help_text="When user was created")
    last_active = models.DateTimeField(default=timezone.now, help_text="When user was last active")

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    class Meta:
        db_table = 'trustrail_users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-created_at']

    def __str__(self):
        return self.email

    def get_full_name(self):
        """Return the user's full name."""
        return f"{self.first_name} {self.last_name}".strip()

    def save(self, *args, **kwargs):
        """Override save to ensure email is always lowercase."""
        self.email = self.email.lower()
        super().save(*args, **kwargs)


class Project(models.Model):
    """
    Represents a monitored software project.
    
    Projects can be GitHub repositories, GitLab projects, or local codebases.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200, help_text="Project name")
    repository_url = models.URLField(help_text="URL to the project repository")
    provider = models.CharField(
        max_length=20,
        choices=[
            ('github', 'GitHub'),
            ('gitlab', 'GitLab'),
            ('local', 'Local'),
        ],
        default='github',
        help_text="Repository provider"
    )
    is_active = models.BooleanField(default=True, help_text="Whether project is actively monitored")
    analysis_config = models.JSONField(
        default=dict,
        help_text="Project-specific analysis configuration"
    )
    created_at = models.DateTimeField(default=timezone.now, help_text="When project was created")
    updated_at = models.DateTimeField(auto_now=True, help_text="When project was last updated")
    
    # Relationships
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='owned_projects',
        null=True,
        blank=True,
        help_text="Project owner"
    )
    members = models.ManyToManyField(
        User,
        related_name='member_projects',
        blank=True,
        help_text="Users with access to this project"
    )

    class Meta:
        db_table = 'trustrail_projects'
        verbose_name = 'Project'
        verbose_name_plural = 'Projects'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['provider']),
            models.Index(fields=['is_active']),
            models.Index(fields=['owner']),
        ]

    def __str__(self):
        return f"{self.name} ({self.provider})"

    def get_repository_name(self):
        """Extract repository name from URL."""
        return self.repository_url.split('/')[-1].replace('.git', '')


class WebhookEvent(models.Model):
    """
    Tracks incoming webhook events from Git providers.
    
    Used for processing GitHub/GitLab webhooks and ensuring idempotency.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    provider = models.CharField(max_length=20, help_text="Git provider (github, gitlab)")
    event_type = models.CharField(max_length=50, help_text="Type of webhook event")
    event_id = models.CharField(max_length=100, help_text="Unique event ID from provider")
    payload = models.JSONField(help_text="Raw webhook payload")
    processed = models.BooleanField(default=False, help_text="Whether event has been processed")
    processed_at = models.DateTimeField(null=True, blank=True, help_text="When event was processed")
    error_message = models.TextField(blank=True, help_text="Error message if processing failed")
    created_at = models.DateTimeField(default=timezone.now, help_text="When event was received")

    class Meta:
        db_table = 'trustrail_webhook_events'
        verbose_name = 'Webhook Event'
        verbose_name_plural = 'Webhook Events'
        ordering = ['-created_at']
        unique_together = [['provider', 'event_id']]
        indexes = [
            models.Index(fields=['provider', 'event_type']),
            models.Index(fields=['processed']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.provider} - {self.event_type} - {self.event_id}"

    def mark_processed(self, error_message=None):
        """Mark event as processed."""
        self.processed = True
        self.processed_at = timezone.now()
        if error_message:
            self.error_message = error_message
        self.save()


class APIKey(models.Model):
    """
    API keys for service-to-service authentication.
    
    Used for integrations and external service access.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, help_text="Name/description of the API key")
    key = models.CharField(max_length=255, unique=True, help_text="API key value")
    is_active = models.BooleanField(default=True, help_text="Whether key is active")
    created_at = models.DateTimeField(default=timezone.now, help_text="When key was created")
    last_used = models.DateTimeField(null=True, blank=True, help_text="When key was last used")
    expires_at = models.DateTimeField(null=True, blank=True, help_text="When key expires")
    
    # Relationships
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='api_keys',
        help_text="User who created this API key"
    )

    class Meta:
        db_table = 'trustrail_api_keys'
        verbose_name = 'API Key'
        verbose_name_plural = 'API Keys'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.key[:8]}..."

    def is_expired(self):
        """Check if the API key has expired."""
        if self.expires_at:
            return timezone.now() > self.expires_at
        return False

    def mark_used(self):
        """Update last_used timestamp."""
        self.last_used = timezone.now()
        self.save()