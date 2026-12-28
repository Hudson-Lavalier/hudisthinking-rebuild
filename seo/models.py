from decimal import Decimal
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


CHANGEFREQ_CHOICES = [
    ('always', 'Always'),
    ('hourly', 'Hourly'),
    ('daily', 'Daily'),
    ('weekly', 'Weekly'),
    ('monthly', 'Monthly'),
    ('yearly', 'Yearly'),
    ('never', 'Never'),
]

ROBOTS_CHOICES = [
    ('index, follow', 'index, follow (Default)'),
    ('noindex, follow', 'noindex, follow'),
    ('index, nofollow', 'index, nofollow'),
    ('noindex, nofollow', 'noindex, nofollow'),
]


def normalize_path(path: str) -> str:
    """Normalize a URL path to start with '/' and end with '/' (root stays '/')."""
    p = (path or '').strip()
    if not p:
        return '/'
    if not p.startswith('/'):
        p = '/' + p
    # Preserve extension-like paths (e.g. /old-file.pdf) without adding trailing slash
    last_segment = p.rsplit('/', 1)[-1]
    if '.' not in last_segment and not p.endswith('/'):
        p += '/'
    return p


class SEOMixin(models.Model):
    """Reusable SEO & crawling controls inherited by dynamic content models."""

    seo_title = models.CharField(
        max_length=70,
        blank=True,
        help_text="Optional HTML <title> override (ideal: 30-60 characters). Falls back to title."
    )
    focus_keyword = models.CharField(
        max_length=120,
        blank=True,
        help_text="Primary target keyword/phrase used by the in-admin SEO audit (not emitted directly to HTML)."
    )
    og_image = models.ImageField(
        upload_to='seo/og/',
        blank=True,
        null=True,
        help_text="Optional 1200x630 social share image override (OpenGraph / Twitter Card)."
    )
    canonical_override = models.URLField(
        max_length=500,
        blank=True,
        help_text="Optional absolute canonical URL override (e.g. if cross-posted elsewhere)."
    )
    noindex = models.BooleanField(
        default=False,
        help_text="If checked, emits 'noindex, follow' and excludes this item from /sitemap.xml."
    )
    include_in_sitemap = models.BooleanField(
        default=True,
        help_text="Include this page in /sitemap.xml when published and indexable."
    )
    sitemap_priority = models.DecimalField(
        max_digits=2,
        decimal_places=1,
        default=Decimal('0.7'),
        validators=[MinValueValidator(Decimal('0.0')), MaxValueValidator(Decimal('1.0'))],
        help_text="Relative sitemap priority (0.0 to 1.0)."
    )
    sitemap_changefreq = models.CharField(
        max_length=20,
        choices=CHANGEFREQ_CHOICES,
        default='monthly',
        help_text="Hint for how frequently this content changes."
    )

    class Meta:
        abstract = True


