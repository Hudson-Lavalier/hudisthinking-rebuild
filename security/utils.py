import re
from datetime import timedelta
from django.utils import timezone
from .models import SecurityEvent, SecuritySettings

# High-signal scanner, exploit, and traversal patterns
SCANNER_PATTERNS = re.compile(
    r'(?i)(?:'
    r'/\.env\b|'
    r'/\.git(?:/|$)|'
    r'/\.htaccess\b|'
    r'/\.htpasswd\b|'
    r'/\.aws\b|'
    r'/wp-(?:login|admin|content|includes|config)|'
    r'/xmlrpc\.php|'
    r'/phpmyadmin|'
    r'/pma(?:/|$)|'
    r'/cgi-bin/|'
    r'/etc/passwd|'
    r'/proc/self|'
    r'/actuator(?:/|$)|'
    r'/solr(?:/|$)|'
    r'/vendor/phpunit|'
    r'\.\./|%2e%2e|'
    r'<script|%3cscript|'
    r'union[\s+]+select|'
    r'sqlmap|'
    r'\.(?:php|asp|aspx|jsp|sql|bak|orig|old|swp)(?:$|\?)'
    r')'
)


def get_client_ip(request) -> str:
    """Extract client IP respecting Cloud Run's X-Forwarded-For header."""
    if not request:
        return ''
    xff = request.META.get('HTTP_X_FORWARDED_FOR', '')
    if xff:
        # Cloud Run appends client IP at the leftmost position
        return xff.split(',')[0].strip()[:64]
    return (request.META.get('REMOTE_ADDR') or '')[:64]


def get_security_settings():
    try:
        return SecuritySettings.get_solo()
    except Exception:
        return None


def prune_old_events(max_retained: int):
    """Trim oldest events beyond max_retained so SQLite never grows unbounded."""
    if not max_retained or max_retained < 50:
        return
    try:
        total = SecurityEvent.objects.count()
        if total > max_retained:
            cutoff_qs = SecurityEvent.objects.order_by('-timestamp').values_list('id', flat=True)[max_retained:]
            SecurityEvent.objects.filter(id__in=list(cutoff_qs)).delete()
    except Exception:
        pass


def log_security_event(
    *,
    request=None,
    event_type: str,
    severity: str = 'info',
    summary: str,
    user=None,
    username_attempted: str = '',
    details: dict | None = None,
    force: bool = False,
):
    """Persist a SecurityEvent safely (never breaks the serving request)."""
    cfg = get_security_settings()
    if cfg and not cfg.enable_activity_logging and not force:
        return None

    ip = get_client_ip(request)
    method = (getattr(request, 'method', None) or '')[:10] if request else ''
    path = (getattr(request, 'path', None) or '')[:500] if request else ''
    ua = ((getattr(request, 'META', None) or {}).get('HTTP_USER_AGENT', '') if request else '')[:300]

    if user is None and request is not None:
        req_user = getattr(request, 'user', None)
        if req_user is not None and getattr(req_user, 'is_authenticated', False):
            user = req_user

    try:
        ev = SecurityEvent.objects.create(
            severity=severity,
            event_type=event_type,
            ip_address=ip,
            user=user,
            username_attempted=(username_attempted or '')[:150],
            method=method,
            path=path,
            user_agent=ua,
            summary=(summary or '')[:300],
            details=details or {},
        )
        # Lightweight opportunistic pruning (~every 25th event ID)
        if cfg and ev.id and (ev.id % 25 == 0):
            prune_old_events(cfg.max_events_retained)
        return ev
    except Exception:
        return None


def is_ip_login_locked(ip_address: str) -> tuple[bool, int]:
    """Return (locked, recent_failure_count) for /admin/login/ throttling."""
    if not ip_address:
        return False, 0
    cfg = get_security_settings()
    if not cfg or not cfg.enable_login_lockout:
        return False, 0

    since = timezone.now() - timedelta(minutes=cfg.lockout_window_minutes)
    failures = SecurityEvent.objects.filter(
        event_type='failed_login',
        ip_address=ip_address,
        timestamp__gte=since,
    ).count()
    return failures >= cfg.max_failed_logins, failures


def is_scanner_probe(full_path: str) -> bool:
    if not full_path:
        return False
    return bool(SCANNER_PATTERNS.search(full_path))
