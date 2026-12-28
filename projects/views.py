from pathlib import Path
from django.conf import settings
from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from django.templatetags.static import static
from seo.helpers import build_seo_context, build_seo_for_object
from .models import Project, ProjectCategory


def _resolve_static_cover(slug: str) -> str:
    rel = f"images/projects/{slug}.png"
    if (Path(settings.BASE_DIR) / 'static' / rel).exists():
        return static(rel)
    return ''


def project_list(request):
    type_slug = request.GET.get('type', '').strip()
    search_query = request.GET.get('q', '').strip()

    categories = ProjectCategory.objects.all().order_by('order', 'name')
    projects = Project.objects.filter(is_published=True).select_related('project_type')

    if type_slug:
        projects = projects.filter(project_type__slug=type_slug)

    if search_query:
        projects = projects.filter(
            Q(title__icontains=search_query) |
            Q(tagline__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(platform__icontains=search_query) |
            Q(version__icontains=search_query)
        ).distinct()

    is_filtered = bool(type_slug or search_query)
    seo = build_seo_context(
        request,
        title="Projects & Software",
        description="Downloadable indie games, desktop utilities, Arch Linux configs, and dialectical software tools by HudIsThinking.",
        canonical_path="/projects/",
        robots='noindex, follow' if is_filtered else '',
        breadcrumbs=[
            {'name': 'Home', 'url': '/'},
            {'name': 'Projects', 'url': '/projects/'},
        ],
        use_route_override=not is_filtered,
    )

    return render(request, 'projects/list.html', {
        'projects': projects,
        'current_type': type_slug,
        'search_query': search_query,
        'project_types': categories,
        'seo': seo,
    })


def project_detail(request, slug):
    project = get_object_or_404(
        Project.objects.select_related('project_type'),
        slug=slug,
        is_published=True
    )
    static_cover_url = '' if project.featured_image else _resolve_static_cover(project.slug)

    seo = build_seo_for_object(
        request,
        project,
        og_type='website',
        description_fallback=project.tagline or project.title,
        breadcrumbs=[
            {'name': 'Home', 'url': '/'},
            {'name': 'Projects', 'url': '/projects/'},
            {'name': project.title, 'url': project.get_absolute_url()},
        ],
    )
    # Upgrade OG / Twitter / schema image to static project cover when no DB upload exists
    if static_cover_url and not project.og_image and not project.featured_image:
        seo['og_image'] = f"{seo['base_url']}{static_cover_url}"

    software_ld = {
        '@context': 'https://schema.org',
        '@type': 'SoftwareApplication',
        'name': project.title,
        'operatingSystem': project.platform,
        'applicationCategory': project.project_type.name if project.project_type else 'Software',
        'softwareVersion': project.version,
        'description': seo['description'],
        'image': seo['og_image'],
        'url': seo['canonical_url'],
        'datePublished': project.release_date.isoformat() if project.release_date else None,
        'author': {
            '@type': 'Organization',
            'name': 'HudIsThinking LLC',
        },
    }
    dl_link = project.get_download_link
    if dl_link:
        software_ld['downloadUrl'] = (
            dl_link if dl_link.startswith(('http://', 'https://'))
            else f"{seo['base_url']}{dl_link}"
        )

    related_qs = Project.objects.filter(is_published=True).exclude(pk=project.pk).select_related('project_type')
    same_cat = list(related_qs.filter(project_type=project.project_type)[:3]) if project.project_type else []
    if len(same_cat) < 3:
        existing_ids = {p.pk for p in same_cat}
        extra = list(related_qs.exclude(pk__in=existing_ids)[: 3 - len(same_cat)])
        related_projects = same_cat + extra
    else:
        related_projects = same_cat

    cat_slug = project.project_type.slug if project.project_type else ''
    noun_map = {
        'games': 'game',
        'desktop-tools': 'tool',
        'web-archives': 'tool',
        'novels-writing': 'novel',
        'series': 'series',
    }
    project_access_noun = noun_map.get(cat_slug, 'project')
    is_fan_project = project.slug == 'arch-monochrome-shell'

    return render(request, 'projects/detail.html', {
        'project': project,
        'project_access_noun': project_access_noun,
        'is_fan_project': is_fan_project,
        'static_cover_url': static_cover_url,
        'related_projects': related_projects,
        'seo': seo,
        'software_ld': software_ld,
    })
