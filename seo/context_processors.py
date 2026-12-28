from .helpers import get_seo_settings, build_seo_context


def seo_context(request):
    settings_obj = get_seo_settings()
    default_seo = build_seo_context(request, robots='index, follow')
    return {
        'seo_settings': settings_obj,
        'seo_default': default_seo,
    }
