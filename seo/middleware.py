from urllib.parse import urlparse
from django.conf import settings
from django.db.models import F
from django.http import HttpResponsePermanentRedirect, HttpResponseRedirect
from .models import Redirect, SEOSettings, normalize_path


class SEORobotsHeaderMiddleware:
    """
    1. Redirects www.hudisthinking.com -> https://hudisthinking.com (301) in production.
    2. Emits X-Robots-Tag: noindex, nofollow on /admin/, /api/, and *.run.app preview hosts.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        host = (request.get_host() or '').split(':', 1)[0].lower()
        seo_settings = None
        try:
            seo_settings = SEOSettings.get_solo()
        except Exception:
            pass

        # 301 redirect www.<apex> -> canonical apex in production
        if (
            seo_settings
            and seo_settings.redirect_www_to_apex
            and not settings.DEBUG
            and not getattr(settings, 'TESTING', False)
        ):
            parsed = urlparse(seo_settings.clean_base_url)
            apex_host = (parsed.hostname or '').lower()
            if apex_host and not apex_host.startswith('www.') and host == f"www.{apex_host}":
                target = f"{seo_settings.clean_base_url}{request.get_full_path()}"
                return HttpResponsePermanentRedirect(target)

        response = self.get_response(request)

        # Prevent indexing of preview hosts, admin, and internal API routes
        is_preview_host = bool(seo_settings and seo_settings.block_run_app_indexing and host.endswith('.run.app'))
        is_private_path = request.path.startswith(('/admin/', '/api/'))
        if is_preview_host or is_private_path:
            response['X-Robots-Tag'] = 'noindex, nofollow'

        return response


class SEORedirectMiddleware:
    """
    Applies admin-managed 301/302 Redirect rules only when a view returns 404.
    Zero DB overhead on normal 200 responses.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if response.status_code != 404:
            return response

        try:
            candidates = {request.path, normalize_path(request.path)}
            redirect_obj = Redirect.objects.filter(
                old_path__in=candidates,
                is_active=True,
            ).first()
            if redirect_obj:
                Redirect.objects.filter(pk=redirect_obj.pk).update(hit_count=F('hit_count') + 1)
                if redirect_obj.status_code == 302:
                    return HttpResponseRedirect(redirect_obj.new_url)
                return HttpResponsePermanentRedirect(redirect_obj.new_url)
        except Exception:
            pass

        return response
