from pathlib import Path
from django.conf import settings
from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from django.templatetags.static import static
from seo.helpers import build_seo_context, build_seo_for_object
from .models import Argument, PhilosophyCategory, PhilosophyTag


def _resolve_static_cover(slug: str) -> str:
    covers_dir = Path(settings.BASE_DIR) / 'static' / 'images' / 'philosophy'
    for ext in ('jpg', 'png', 'webp'):
        if (covers_dir / f'{slug}.{ext}').exists():
            return static(f'images/philosophy/{slug}.{ext}')
    return ''


def argument_list(request):
    category_slug = request.GET.get('category', '').strip()
    tag_slug = request.GET.get('tag', '').strip()
    search_query = request.GET.get('q', '').strip()

    categories = PhilosophyCategory.objects.all().order_by('order', 'name')
    all_tags = PhilosophyTag.objects.all().order_by('name')
    arguments = Argument.objects.filter(is_published=True).select_related('category').prefetch_related('tags')

    if category_slug:
        arguments = arguments.filter(category__slug=category_slug)

    if tag_slug:
        arguments = arguments.filter(tags__slug=tag_slug)

    if search_query:
        arguments = arguments.filter(
            Q(title__icontains=search_query) |
            Q(thesis__icontains=search_query) |
            Q(content__icontains=search_query) |
            Q(tags__name__icontains=search_query)
        ).distinct()

    is_filtered = bool(category_slug or tag_slug or search_query)
    seo = build_seo_context(
        request,
        title="Philosophy & Arguments",
        description="Archive of formal philosophical arguments, essays, epistemology, metaphysics, and theology writings by HudIsThinking.",
        canonical_path="/philosophy/",
        robots='noindex, follow' if is_filtered else '',
        breadcrumbs=[
            {'name': 'Home', 'url': '/'},
            {'name': 'Philosophy', 'url': '/philosophy/'},
        ],
        use_route_override=not is_filtered,
    )

    return render(request, 'philosophy/list.html', {
        'arguments': arguments,
        'current_category': category_slug,
        'current_tag': tag_slug,
        'search_query': search_query,
        'categories': categories,
        'all_tags': all_tags,
        'seo': seo,
    })


def argument_detail(request, slug):
    argument = get_object_or_404(
        Argument.objects.prefetch_related('tags').select_related('category'),
        slug=slug,
        is_published=True
    )
    static_cover_url = '' if argument.featured_image else _resolve_static_cover(argument.slug)
    seo = build_seo_for_object(
        request,
        argument,
        og_type='article',
        description_fallback=argument.thesis or f"{argument.title} by HudIsThinking",
        breadcrumbs=[
            {'name': 'Home', 'url': '/'},
            {'name': 'Philosophy', 'url': '/philosophy/'},
            {'name': argument.title, 'url': argument.get_absolute_url()},
        ],
    )
    if static_cover_url and not argument.og_image and not argument.featured_image:
        seo['og_image'] = f"{seo['base_url']}{static_cover_url}"
    word_count = len((argument.content or '').split())
    article_ld = {
        '@context': 'https://schema.org',
        '@type': 'Article',
        'headline': argument.title,
        'description': seo['description'],
        'image': [seo['og_image']],
        'datePublished': argument.published_date.isoformat() if argument.published_date else None,
        'dateModified': argument.updated_at.isoformat() if argument.updated_at else None,
        'wordCount': word_count,
        'author': {
            '@type': 'Organization',
            'name': 'HudIsThinking LLC',
        },
        'publisher': {
            '@type': 'Organization',
            'name': 'HudIsThinking LLC',
        },
        'mainEntityOfPage': {
            '@type': 'WebPage',
            '@id': seo['canonical_url'],
        },
    }
    if argument.category:
        article_ld['articleSection'] = argument.category.name
    tags_list = [t.name for t in argument.tags.all()]
    if tags_list:
        article_ld['keywords'] = ', '.join(tags_list)

    return render(request, 'philosophy/detail.html', {
        'argument': argument,
        'static_cover_url': static_cover_url,
        'seo': seo,
        'article_ld': article_ld,
    })