class SEOSettings(models.Model):
    """Global singleton SEO, crawling, verification, and analytics configuration."""

    canonical_base_url = models.URLField(
        max_length=255,
        default='https://hudisthinking.com',
        help_text="Authoritative production origin (no trailing slash). Prevents .run.app or www. leaks in canonical URLs and sitemaps."
    )
    title_suffix = models.CharField(
        max_length=80,
        default=' | HudIsThinking',
        blank=True,
        help_text="Appended to page titles when not already present."
    )
    default_meta_description = models.TextField(
        blank=True,
        default="Personal archive of philosophical arguments, dialectical tools, and independent software works.",
        help_text="Fallback meta description used when a page has none set."
    )
    default_og_image = models.ImageField(
        upload_to='seo/branding/',
        blank=True,
        null=True,
        help_text="Default 1200x630 OpenGraph / Twitter card image (falls back to static/images/og-default.png)."
    )
    twitter_handle = models.CharField(
        max_length=50,
        blank=True,
        help_text="Optional X/Twitter handle (e.g. @hudisthinking)."
    )

    # Search Engine Verification
    google_site_verification = models.CharField(
        max_length=120,
        blank=True,
        help_text="Google Search Console verification token (content value only)."
    )
    bing_site_verification = models.CharField(
        max_length=120,
        blank=True,
        help_text="Bing Webmaster Tools msvalidate.01 token (content value only)."
    )

    # Analytics Integrations (Swup-aware)
    gtm_id = models.CharField(
        max_length=40,
        blank=True,
        help_text="Google Tag / GTM Container ID (e.g. GTM-MDVDS9VP). Rendered immediately after <head>. Takes precedence over standalone GA4 to avoid duplicate tags."
    )
    ga4_measurement_id = models.CharField(
        max_length=40,
        blank=True,
        help_text="Standalone GA4 Measurement ID (e.g. G-XXXXXXXXXX). Only loaded if GTM ID is blank."
    )
    plausible_domain = models.CharField(
        max_length=120,
        blank=True,
        help_text="Plausible Analytics domain (e.g. hudisthinking.com)."
    )
    plausible_script_url = models.URLField(
        max_length=255,
        blank=True,
        default='https://plausible.io/js/script.js',
        help_text="Plausible script URL (change only if self-hosting)."
    )
    umami_website_id = models.CharField(
        max_length=80,
        blank=True,
        help_text="Umami website ID UUID."
    )
    umami_script_url = models.URLField(
        max_length=255,
        blank=True,
        help_text="Umami script URL (e.g. https://cloud.umami.is/script.js)."
    )

    # Identity & Schema
    same_as_links = models.TextField(
        blank=True,
        help_text="One social/profile URL per line for Organization JSON-LD sameAs (GitHub, X, Itch.io, Connect, YouTube, etc.)."
    )

    # Crawling & Technical SEO Controls
    emit_meta_keywords = models.BooleanField(
        default=False,
        help_text="Emit <meta name='keywords'> HTML tag. Off by default because Google ignores it and competitors can read it."
    )
    redirect_www_to_apex = models.BooleanField(
        default=True,
        help_text="In production, 301-redirect www.hudisthinking.com to the canonical apex host."
    )
    block_run_app_indexing = models.BooleanField(
        default=True,
        help_text="Serve X-Robots-Tag: noindex, nofollow and Disallow: / on *.run.app preview hostnames."
    )
    enable_sitemap = models.BooleanField(
        default=True,
        help_text="Serve /sitemap.xml dynamically."
    )
    enable_rss = models.BooleanField(
        default=True,
        help_text="Serve /philosophy/feed/ and /projects/feed/ RSS 2.0 feeds."
    )
    custom_robots_txt = models.TextField(
        blank=True,
        help_text="Optional custom robots.txt body for production. Leave blank for the auto-generated default."
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Global SEO Settings"
        verbose_name_plural = "Global SEO Settings"

    def __str__(self):
        return f"Global SEO Settings ({self.clean_base_url})"

    @property
    def clean_base_url(self):
        return (self.canonical_base_url or 'https://hudisthinking.com').rstrip('/')

    @property
    def same_as_list(self):
        if not self.same_as_links:
            return []
        return [
            line.strip()
            for line in self.same_as_links.splitlines()
            if line.strip().startswith(('http://', 'https://'))
        ]

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(id=1)
        return obj


class PageSEOOverride(models.Model):
    """Per-route SEO metadata for fixed/listing pages (/, /philosophy/, /projects/, /connect/, /about/)."""

    path = models.CharField(
        max_length=255,
        unique=True,
        help_text="URL path (e.g. '/', '/philosophy/', '/projects/', '/connect/', '/about/')."
    )
    label = models.CharField(
        max_length=120,
        help_text="Human-readable label (e.g. 'Homepage', 'Philosophy Archive')."
    )
    seo_title = models.CharField(
        max_length=70,
        blank=True,
        help_text="HTML <title> for this route (ideal: 30-60 characters)."
    )
    meta_description = models.CharField(
        max_length=160,
        blank=True,
        help_text="Meta description (ideal: 120-160 characters)."
    )
    focus_keyword = models.CharField(
        max_length=120,
        blank=True,
        help_text="Primary target keyword/phrase for in-admin SEO audit."
    )
    meta_keywords = models.CharField(
        max_length=255,
        blank=True,
        help_text="Optional comma-separated keywords (emitted only if enabled globally)."
    )
    og_image = models.ImageField(
        upload_to='seo/og/',
        blank=True,
        null=True,
        help_text="Optional 1200x630 social share image override."
    )
    canonical_override = models.URLField(
        max_length=500,
        blank=True,
        help_text="Optional absolute canonical URL override."
    )
    robots_directives = models.CharField(
        max_length=40,
        choices=ROBOTS_CHOICES,
        default='index, follow'
    )
    include_in_sitemap = models.BooleanField(default=True)
    sitemap_priority = models.DecimalField(
        max_digits=2,
        decimal_places=1,
        default=Decimal('0.8'),
        validators=[MinValueValidator(Decimal('0.0')), MaxValueValidator(Decimal('1.0'))]
    )
    sitemap_changefreq = models.CharField(
        max_length=20,
        choices=CHANGEFREQ_CHOICES,
        default='weekly'
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['path']
        verbose_name = "Page SEO Override"
        verbose_name_plural = "Page SEO Overrides"

    def __str__(self):
        return f"{self.label} ({self.path})"

    def clean(self):
        self.path = normalize_path(self.path)

    def save(self, *args, **kwargs):
        self.path = normalize_path(self.path)
        super().save(*args, **kwargs)


class Redirect(models.Model):
    """Managed 301/302 URL redirects evaluated only on 404 responses."""

    STATUS_CHOICES = [
        (301, '301 Permanent Redirect'),
        (302, '302 Temporary Redirect'),
    ]

    old_path = models.CharField(
        max_length=255,
        unique=True,
        db_index=True,
        help_text="Legacy path to redirect from (e.g. '/old-essay/')."
    )
    new_url = models.CharField(
        max_length=500,
        help_text="Destination path or absolute URL (e.g. '/philosophy/new-essay/' or 'https://...')."
    )
    status_code = models.PositiveSmallIntegerField(choices=STATUS_CHOICES, default=301)
    is_active = models.BooleanField(default=True)
    hit_count = models.PositiveIntegerField(default=0, editable=False)
    notes = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['old_path']
        verbose_name = "URL Redirect"
        verbose_name_plural = "URL Redirects"

    def __str__(self):
        return f"{self.old_path} -> {self.new_url} ({self.status_code})"

    def clean(self):
        self.old_path = normalize_path(self.old_path)
        target = (self.new_url or '').strip()
        if not target:
            raise ValidationError({'new_url': 'Destination URL is required.'})
        if target.startswith('/') and normalize_path(target) == self.old_path:
            raise ValidationError({'new_url': 'Redirect loop detected: destination matches source path.'})
        self.new_url = target

    def save(self, *args, **kwargs):
        self.old_path = normalize_path(self.old_path)
        super().save(*args, **kwargs)
