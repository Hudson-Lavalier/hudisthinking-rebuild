from django.shortcuts import render, get_object_or_404
from .models import AboutPage, ConnectPage, CustomPage
from philosophy.models import Argument
from projects.models import Project
from seo.helpers import build_seo_context, build_seo_for_object


def home(request):
    all_arguments = list(
        Argument.objects.filter(is_published=True)
        .select_related('category')
        .prefetch_related('tags')
    )
    all_projects = list(
        Project.objects.filter(is_published=True)
        .select_related('project_type')
    )
    recent_arguments = all_arguments[:6]
    recent_projects = all_projects[:6]

    # Build Obsidian-style knowledge graph payload (SSR JSON, zero extra fetch)
    nodes = [
        {
            'id': 'root',
            'label': 'HudIsThinking',
            'kind': 'root',
            'cluster': 'ecosystem',
            'url': '/',
            'meta': 'Core Archive & Ecosystem',
            'summary': 'Central node connecting formal philosophy, dialectical tools, and indie software.',
            'radius': 22,
        },
        {
            'id': 'hub:philosophy',
            'label': 'Philosophy',
            'kind': 'hub',
            'cluster': 'philosophy',
            'url': '/philosophy/',
            'meta': f'{len(all_arguments)} published work{"s" if len(all_arguments) != 1 else ""}',
            'summary': 'Formal arguments, essays, epistemology, metaphysics, and ethics.',
            'radius': 15,
        },
        {
            'id': 'hub:projects',
            'label': 'Projects',
            'kind': 'hub',
            'cluster': 'projects',
            'url': '/projects/',
            'meta': f'{len(all_projects)} release{"s" if len(all_projects) != 1 else ""}',
            'summary': 'Downloadable indie games, desktop utilities, and experimental tools.',
            'radius': 15,
        },
        {
            'id': 'hub:connect',
            'label': 'Connect',
            'kind': 'hub',
            'cluster': 'ecosystem',
            'url': '/connect/',
            'external_url': 'https://connect.hudisthinking.com/register',
            'meta': 'Community & Live Debates',
            'summary': 'Publish philosophy across 16 fields, join discussion rooms, and schedule live Discord debates.',
            'radius': 15,
        },
        {
            'id': 'hub:about',
            'label': 'About',
            'kind': 'hub',
            'cluster': 'ecosystem',
            'url': '/about/',
            'meta': 'HudIsThinking LLC',
            'summary': 'Background, philosophy, and mission behind HudIsThinking.',
            'radius': 12,
        },
    ]

    edges = [
        {'source': 'root', 'target': 'hub:philosophy', 'weight': 1.0},
        {'source': 'root', 'target': 'hub:projects', 'weight': 1.0},
        {'source': 'root', 'target': 'hub:connect', 'weight': 1.0},
        {'source': 'root', 'target': 'hub:about', 'weight': 0.8},
        {'source': 'hub:philosophy', 'target': 'hub:connect', 'weight': 0.9},
    ]
    edge_keys = {(e['source'], e['target']) for e in edges}
    node_ids = {n['id'] for n in nodes}

    def add_edge(src, tgt, weight=0.6):
        if src == tgt or (src, tgt) in edge_keys or (tgt, src) in edge_keys:
            return
        edge_keys.add((src, tgt))
        edges.append({'source': src, 'target': tgt, 'weight': weight})

    # Track tag/category usage to connect related items
    for arg in all_arguments:
        arg_id = f'arg:{arg.slug}'
        words = len((arg.content or '').split())
        node_ids.add(arg_id)
        nodes.append({
            'id': arg_id,
            'label': arg.title,
            'kind': 'argument',
            'cluster': 'philosophy',
            'url': arg.get_absolute_url(),
            'meta': f"{arg.category.name if arg.category else 'Philosophy'} • {arg.estimated_read_time}",
            'summary': arg.thesis or arg.meta_description or 'Philosophical argument in the archive.',
            'radius': min(12, max(8, 7 + words // 450)),
            'edit_url': f'/admin/philosophy/argument/{arg.pk}/change/' if request.user.is_staff else '',
        })
        add_edge('hub:philosophy', arg_id, 0.85)

        if arg.category:
            cat_id = f'pcat:{arg.category.slug}'
            if cat_id not in node_ids:
                node_ids.add(cat_id)
                nodes.append({
                    'id': cat_id,
                    'label': arg.category.name,
                    'kind': 'category',
                    'cluster': 'philosophy',
                    'url': f'/philosophy/?category={arg.category.slug}',
                    'meta': 'Philosophy Category',
                    'summary': arg.category.description or f'All works filed under {arg.category.name}.',
                    'radius': 8,
                })
                add_edge('hub:philosophy', cat_id, 0.5)
            add_edge(arg_id, cat_id, 0.55)

        for tag in arg.tags.all():
            tag_id = f'tag:{tag.slug}'
            if tag_id not in node_ids:
                node_ids.add(tag_id)
                nodes.append({
                    'id': tag_id,
                    'label': f'#{tag.name}',
                    'kind': 'tag',
                    'cluster': 'philosophy',
                    'url': f'/philosophy/?tag={tag.slug}',
                    'meta': 'Topic Tag',
                    'summary': tag.description or f'Works exploring {tag.name}.',
                    'radius': 6,
                })
            add_edge(arg_id, tag_id, 0.45)

    for proj in all_projects:
        proj_id = f'proj:{proj.slug}'
        node_ids.add(proj_id)
        nodes.append({
            'id': proj_id,
            'label': proj.title,
            'kind': 'project',
            'cluster': 'projects',
            'url': proj.get_absolute_url(),
            'meta': f"{proj.project_type.name if proj.project_type else 'Software'} • v{proj.version} • {proj.platform}",
            'summary': proj.tagline or proj.meta_description or 'Software project by HudIsThinking.',
            'radius': 10,
            'edit_url': f'/admin/projects/project/{proj.pk}/change/' if request.user.is_staff else '',
        })
        add_edge('hub:projects', proj_id, 0.85)

        if proj.project_type:
            pt_id = f'pjt:{proj.project_type.slug}'
            if pt_id not in node_ids:
                node_ids.add(pt_id)
                nodes.append({
                    'id': pt_id,
                    'label': proj.project_type.name,
                    'kind': 'category',
                    'cluster': 'projects',
                    'url': f'/projects/?type={proj.project_type.slug}',
                    'meta': 'Project Category',
                    'summary': proj.project_type.description or f'Software & builds in {proj.project_type.name}.',
                    'radius': 8,
                })
                add_edge('hub:projects', pt_id, 0.5)
            add_edge(proj_id, pt_id, 0.55)

        # Meaningful cross-cluster bridges between thinking tools & philosophy
        if proj.slug in ('argument-board-app', 'interactive-writer', 'nesd', 'nesd-archive'):
            add_edge(proj_id, 'hub:philosophy', 0.45)
        if proj.slug in ('argument-board-app',):
            add_edge(proj_id, 'hub:connect', 0.5)

    graph_payload = {
        'nodes': nodes,
        'edges': edges,
    }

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
        'all_arguments': all_arguments,
        'all_projects': all_projects,
        'graph_payload': graph_payload,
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
        title="HudIsThinking Connect | Philosophy Community & Live Debates",
        description="Publish philosophy essays and formal arguments, join focused discussion rooms, and schedule moderated live debates across 16 fields. Free to join.",
        canonical_path="/connect/",
        breadcrumbs=[
            {'name': 'Home', 'url': '/'},
            {'name': 'Connect', 'url': '/connect/'},
        ],
        use_route_override=True,
    )
    connect_ld = {
        '@context': 'https://schema.org',
        '@type': 'WebApplication',
        'name': 'HudIsThinking Connect',
        'url': 'https://connect.hudisthinking.com/',
        'applicationCategory': 'SocialNetworkingApplication',
        'operatingSystem': 'All (Web)',
        'description': seo['description'],
        'offers': {
            '@type': 'Offer',
            'price': '0',
            'priceCurrency': 'USD',
        },
        'publisher': {
            '@type': 'Organization',
            'name': 'HudIsThinking LLC',
        },
    }
    faq_ld = {
        '@context': 'https://schema.org',
        '@type': 'FAQPage',
        'mainEntity': [
            {
                '@type': 'Question',
                'name': 'Do I need a philosophy degree to join HudIsThinking Connect?',
                'acceptedAnswer': {
                    '@type': 'Answer',
                    'text': 'Not at all. Connect is built for independent thinkers, students, writers, and curious readers just as much as academics.',
                },
            },
            {
                '@type': 'Question',
                'name': 'Is HudIsThinking Connect free?',
                'acceptedAnswer': {
                    '@type': 'Answer',
                    'text': 'Yes. Creating an account, browsing the archive, publishing your own arguments, joining discussion rooms, and requesting or following debates are free.',
                },
            },
            {
                '@type': 'Question',
                'name': 'How do live debates work on Connect?',
                'acceptedAnswer': {
                    '@type': 'Answer',
                    'text': 'You submit a debate request inside Connect with the topic, your opponent Discord handle, an optional linked work from the archive, and preferred times. Moderators review it, and approved debates appear on the Events calendar.',
                },
            },
            {
                '@type': 'Question',
                'name': 'What happens to the things I publish?',
                'acceptedAnswer': {
                    '@type': 'Answer',
                    'text': 'You keep authorship of your writing, can edit pieces later, and can choose a Creative Commons or Public Domain license. You can delete your account anytime from profile settings.',
                },
            },
        ],
    }
    return render(request, 'connect.html', {
        'connect': connect_page,
        'seo': seo,
        'connect_ld': connect_ld,
        'faq_ld': faq_ld,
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
