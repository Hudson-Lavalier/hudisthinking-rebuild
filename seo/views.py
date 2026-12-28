from django.contrib.admin.views.decorators import staff_member_required
from django.http import HttpResponse
from django.shortcuts import render
from core.models import CustomPage
from philosophy.models import Argument
from projects.models import Project
from .audit import (
    audit_argument,
    audit_custom_page,
    audit_page_override,
    audit_project,
)
from .models import PageSEOOverride, Redirect, SEOSettings


def robots_txt(request):
    seo_settings = SEOSettings.get_solo()
    host = (request.get_host() or '').split(':', 1)[0].lower()

    if seo_settings.block_run_app_indexing and host.endswith('.run.app'):
        body = "User-agent: *\nDisallow: /\n"
    elif seo_settings.custom_robots_txt.strip():
        body = seo_settings.custom_robots_txt.strip() + "\n"
    else:
        lines = [
            "User-agent: *",
            "Allow: /",
            "Disallow: /admin/",
            "Disallow: /api/",
        ]
        if seo_settings.enable_sitemap:
            lines.append("")
            lines.append(f"Sitemap: {seo_settings.clean_base_url}/sitemap.xml")
        body = "\n".join(lines) + "\n"

    response = HttpResponse(body, content_type="text/plain; charset=utf-8")
    if seo_settings.block_run_app_indexing and host.endswith('.run.app'):
        response['X-Robots-Tag'] = 'noindex, nofollow'
    return response


@staff_member_required
def seo_dashboard_view(request):
    seo_settings = SEOSettings.get_solo()
    rows = []

    for ov in PageSEOOverride.objects.all():
        audit = audit_page_override(ov)
        rows.append({
            'kind': 'Route Override',
            'title': f"{ov.label} ({ov.path})",
            'url': ov.path,
            'admin_url': f"/admin/seo/pageseooverride/{ov.pk}/change/",
            'score': audit['score'],
            'grade': audit['grade'],
            'focus_keyword': ov.focus_keyword,
            'has_desc': bool(ov.meta_description),
            'has_image': bool(ov.og_image),
            'indexable': 'noindex' not in (ov.robots_directives or '').lower(),
            'issues': [c['label'] for c in audit['checks'] if c['status'] != 'pass'],
        })

    for arg in Argument.objects.all():
        audit = audit_argument(arg)
        rows.append({
            'kind': 'Philosophy',
            'title': arg.title,
            'url': arg.get_absolute_url(),
            'admin_url': f"/admin/philosophy/argument/{arg.pk}/change/",
            'score': audit['score'],
            'grade': audit['grade'],
            'focus_keyword': arg.focus_keyword,
            'has_desc': bool(arg.meta_description or arg.thesis),
            'has_image': bool(arg.og_image or arg.featured_image),
            'indexable': arg.is_published and not arg.noindex,
            'issues': [c['label'] for c in audit['checks'] if c['status'] != 'pass'],
        })

    for proj in Project.objects.all():
        audit = audit_project(proj)
        rows.append({
            'kind': 'Project',
            'title': proj.title,
            'url': proj.get_absolute_url(),
            'admin_url': f"/admin/projects/project/{proj.pk}/change/",
            'score': audit['score'],
            'grade': audit['grade'],
            'focus_keyword': proj.focus_keyword,
            'has_desc': bool(proj.meta_description or proj.tagline),
            'has_image': bool(proj.og_image or proj.featured_image),
            'indexable': proj.is_published and not proj.noindex,
            'issues': [c['label'] for c in audit['checks'] if c['status'] != 'pass'],
        })

    for page in CustomPage.objects.all():
        audit = audit_custom_page(page)
        rows.append({
            'kind': 'Custom Page',
            'title': page.title,
            'url': page.get_absolute_url(),
            'admin_url': f"/admin/core/custompage/{page.pk}/change/",
            'score': audit['score'],
            'grade': audit['grade'],
            'focus_keyword': page.focus_keyword,
            'has_desc': bool(page.meta_description),
            'has_image': bool(page.og_image or page.featured_image),
            'indexable': page.is_published and not page.noindex,
            'issues': [c['label'] for c in audit['checks'] if c['status'] != 'pass'],
        })

    rows.sort(key=lambda r: r['score'])
    total = len(rows)
    avg_score = round(sum(r['score'] for r in rows) / total) if total else 0
    indexable_count = sum(1 for r in rows if r['indexable'])
    missing_kw_count = sum(1 for r in rows if not r['focus_keyword'])
    missing_desc_count = sum(1 for r in rows if not r['has_desc'])
    redirect_count = Redirect.objects.filter(is_active=True).count()

    return render(request, 'admin/seo/dashboard.html', {
        'title': 'SEO & Indexing Dashboard',
        'seo_settings': seo_settings,
        'rows': rows,
        'stats': {
            'total': total,
            'avg_score': avg_score,
            'indexable': indexable_count,
            'missing_kw': missing_kw_count,
            'missing_desc': missing_desc_count,
            'redirects': redirect_count,
        },
        'analytics_configured': bool(
            seo_settings.gtm_id
            or seo_settings.ga4_measurement_id
            or seo_settings.plausible_domain
            or (seo_settings.umami_website_id and seo_settings.umami_script_url)
        ),
    })
