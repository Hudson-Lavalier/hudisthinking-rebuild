from django.conf import settings
from django.db import models


class SecurityEvent(models.Model):
    SEVERITY_CHOICES = [
        ('info', 'Info'),
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]

    EVENT_TYPE_CHOICES = [
        ('failed_login', 'Failed Login Attempt'),
        ('rate_limited', 'Login Rate Limited / Locked Out'),
        ('staff_login', 'Staff Login'),
        ('staff_logout', 'Staff Logout'),
        ('api_denied', 'Unauthorized API Access'),
        ('api_tamper', 'Live Editor Tamper / Invalid Payload'),
        ('scanner_probe', 'Scanner / Exploit Probe'),
        ('suspicious_404', 'Suspicious 404'),
        ('admin_save', 'Live Editor Save'),
        ('bad_host', 'Invalid Host Header'),
        ('other', 'Other'),
    ]

    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    severity = models.CharField(max_length=16, choices=SEVERITY_CHOICES, default='info', db_index=True)
    event_type = models.CharField(max_length=32, choices=EVENT_TYPE_CHOICES, default='other', db_index=True)
    ip_address = models.CharField(max_length=64, blank=True, db_index=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='security_events',
    )
    username_attempted = models.CharField(max_length=150, blank=True)
    method = models.CharField(max_length=10, blank=True)
    path = models.CharField(max_length=500, blank=True)
    user_agent = models.CharField(max_length=300, blank=True)
    summary = models.CharField(max_length=300)
    details = models.JSONField(default=dict, blank=True)
    is_resolved = models.BooleanField(default=False, db_index=True)

    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'Security Event'
        verbose_name_plural = 'Weird Activity Log'
        indexes = [
            models.Index(fields=['event_type', 'ip_address', 'timestamp']),
        ]

    def __str__(self):
        return f"[{self.severity.upper()}] {self.get_event_type_display()} — {self.ip_address or 'unknown'}"


class SecuritySettings(models.Model):
    enable_activity_logging = models.BooleanField(
        default=True,
        help_text="Master toggle for recording weird activity & security events."
    )
    log_scanner_probes = models.BooleanField(
        default=True,
        help_text="Log 404 requests matching exploit/scanner patterns (.env, wp-login.php, .git, traversal, etc.)."
    )
    log_failed_logins = models.BooleanField(
        default=True,
        help_text="Log failed login attempts against /admin/login/."
    )
    log_staff_logins = models.BooleanField(
        default=True,
        help_text="Log successful staff logins and logouts."
    )
    enable_login_lockout = models.BooleanField(
        default=True,
        help_text="Temporarily return HTTP 429 on /admin/login/ POSTs after repeated failures from the same IP."
    )
    max_failed_logins = models.PositiveIntegerField(
        default=5,
        help_text="Maximum failed login attempts allowed per IP inside the lockout window."
    )
    lockout_window_minutes = models.PositiveIntegerField(
        default=15,
        help_text="Rolling time window (minutes) for counting failed login attempts."
    )
    max_events_retained = models.PositiveIntegerField(
        default=1000,
        help_text="Maximum rows kept in the activity log (oldest auto-pruned to keep SQLite small)."
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Security Settings'
        verbose_name_plural = 'Security Settings'

    def __str__(self):
        return 'Security Settings'

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(id=1)
        return obj
