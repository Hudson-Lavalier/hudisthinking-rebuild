from django.contrib import admin
from django.utils.html import format_html
from .models import SecurityEvent, SecuritySettings


SEVERITY_COLORS = {
    'info': '#8ab4f8',
    'low': '#9e9e9e',
    'medium': '#ffb300',
    'high': '#ff7043',
    'critical': '#ff1744',
}


@admin.register(SecurityEvent)
class SecurityEventAdmin(admin.ModelAdmin):
    list_display = (
        'timestamp',
        'severity_badge',
        'event_type',
        'ip_address',
        'username_attempted',
        'method',
        'path',
        'summary',
        'is_resolved',
    )
    list_filter = ('severity', 'event_type', 'is_resolved', 'timestamp')
    search_fields = ('ip_address', 'username_attempted', 'path', 'summary', 'user_agent')
    list_editable = ('is_resolved',)
    actions = ('mark_resolved', 'mark_unresolved')
    readonly_fields = (
        'timestamp',
        'severity',
        'event_type',
        'ip_address',
        'user',
        'username_attempted',
        'method',
        'path',
        'user_agent',
        'summary',
        'details',
    )

    def severity_badge(self, obj):
        color = SEVERITY_COLORS.get(obj.severity, '#aaa')
        return format_html(
            '<span style="display:inline-block;padding:2px 6px;border:1px solid {0};color:{0};'
            'font-family:monospace;font-size:11px;font-weight:700;text-transform:uppercase;">{1}</span>',
            color,
            obj.severity,
        )
    severity_badge.short_description = 'Severity'

    @admin.action(description='Mark selected events as resolved')
    def mark_resolved(self, request, queryset):
        queryset.update(is_resolved=True)

    @admin.action(description='Mark selected events as unresolved')
    def mark_unresolved(self, request, queryset):
        queryset.update(is_resolved=False)

    def has_add_permission(self, request):
        return False


@admin.register(SecuritySettings)
class SecuritySettingsAdmin(admin.ModelAdmin):
    readonly_fields = ('dashboard_link', 'updated_at')
    fieldsets = (
        ('Dashboard', {
            'fields': ('dashboard_link',),
        }),
        ('Weird Activity Logging', {
            'fields': ('enable_activity_logging', 'log_scanner_probes', 'log_failed_logins', 'log_staff_logins', 'max_events_retained'),
        }),
        ('Brute-Force Protection (/admin/login/)', {
            'fields': ('enable_login_lockout', 'max_failed_logins', 'lockout_window_minutes'),
        }),
        ('Metadata', {
            'fields': ('updated_at',),
        }),
    )

    def dashboard_link(self, obj):
        return format_html(
            '<a href="/admin/security-dashboard/" style="padding:6px 10px;border:1px solid #fff;color:#fff;font-family:monospace;text-decoration:none;">'
            '[OPEN SECURITY &amp; ACTIVITY DASHBOARD &rarr;]</a>'
        )
    dashboard_link.short_description = 'Overview'

    def has_add_permission(self, request):
        if self.model.objects.exists():
            return False
        return super().has_add_permission(request)

    def has_delete_permission(self, request, obj=None):
        return False
