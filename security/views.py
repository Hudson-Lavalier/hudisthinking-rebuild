import os
from datetime import timedelta
from django.conf import settings
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import get_user_model
from django.db.models import Count
from django.shortcuts import redirect, render
from django.utils import timezone
from .models import SecurityEvent, SecuritySettings
from .utils import prune_old_events


@staff_member_required
def security_dashboard_view(request):
    sec_settings = SecuritySettings.get_solo()

    if request.method == 'POST':
        action = request.POST.get('action', '')
        if action == 'resolve_all':
            updated = SecurityEvent.objects.filter(is_resolved=False).update(is_resolved=True)
            messages.success(request, f"Marked {updated} event(s) as resolved.")
        elif action == 'resolve_one':
            eid = request.POST.get('event_id')
            SecurityEvent.objects.filter(pk=eid).update(is_resolved=True)
        elif action == 'prune':
            prune_old_events(sec_settings.max_events_retained)
            messages.success(request, f"Pruned log to at most {sec_settings.max_events_retained} recent events.")
        elif action == 'clear_resolved':
            deleted, _ = SecurityEvent.objects.filter(is_resolved=True).delete()
            messages.success(request, f"Deleted {deleted} resolved event(s).")
        return redirect('security_dashboard')

    now = timezone.now()
    since_24h = now - timedelta(hours=24)
    lockout_since = now - timedelta(minutes=sec_settings.lockout_window_minutes)

    # Filter parameters
    severity_filter = request.GET.get('severity', '').strip()
    type_filter = request.GET.get('type', '').strip()
    only_open = request.GET.get('open', '') == '1'

    events_qs = SecurityEvent.objects.select_related('user').all()
    if severity_filter:
        events_qs = events_qs.filter(severity=severity_filter)
    if type_filter:
        events_qs = events_qs.filter(event_type=type_filter)
    if only_open:
        events_qs = events_qs.filter(is_resolved=False)

    events = list(events_qs[:150])

    # Summary KPIs
    stats = {
        'total': SecurityEvent.objects.count(),
        'unresolved_high': SecurityEvent.objects.filter(
            is_resolved=False, severity__in=('high', 'critical')
        ).count(),
        'failed_logins_24h': SecurityEvent.objects.filter(
            event_type='failed_login', timestamp__gte=since_24h
        ).count(),
        'scanner_probes_24h': SecurityEvent.objects.filter(
            event_type='scanner_probe', timestamp__gte=since_24h
        ).count(),
        'api_events_24h': SecurityEvent.objects.filter(
            event_type__in=('api_denied', 'api_tamper'), timestamp__gte=since_24h
        ).count(),
        'locked_ips': SecurityEvent.objects.filter(
            event_type='failed_login', timestamp__gte=lockout_since
        ).values('ip_address').annotate(c=Count('id')).filter(c__gte=sec_settings.max_failed_logins).count(),
    }

    top_ips = list(
        SecurityEvent.objects.filter(timestamp__gte=since_24h)
        .exclude(ip_address='')
        .exclude(event_type__in=('staff_login', 'staff_logout', 'admin_save'))
        .values('ip_address')
        .annotate(count=Count('id'))
        .order_by('-count')[:8]
    )

    # Live Hardening Posture Checks
    User = get_user_model()
    superuser_names = list(User.objects.filter(is_superuser=True, is_active=True).values_list('username', flat=True))
    secret_from_env = bool(os.environ.get('DJANGO_SECRET_KEY'))

    posture = [
        (
            'pass' if not settings.DEBUG else 'fail',
            'DEBUG Disabled',
            'DEBUG is False.' if not settings.DEBUG else 'DEBUG is True — disable in production!',
        ),
        (
            'pass' if secret_from_env else 'warn',
            'SECRET_KEY from Env',
            'DJANGO_SECRET_KEY environment variable is set.' if secret_from_env else 'Using fallback key from settings.py (OK locally, NEVER in prod).',
        ),
        (
            'pass' if sec_settings.enable_login_lockout else 'warn',
            'Login Lockout',
            f'Blocks IPs after {sec_settings.max_failed_logins} failures / {sec_settings.lockout_window_minutes}m.' if sec_settings.enable_login_lockout else 'Brute-force lockout is disabled.',
        ),
        (
            'pass' if getattr(settings, 'X_FRAME_OPTIONS', '') == 'SAMEORIGIN' else 'warn',
            'Frame Protection',
            f'X-Frame-Options = {getattr(settings, "X_FRAME_OPTIONS", "unset")} (required for live drawer).',
        ),
        (
            'pass' if len(superuser_names) == 1 else 'warn',
            'Active Superusers',
            f'{len(superuser_names)} active superuser(s): {", ".join(superuser_names) or "none"}.'
            + (' Consider removing extra predictable usernames like "admin".' if 'admin' in superuser_names and len(superuser_names) > 1 else ''),
        ),
        (
            'pass' if getattr(settings, 'SESSION_COOKIE_SECURE', False) or settings.DEBUG else 'warn',
            'HTTPS Cookie Flags',
            'Secure session/CSRF cookies enforced in production.' if getattr(settings, 'SESSION_COOKIE_SECURE', False) else 'Active only when DEBUG=False.',
        ),
    ]

    return render(request, 'admin/security/dashboard.html', {
        'title': 'Security & Weird Activity Log',
        'sec_settings': sec_settings,
        'stats': stats,
        'top_ips': top_ips,
        'events': events,
        'posture': posture,
        'severity_filter': severity_filter,
        'type_filter': type_filter,
        'only_open': only_open,
        'severity_choices': SecurityEvent.SEVERITY_CHOICES,
        'type_choices': SecurityEvent.EVENT_TYPE_CHOICES,
    })
