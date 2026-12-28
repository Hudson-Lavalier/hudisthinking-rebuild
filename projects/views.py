from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from seo.helpers import build_seo_context, build_seo_for_object
from .models import Project, ProjectCategory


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

    return render(request, 'projects/detail.html', {
        'project': project,
        'seo': seo,
        'software_ld': software_ld,
    })
