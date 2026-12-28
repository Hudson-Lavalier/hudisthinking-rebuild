from django.templatetags.static import static
from django.utils.text import Truncator
from .models import SEOSettings, PageSEOOverride, normalize_path


def get_seo_settings():
    try:
        return SEOSettings.get_solo()
    except Exception:
        return None


def _abs_url(base_url: str, path_or_url: str) -> str:
    if not path_or_url:
        return base_url + '/'
    if path_or_url.startswith(('http://', 'https://')):
        return path_or_url
    if not path_or_url.startswith('/'):
        path_or_url = '/' + path_or_url
    return f"{base_url}{path_or_url}"


def _resolve_title(raw_title: str, settings_obj, include_suffix: bool = True) -> str:
    title = (raw_title or '').strip()
    if not title:
        return 'HudIsThinking'
    if not include_suffix:
        return title
    suffix = settings_obj.title_suffix if settings_obj else ' | HudIsThinking'
    if suffix and suffix.strip() not in title and 'HudIsThinking' not in title:
        return f"{title}{suffix}"
    return title


def _default_image_url(base_url: str, settings_obj) -> str:
    if settings_obj and settings_obj.default_og_image:
        return _abs_url(base_url, settings_obj.default_og_image.url)
    return _abs_url(base_url, static('images/og-default.png'))


def build_seo_context(
    request,
    *,
    title: str = '',
    description: str = '',
    keywords: str = '',
    og_type: str = 'website',
    og_image_url: str = '',
    og_image_alt: str = '',
    canonical_path: str = '',
    canonical_override: str = '',
    robots: str = '',
    include_suffix: bool = True,
    breadcrumbs: list | None = None,
    use_route_override: bool = False,
) -> dict:
    """
    Construct a normalized SEO metadata dictionary anchored to SEOSettings.canonical_base_url.
    """
    settings_obj = get_seo_settings()
    base_url = settings_obj.clean_base_url if settings_obj else 'https://hudisthinking.com'

    override = None
    if use_route_override:
        try:
            lookup_path = normalize_path(canonical_path or request.path)
            override = PageSEOOverride.objects.filter(path=lookup_path).first()
        except Exception:
            override = None

    # Resolve title
    raw_title = (override.seo_title if override and override.seo_title else title) or 'HudIsThinking'
    final_title = _resolve_title(raw_title, settings_obj, include_suffix=include_suffix)

    # Resolve description
    raw_desc = (
        (override.meta_description if override and override.meta_description else '')
        or description
        or (settings_obj.default_meta_description if settings_obj else '')
        or 'Personal archive of philosophical arguments, dialectical tools, and independent software works.'
    )
    final_desc = Truncator(raw_desc.strip()).chars(160)

    # Resolve keywords (only emitted if settings_obj.emit_meta_keywords is True)
    final_keywords = (
        (override.meta_keywords if override and override.meta_keywords else '')
        or keywords
        or ''
    ).strip()

    # Resolve canonical URL
    final_canonical_override = (
        (override.canonical_override if override and override.canonical_override else '')
        or canonical_override
        or ''
    ).strip()
    if final_canonical_override:
        canonical_url = _abs_url(base_url, final_canonical_override)
    else:
        path = canonical_path or request.path
        canonical_url = _abs_url(base_url, path)

    # Resolve robots directive (protect *.run.app preview domains unconditionally)
    host = (request.get_host() or '').split(':', 1)[0].lower()
    if settings_obj and settings_obj.block_run_app_indexing and host.endswith('.run.app'):
        final_robots = 'noindex, nofollow'
    elif robots:
        final_robots = robots
    elif override and override.robots_directives:
        final_robots = override.robots_directives
    else:
        final_robots = 'index, follow'

    # Resolve OG / Twitter image
    if override and override.og_image:
        final_og_image = _abs_url(base_url, override.og_image.url)
    elif og_image_url:
        final_og_image = _abs_url(base_url, og_image_url)
    else:
        final_og_image = _default_image_url(base_url, settings_obj)

    # BreadcrumbList JSON-LD payload
    breadcrumb_ld = None
    if breadcrumbs:
        breadcrumb_ld = {
            '@context': 'https://schema.org',
            '@type': 'BreadcrumbList',
            'itemListElement': [
                {
                    '@type': 'ListItem',
                    'position': idx,
                    'name': item['name'],
                    'item': _abs_url(base_url, item['url']),
                }
                for idx, item in enumerate(breadcrumbs, start=1)
            ],
        }

    return {
        'base_url': base_url,
        'title': final_title,
        'og_title': raw_title if include_suffix else final_title,
        'description': final_desc,
        'keywords': final_keywords if (settings_obj and settings_obj.emit_meta_keywords and final_keywords) else '',
        'og_type': og_type,
        'og_image': final_og_image,
        'og_image_alt': og_image_alt or final_title,
        'canonical_url': canonical_url,
        'robots': final_robots,
        'twitter_handle': settings_obj.twitter_handle if settings_obj else '',
        'breadcrumb_ld': breadcrumb_ld,
    }


def build_seo_for_object(request, obj, *, og_type='website', description_fallback='', breadcrumbs=None):
    """Build SEO context from a model instance inheriting SEOMixin (Argument, Project, CustomPage)."""
    settings_obj = get_seo_settings()
    base_url = settings_obj.clean_base_url if settings_obj else 'https://hudisthinking.com'

    title = getattr(obj, 'seo_title', '') or getattr(obj, 'title', '')
    desc = getattr(obj, 'meta_description', '') or description_fallback or title
    keywords = getattr(obj, 'meta_keywords', '') or ''
    canonical_override = getattr(obj, 'canonical_override', '') or ''
    robots = 'noindex, follow' if getattr(obj, 'noindex', False) else 'index, follow'

    image_url = ''
    og_img = getattr(obj, 'og_image', None)
    feat_img = getattr(obj, 'featured_image', None)
    if og_img:
        image_url = _abs_url(base_url, og_img.url)
    elif feat_img:
        image_url = _abs_url(base_url, feat_img.url)

    return build_seo_context(
        request,
        title=title,
        description=desc,
        keywords=keywords,
        og_type=og_type,
        og_image_url=image_url,
        og_image_alt=getattr(obj, 'title', ''),
        canonical_path=obj.get_absolute_url(),
        canonical_override=canonical_override,
        robots=robots,
        breadcrumbs=breadcrumbs,
    )
