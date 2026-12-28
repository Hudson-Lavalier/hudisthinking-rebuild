from django.http import HttpResponse
from .utils import get_client_ip, get_security_settings, is_ip_login_locked, is_scanner_probe, log_security_event


LOCKOUT_HTML = """<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8"><meta name="robots" content="noindex, nofollow"><title>429 - Rate Limited</title></head>
<body style="background:#000;color:#fff;font-family:monospace;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0;padding:2rem;text-align:center;">
  <div style="border:1px solid #333;padding:2.5rem;max-width:520px;background:#0a0a0a;">
    <div style="color:#ff5252;font-size:12px;letter-spacing:0.15em;margin-bottom:12px;">[HTTP 429 — ACCESS THROTTLED]</div>
    <h1 style="margin:0 0 12px;font-size:20px;letter-spacing:0.06em;">Too Many Failed Login Attempts</h1>
    <p style="color:#aaa;font-size:13px;line-height:1.6;">This IP address has been temporarily locked out from /admin/login/. Please wait and try again later.</p>
  </div>
</body>
</html>"""


class SecurityMonitorMiddleware:
    """
    1. Throttles repeated failed POST /admin/login/ attempts per IP (HTTP 429).
    2. Logs high-signal scanner/exploit probes on 404 responses (zero writes on normal 200 GETs).
    3. Adds lightweight defensive response headers (Permissions-Policy, X-Content-Type-Options).
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # 1. Admin login brute-force lockout
        if request.method == 'POST' and request.path.rstrip('/') == '/admin/login':
            ip = get_client_ip(request)
            locked, failures = is_ip_login_locked(ip)
            if locked:
                username = (request.POST.get('username') or '')[:150]
                log_security_event(
                    request=request,
                    event_type='rate_limited',
                    severity='high',
                    username_attempted=username,
                    summary=f"Blocked login POST from {ip} after {failures} recent failures",
                    details={'failure_count': failures},
                )
                return HttpResponse(LOCKOUT_HTML, status=429, content_type='text/html; charset=utf-8')

        response = self.get_response(request)

        # 2. Scanner / exploit probe detection (only on 404 responses)
        if response.status_code == 404:
            cfg = get_security_settings()
            if not cfg or cfg.log_scanner_probes:
                full_path = request.get_full_path()
                if is_scanner_probe(full_path):
                    log_security_event(
                        request=request,
                        event_type='scanner_probe',
                        severity='medium',
                        summary=f"Scanner/exploit probe hit 404: {full_path[:180]}",
                        details={'full_path': full_path[:500]},
                    )

        # 3. Safe hardening headers (keeps X-Frame-Options: SAMEORIGIN for live drawer)
        response.setdefault('X-Content-Type-Options', 'nosniff')
        response.setdefault('Permissions-Policy', 'geolocation=(), microphone=(), camera=()')

        return response
