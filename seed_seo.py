"""
Idempotent SEO baseline seeder for HudIsThinkingSite.

Ensures every fresh Cloud Run container boots with:
- Global SEOSettings (pulling optional verification/analytics env vars so they survive redeploys)
- PageSEOOverride entries for core static/listing routes
- Sensible focus keywords and meta descriptions on seeded essays/projects (only where blank)
- Lower sitemap priority for legal compliance pages
"""
import os
from decimal import Decimal
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from core.models import CustomPage
from philosophy.models import Argument
from projects.models import Project
from seo.models import PageSEOOverride, SEOSettings


def seed_seo():
    # 1. Global SEOSettings (singleton id=1)
    seo_obj, _ = SEOSettings.objects.get_or_create(id=1)

    env_overrides = {
        'canonical_base_url': os.environ.get('SEO_CANONICAL_BASE_URL', '').strip(),
        'google_site_verification': os.environ.get('GOOGLE_SITE_VERIFICATION', '').strip(),
        'bing_site_verification': os.environ.get('BING_SITE_VERIFICATION', '').strip(),
        'gtm_id': os.environ.get('GTM_ID', '').strip(),
        'ga4_measurement_id': os.environ.get('GA4_MEASUREMENT_ID', '').strip(),
        'plausible_domain': os.environ.get('PLAUSIBLE_DOMAIN', '').strip(),
        'plausible_script_url': os.environ.get('PLAUSIBLE_SCRIPT_URL', '').strip(),
        'umami_website_id': os.environ.get('UMAMI_WEBSITE_ID', '').strip(),
        'umami_script_url': os.environ.get('UMAMI_SCRIPT_URL', '').strip(),
        'twitter_handle': os.environ.get('TWITTER_HANDLE', '').strip(),
    }
    changed = False
    for field, val in env_overrides.items():
        if val and getattr(seo_obj, field) != val:
            setattr(seo_obj, field, val)
            changed = True

    if not seo_obj.gtm_id.strip():
        seo_obj.gtm_id = "GTM-MDVDS9VP"
        changed = True

    if not seo_obj.same_as_links.strip():
        seo_obj.same_as_links = "https://connect.hudisthinking.com/"
        changed = True

    if changed:
        seo_obj.save()

    # 2. Core Route SEO Overrides
    route_defaults = [
        {
            'path': '/',
            'label': 'Homepage',
            'seo_title': 'HudIsThinking | Philosophy, Dialectic & Indie Software',
            'meta_description': 'Formal philosophical arguments, the HudIsThinking Connect debate platform, and downloadable indie games and software tools by HudIsThinking LLC.',
            'focus_keyword': 'HudIsThinking',
            'sitemap_priority': Decimal('1.0'),
            'sitemap_changefreq': 'weekly',
        },
        {
            'path': '/philosophy/',
            'label': 'Philosophy Archive',
            'seo_title': 'Philosophy & Formal Arguments | HudIsThinking',
            'meta_description': 'Read formal philosophical arguments, essays on predeterminism, epistemology, ethics, and philosophy of religion by HudIsThinking.',
            'focus_keyword': 'philosophical arguments',
            'sitemap_priority': Decimal('0.9'),
            'sitemap_changefreq': 'weekly',
        },
        {
            'path': '/projects/',
            'label': 'Projects & Software',
            'seo_title': 'Projects, Games & Software Tools | HudIsThinking',
            'meta_description': 'Explore downloadable indie games, dialectical tools, desktop utilities, and Arch Linux monochrome configs built by HudIsThinking.',
            'focus_keyword': 'indie software',
            'sitemap_priority': Decimal('0.9'),
            'sitemap_changefreq': 'weekly',
        },
        {
            'path': '/connect/',
            'label': 'About Connect',
            'seo_title': 'HudIsThinking Connect | Philosophy Community & Live Debates',
            'meta_description': 'Publish philosophy essays and formal arguments, join focused discussion rooms, and schedule moderated live debates across 16 fields. Free to join today.',
            'focus_keyword': 'philosophy debates',
            'sitemap_priority': Decimal('0.9'),
            'sitemap_changefreq': 'weekly',
        },
        {
            'path': '/about/',
            'label': 'About',
            'seo_title': 'About Hudson Amaral | HudIsThinking',
            'meta_description': "I'm Hudson Amaral — independent philosophical writer, software and game developer, and founder of HudIsThinking LLC.",
            'focus_keyword': 'Hudson Amaral',
            'sitemap_priority': Decimal('0.6'),
            'sitemap_changefreq': 'monthly',
        },
    ]
    for data in route_defaults:
        path = data['path']
        defaults = {k: v for k, v in data.items() if k != 'path'}
        PageSEOOverride.objects.get_or_create(path=path, defaults=defaults)

    # 3. Default focus keywords & priority tuning for seeded arguments
    arg_defaults = {
        'the-argument-from-spiritual-non-convergence': {
            'focus_keyword': 'spiritual non-convergence',
            'seo_title': 'The Argument from Spiritual Non-Convergence',
            'meta_description': 'Formal argument from spiritual non-convergence comparing divine hiddenness, Hume on miracles, falsifiability, and prayer trials across tested domains.',
        },
        'why-god-is-ultimately-responsible-for-sins-occurrence': {
            'focus_keyword': 'responsible for sin',
            'seo_title': 'Why God Is Ultimately Responsible for Sin’s Occurrence',
            'meta_description': 'Argument on why God is responsible for sin, engaging the problem of evil, the author of sin objection, Mackie, and the free will defense.',
        },
        'architectural-establishism-a-take-on-predeterminism': {
            'focus_keyword': 'architectural determinism',
            'seo_title': 'Architectural Determinism & Establishism on Predeterminism',
            'meta_description': 'How Architectural Establishism relates to architectural determinism — a formal philosophical framework examining predeterminism, agency, and structural design.',
        },
        'divine-hiddenness-why-is-everything-spiritual-hidden': {
            'focus_keyword': 'divine hiddenness',
            'seo_title': 'Beyond Divine Hiddenness: Why Are Spiritual Phenomena Hidden?',
            'meta_description': "Even as an atheist, I think Schellenberg's divine hiddenness premise misses the mark. The better question: why is the spiritual world hidden too?",
        },
    }
    for slug, cfg in arg_defaults.items():
        arg = Argument.objects.filter(slug=slug).first()
        if arg:
            dirty = False
            if not arg.focus_keyword or (slug == 'architectural-establishism-a-take-on-predeterminism' and arg.focus_keyword == 'predeterminism') or (slug == 'why-god-is-ultimately-responsible-for-sins-occurrence' and arg.focus_keyword == 'responsibility for sin'):
                arg.focus_keyword = cfg['focus_keyword']
                dirty = True
            if not arg.seo_title:
                arg.seo_title = cfg['seo_title'][:70]
                dirty = True
            if not arg.meta_description or slug in arg_defaults:
                arg.meta_description = cfg['meta_description'][:160]
                dirty = True
            if arg.sitemap_priority == Decimal('0.7'):
                arg.sitemap_priority = Decimal('0.8')
                dirty = True
            if dirty:
                arg.save()

    # 4. Default focus keywords for seeded projects (only if blank)
    proj_keywords = {
        'nesd': 'NESD',
        'nesd-archive': 'NESD archive',
        'ant-game': 'ant colony simulation game',
        'hud': 'H.U.D. command center',
        'tactical-deck-architect': 'philosophical deckbuilder game',
        'enmity': 'enmity',
        'polygambit': 'polygambit',
        'arch-monochrome-shell': 'Arch Linux monochrome shell',
        'argument-board-app': 'argument mapping board',
        'interactive-writer': 'gamified markdown writing app',
        'desktop-buddy-companion': 'desktop buddy companion',
        'terminal-trader-game': 'indie stock trading game',
    }
    for slug, kw in proj_keywords.items():
        proj = Project.objects.filter(slug=slug).first()
        if proj:
            dirty = False
            if not proj.focus_keyword:
                proj.focus_keyword = kw
                dirty = True
            if not proj.meta_description and proj.tagline:
                proj.meta_description = proj.tagline[:160]
                dirty = True
            if dirty:
                proj.save()

    # 5. Legal compliance pages: lower sitemap priority, keep indexable (helpful for app store reviews / trust)
    legal_slugs = [
        'privacy-policy',
        'terms-of-service',
        'terminal-trader-privacy-policy',
        'terminal-trader-terms-of-service',
    ]
    for slug in legal_slugs:
        page = CustomPage.objects.filter(slug=slug).first()
        if page:
            dirty = False
            if page.sitemap_priority != Decimal('0.3'):
                page.sitemap_priority = Decimal('0.3')
                dirty = True
            if page.sitemap_changefreq != 'yearly':
                page.sitemap_changefreq = 'yearly'
                dirty = True
            if not page.meta_description:
                page.meta_description = f"{page.title} for HudIsThinking LLC."[:160]
                dirty = True
            if not page.focus_keyword:
                page.focus_keyword = page.title.lower()[:120]
                dirty = True
            if dirty:
                page.save()

    print("SEO baseline seeded successfully.")


if __name__ == '__main__':
    seed_seo()
