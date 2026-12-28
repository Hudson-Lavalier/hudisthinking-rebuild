from django.shortcuts import render, get_object_or_404
from .models import AboutPage, ConnectPage, CustomPage
from philosophy.models import Argument
from projects.models import Project
from seo.helpers import build_seo_context, build_seo_for_object


def home(request):
    recent_arguments = Argument.objects.filter(is_published=True)[:4]
    recent_projects = Project.objects.filter(is_published=True)[:3]
    seo = build_seo_context(
        request,
        title="HudIsThinking | Philosophy, Dialectic & Indie Software",
        description="Personal archive of formal philosophical arguments, HudIsThinking Connect debate platform, and downloadable indie software works.",
        canonical_path="/",
        include_suffix=False,
        use_route_override=True,
    )
    return render(request, 'home.html', {
        'recent_arguments': recent_arguments,
        'recent_projects': recent_projects,
        'seo': seo,
    })


def about(request):
    about_obj = AboutPage.get_solo()
    seo = build_seo_context(
        request,
        title=about_obj.title or "About HudIsThinking LLC",
        description=about_obj.meta_description or "About HudIsThinking LLC — independent philosophical research, dialectical tools, and software development.",
        og_image_url=about_obj.featured_image.url if about_obj.featured_image else '',
        canonical_path="/about/",
        breadcrumbs=[
            {'name': 'Home', 'url': '/'},
            {'name': 'About', 'url': '/about/'},
        ],
        use_route_override=True,
    )
    return render(request, 'about.html', {
        'about': about_obj,
        'seo': seo,
    })


def connect(request):
    connect_page = ConnectPage.get_solo()
    seo = build_seo_context(
        request,
        title="HudIsThinking Connect | Philosophy Publishing & Live Debates",
        description="HudIsThinking Connect: Platform for publishing philosophical works, hosting treatises, scheduling live debates, and structured dialectical inquiry.",
        canonical_path="/connect/",
        breadcrumbs=[
            {'name': 'Home', 'url': '/'},
            {'name': 'Connect', 'url': '/connect/'},
        ],
        use_route_override=True,
    )
    return render(request, 'connect.html', {
        'connect': connect_page,
        'seo': seo,
    })


def custom_page(request, slug):
    page = get_object_or_404(CustomPage, slug=slug, is_published=True)
    seo = build_seo_for_object(
        request,
        page,
        og_type='article',
        description_fallback=f"{page.title} — HudIsThinking LLC.",
        breadcrumbs=[
            {'name': 'Home', 'url': '/'},
            {'name': page.title, 'url': page.get_absolute_url()},
        ],
    )
    return render(request, 'custom_page.html', {
        'page': page,
        'seo': seo,
    })
