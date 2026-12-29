import json
from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.inclusion_tag('seo/head_tags.html', takes_context=True)
def render_seo_head(context, seo_data=None):
    seo = seo_data or context.get('seo') or context.get('seo_default') or {}
    seo_settings = context.get('seo_settings')
    site_config = context.get('site_config')
    site_name = context.get('SITE_NAME', 'HudIsThinking')
    llc_name = context.get('LLC_NAME', 'HudIsThinking LLC')
    base_url = seo.get('base_url') or (seo_settings.clean_base_url if seo_settings else 'https://hudisthinking.com')

    # Global WebSite + Organization JSON-LD graph
    org = {
        '@type': 'Organization',
        '@id': f"{base_url}/#organization",
        'name': llc_name,
        'url': f"{base_url}/",
        'logo': f"{base_url}/static/images/logo.png",
    }
    if seo_settings and seo_settings.same_as_list:
        org['sameAs'] = seo_settings.same_as_list

    website = {
        '@type': 'WebSite',
        '@id': f"{base_url}/#website",
        'name': site_name,
        'url': f"{base_url}/",
        'description': seo.get('description') or context.get('SITE_DESCRIPTION', ''),
        'publisher': {'@id': f"{base_url}/#organization"},
        'potentialAction': {
            '@type': 'SearchAction',
            'target': f"{base_url}/philosophy/?q={{search_term_string}}",
            'query-input': 'required name=search_term_string',
        },
    }

    graph = [org, website]
    if seo.get('breadcrumb_ld'):
        graph.append(seo['breadcrumb_ld'])

    global_ld = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('</', '<\\/')

    return {
        'seo': seo,
        'seo_settings': seo_settings,
        'site_config': site_config,
        'SITE_NAME': site_name,
        'global_ld_json': mark_safe(global_ld),
        'enable_rss': bool(seo_settings.enable_rss) if seo_settings else True,
        'base_url': base_url,
    }


@register.simple_tag
def json_ld_script(data: dict):
    """Safely serialize a Python dict into an application/ld+json script tag."""
    if not data:
        return ''
    serialized = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
    return mark_safe(f'<script type="application/ld+json">{serialized}</script>')


@register.inclusion_tag('seo/google_tag.html', takes_context=True)
def render_google_tag(context):
    """
    Emit the single authoritative Google tag (GTM-XXXX preferred, else GA4 G-XXXX)
    immediately after <head>. Never emits both to prevent duplicate tag firing.
    """
    seo_settings = context.get('seo_settings')
    request = context.get('request')
    host = (request.get_host() if request else '').split(':', 1)[0].lower()
    if seo_settings and seo_settings.block_run_app_indexing and host.endswith('.run.app'):
        return {'gtm_id': '', 'ga4_measurement_id': ''}
    return {
        'gtm_id': seo_settings.gtm_id.strip() if (seo_settings and seo_settings.gtm_id) else '',
        'ga4_measurement_id': seo_settings.ga4_measurement_id.strip() if (seo_settings and seo_settings.ga4_measurement_id) else '',
    }
