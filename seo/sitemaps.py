from urllib.parse import urlparse
from django.contrib.sitemaps import Sitemap
from django.contrib.sitemaps.views import sitemap as django_sitemap
from django.http import Http404
from django.urls import reverse
from core.models import CustomPage
from philosophy.models import Argument
from projects.models import Project
from .models import PageSEOOverride, SEOSettings


class StaticRouteSitemap(Sitemap):
    protocol = 'https'

    DEFAULT_ROUTES = [
        ('/', 'core:home', 1.0, 'weekly'),
        ('/philosophy/', 'philosophy:list', 0.9, 'weekly'),
        ('/projects/', 'projects:list', 0.9, 'weekly'),
        ('/connect/', 'core:connect', 0.9, 'weekly'),
        ('/about/', 'core:about', 0.6, 'monthly'),
    ]

    def _override_map(self):
        return {o.path: o for o in PageSEOOverride.objects.all()}

    def items(self):
        overrides = self._override_map()
        entries = []
        seen = set()

        for path, url_name, default_prio, default_freq in self.DEFAULT_ROUTES:
            seen.add(path)
            ov = overrides.get(path)
            if ov:
                if not ov.include_in_sitemap or 'noindex' in (ov.robots_directives or '').lower():
                    continue
                entries.append((path, url_name, float(ov.sitemap_priority), ov.sitemap_changefreq, ov.updated_at))
            else:
                entries.append((path, url_name, default_prio, default_freq, None))

        # Include any extra custom PageSEOOverride paths if added
        for path, ov in overrides.items():
            if path in seen:
                continue
            if not ov.include_in_sitemap or 'noindex' in (ov.robots_directives or '').lower():
                continue
            entries.append((path, None, float(ov.sitemap_priority), ov.sitemap_changefreq, ov.updated_at))

        return entries

    def location(self, item):
        path, url_name, *_ = item
        if url_name:
            return reverse(url_name)
        return path

    def priority(self, item):
        return item[2]

    def changefreq(self, item):
        return item[3]

    def lastmod(self, item):
        return item[4]


class ArgumentSitemap(Sitemap):
    protocol = 'https'

    def items(self):
        return Argument.objects.filter(
            is_published=True,
            noindex=False,
            include_in_sitemap=True,
        )

    def lastmod(self, obj):
        return obj.updated_at

    def priority(self, obj):
        return float(obj.sitemap_priority)

    def changefreq(self, obj):
        return obj.sitemap_changefreq


class ProjectSitemap(Sitemap):
    protocol = 'https'

    def items(self):
        return Project.objects.filter(
            is_published=True,
            noindex=False,
            include_in_sitemap=True,
        )

    def lastmod(self, obj):
        return obj.updated_at

    def priority(self, obj):
        return float(obj.sitemap_priority)

    def changefreq(self, obj):
        return obj.sitemap_changefreq


class CustomPageSitemap(Sitemap):
    protocol = 'https'

    def items(self):
        return CustomPage.objects.filter(
            is_published=True,
            noindex=False,
            include_in_sitemap=True,
        )

    def lastmod(self, obj):
        return obj.updated_at

    def priority(self, obj):
        return float(obj.sitemap_priority)

    def changefreq(self, obj):
        return obj.sitemap_changefreq


SITEMAPS = {
    'static': StaticRouteSitemap,
    'philosophy': ArgumentSitemap,
    'projects': ProjectSitemap,
    'pages': CustomPageSitemap,
}


class _CanonicalSite:
    """Lightweight site shim forcing canonical domain in generated sitemap URLs."""

    def __init__(self, domain: str):
        self.domain = domain
        self.name = domain


def sitemap_view(request):
    settings_obj = SEOSettings.get_solo()
    if not settings_obj.enable_sitemap:
        raise Http404("Sitemap is disabled.")

    parsed = urlparse(settings_obj.clean_base_url)
    canonical_domain = parsed.netloc or 'hudisthinking.com'
    canonical_scheme = parsed.scheme or 'https'

    # Apply configured scheme + canonical host across all sitemap sections
    for cls in SITEMAPS.values():
        cls.protocol = canonical_scheme

    response = django_sitemap(request, sitemaps=SITEMAPS)
    # Render sitemap explicitly with canonical domain (avoids .run.app / www. leaks)
    if hasattr(response, 'context_data') and 'urlset' in response.context_data:
        req_host = request.get_host()
        if req_host != canonical_domain:
            # Replace generated request host with canonical host in rendered XML
            response.render()
            content = response.content.decode('utf-8')
            content = content.replace(f'://{req_host}/', f'://{canonical_domain}/')
            content = content.replace(f'http://{canonical_domain}/', f'{canonical_scheme}://{canonical_domain}/')
            response.content = content.encode('utf-8')
            response['Content-Length'] = str(len(response.content))
    return response
