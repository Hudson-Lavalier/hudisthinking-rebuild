import re


def _strip_markdown(text: str) -> str:
    if not text:
        return ''
    text = re.sub(r'```.*?```', ' ', text, flags=re.DOTALL)
    text = re.sub(r'!\[[^\]]*\]\([^)]*\)', ' ', text)
    text = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', text)
    text = re.sub(r'[#>*_~`]', ' ', text)
    return re.sub(r'\s+', ' ', text).strip()


def run_seo_audit(
    *,
    title: str = '',
    description: str = '',
    body: str = '',
    slug: str = '',
    focus_keyword: str = '',
    has_image: bool = False,
    is_published: bool = True,
    noindex: bool = False,
    min_words: int = 150,
    check_body: bool = True,
) -> dict:
    """
    Evaluate an object's SEO readiness and return a 0-100 score plus check details.
    Each check dict has keys: status ('pass'|'warn'|'fail'), label, detail.
    """
    checks = []
    title_clean = (title or '').strip()
    desc_clean = (description or '').strip()
    kw = (focus_keyword or '').strip().lower()
    plain_body = _strip_markdown(body)
    words = plain_body.split()
    word_count = len(words)
    opening_text = ' '.join(words[:150]).lower()

    # 1. Title length (15 pts)
    tlen = len(title_clean)
    if 30 <= tlen <= 60:
        checks.append(('pass', 'Title Length', f'{tlen} chars (ideal 30-60).', 15))
    elif 20 <= tlen <= 70:
        checks.append(('warn', 'Title Length', f'{tlen} chars (ideal 30-60).', 10))
    elif tlen == 0:
        checks.append(('fail', 'Title Length', 'Missing title.', 0))
    else:
        checks.append(('warn', 'Title Length', f'{tlen} chars (too {"short" if tlen < 20 else "long"} for SERP).', 6))

    # 2. Meta description (20 pts)
    dlen = len(desc_clean)
    if 110 <= dlen <= 160:
        checks.append(('pass', 'Meta Description', f'{dlen} chars (ideal 110-160).', 20))
    elif 70 <= dlen < 110:
        checks.append(('warn', 'Meta Description', f'{dlen} chars (a bit short; aim for 110-160).', 13))
    elif dlen > 160:
        checks.append(('warn', 'Meta Description', f'{dlen} chars (may truncate past 160).', 12))
    elif dlen > 0:
        checks.append(('warn', 'Meta Description', f'{dlen} chars (too short; aim for 110-160).', 8))
    else:
        checks.append(('fail', 'Meta Description', 'Missing meta description.', 0))

    # 3. Focus keyword defined & placement (30 pts)
    if not kw:
        checks.append(('warn', 'Focus Keyword', 'Not set. Add a target phrase to verify alignment.', 0))
    else:
        kw_slug = re.sub(r'[^a-z0-9]+', '-', kw).strip('-')
        in_title = kw in title_clean.lower()
        in_desc = kw in desc_clean.lower()
        in_slug = bool(kw_slug) and (kw_slug in (slug or '').lower() or all(tok in (slug or '').lower() for tok in kw_slug.split('-') if len(tok) > 2))
        in_opening = kw in opening_text if check_body else True

        pts = 0
        if in_title:
            pts += 10
            checks.append(('pass', 'Keyword in Title', f'Found "{focus_keyword}" in title.', 10))
        else:
            checks.append(('warn', 'Keyword in Title', f'"{focus_keyword}" not found in title.', 0))

        if in_desc:
            pts += 8
            checks.append(('pass', 'Keyword in Description', 'Found in meta description.', 8))
        else:
            checks.append(('warn', 'Keyword in Description', 'Add focus keyword to meta description.', 0))

        if slug:
            if in_slug:
                checks.append(('pass', 'Keyword in URL Slug', f'Aligned with "{slug}".', 6))
            else:
                checks.append(('warn', 'Keyword in URL Slug', f'URL slug "{slug}" misses keyword tokens.', 0))
        else:
            checks.append(('pass', 'Keyword in URL Slug', 'Root route (skipped).', 6))

        if check_body:
            if in_opening:
                checks.append(('pass', 'Keyword in Intro', 'Present in first 150 words.', 6))
            else:
                checks.append(('warn', 'Keyword in Intro', 'Consider weaving keyword into the opening paragraph.', 0))
        else:
            checks.append(('pass', 'Keyword in Intro', 'Listing/static route (skipped).', 6))

    # 4. Content depth (15 pts)
    if not check_body:
        checks.append(('pass', 'Content Depth', 'Static/listing route (skipped).', 15))
    elif word_count >= min_words:
        checks.append(('pass', 'Content Depth', f'{word_count} words (meets {min_words}+ guideline).', 15))
    elif word_count >= max(50, min_words // 2):
        checks.append(('warn', 'Content Depth', f'{word_count} words (light; aim for {min_words}+).', 9))
    else:
        checks.append(('fail', 'Content Depth', f'Only {word_count} words (thin content risk).', 3))

    # 5. Social share image (10 pts)
    if has_image:
        checks.append(('pass', 'Social Share Image', 'Custom OG or featured image set.', 10))
    else:
        checks.append(('warn', 'Social Share Image', 'Uses default og-default.png; add a custom image for stronger CTR.', 5))

    # 6. Indexability (10 pts)
    if not is_published:
        checks.append(('warn', 'Indexability', 'Draft (not published or indexed).', 0))
    elif noindex:
        checks.append(('warn', 'Indexability', 'Marked noindex (excluded from search & sitemap).', 0))
    else:
        checks.append(('pass', 'Indexability', 'Published and indexable.', 10))

    max_score = 100
    raw_score = sum(c[3] for c in checks)
    score = max(0, min(max_score, raw_score))

    if score >= 80:
        grade = 'good'
    elif score >= 50:
        grade = 'warn'
    else:
        grade = 'poor'

    return {
        'score': score,
        'grade': grade,
        'word_count': word_count,
        'checks': [
            {'status': s, 'label': lbl, 'detail': det}
            for s, lbl, det, _ in checks
        ],
    }


def audit_argument(obj) -> dict:
    from pathlib import Path
    from django.conf import settings
    title = obj.seo_title or obj.title
    desc = obj.meta_description or obj.thesis or ''
    covers_dir = Path(settings.BASE_DIR) / 'static' / 'images' / 'philosophy'
    has_static_cover = any((covers_dir / f'{obj.slug}.{ext}').exists() for ext in ('jpg', 'png', 'webp'))
    return run_seo_audit(
        title=title,
        description=desc,
        body=f"{obj.thesis or ''} {obj.content or ''}",
        slug=obj.slug,
        focus_keyword=obj.focus_keyword,
        has_image=bool(obj.og_image or obj.featured_image or has_static_cover),
        is_published=obj.is_published,
        noindex=obj.noindex,
        min_words=300,
    )


def audit_project(obj) -> dict:
    from pathlib import Path
    from django.conf import settings
    title = obj.seo_title or obj.title
    desc = obj.meta_description or obj.tagline or ''
    has_static_cover = (Path(settings.BASE_DIR) / 'static' / 'images' / 'projects' / f'{obj.slug}.png').exists()
    return run_seo_audit(
        title=title,
        description=desc,
        body=f"{obj.tagline or ''} {obj.description or ''}",
        slug=obj.slug,
        focus_keyword=obj.focus_keyword,
        has_image=bool(obj.og_image or obj.featured_image or has_static_cover),
        is_published=obj.is_published,
        noindex=obj.noindex,
        min_words=100,
    )


def audit_custom_page(obj) -> dict:
    title = obj.seo_title or obj.title
    desc = obj.meta_description or ''
    return run_seo_audit(
        title=title,
        description=desc,
        body=obj.content or '',
        slug=obj.slug,
        focus_keyword=obj.focus_keyword,
        has_image=bool(obj.og_image or obj.featured_image),
        is_published=obj.is_published,
        noindex=obj.noindex,
        min_words=150,
    )


def audit_page_override(obj) -> dict:
    noindex = 'noindex' in (obj.robots_directives or '').lower()
    slug = obj.path.strip('/')
    return run_seo_audit(
        title=obj.seo_title or obj.label,
        description=obj.meta_description or '',
        body='',
        slug=slug,
        focus_keyword=obj.focus_keyword,
        has_image=bool(obj.og_image),
        is_published=True,
        noindex=noindex,
        check_body=False,
    )
