from django.contrib.auth.signals import user_logged_in, user_logged_out, user_login_failed
from django.dispatch import receiver
from .utils import get_client_ip, get_security_settings, is_ip_login_locked, log_security_event


@receiver(user_login_failed)
def on_login_failed(sender, credentials, request, **kwargs):
    cfg = get_security_settings()
    if cfg and not cfg.log_failed_logins:
        return
    username = str((credentials or {}).get('username', ''))[:150]
    ip = get_client_ip(request)
    _, count = is_ip_login_locked(ip)
    is_privileged_target = username.lower() in ('admin', 'hud', 'root', 'administrator')
    severity = 'high' if (is_privileged_target or count >= 2) else 'medium'
    log_security_event(
        request=request,
        event_type='failed_login',
        severity=severity,
        username_attempted=username,
        summary=f"Failed login for '{username or 'unknown'}' (attempt #{count + 1} in window)",
        details={'privileged_target': is_privileged_target},
    )


@receiver(user_logged_in)
def on_user_logged_in(sender, request, user, **kwargs):
    cfg = get_security_settings()
    if cfg and not cfg.log_staff_logins:
        return
    if getattr(user, 'is_staff', False):
        log_security_event(
            request=request,
            event_type='staff_login',
            severity='info',
            user=user,
            username_attempted=user.get_username(),
            summary=f"Staff user '{user.get_username()}' signed in",
        )


@receiver(user_logged_out)
def on_user_logged_out(sender, request, user, **kwargs):
    cfg = get_security_settings()
    if cfg and not cfg.log_staff_logins:
        return
    if user and getattr(user, 'is_staff', False):
        log_security_event(
            request=request,
            event_type='staff_logout',
            severity='info',
            user=user,
            username_attempted=user.get_username(),
            summary=f"Staff user '{user.get_username()}' signed out",
        )
