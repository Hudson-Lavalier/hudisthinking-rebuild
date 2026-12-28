from django.contrib import admin
from django.utils.html import format_html, format_html_join
from .audit import (
    audit_argument,
    audit_custom_page,
    audit_page_override,
    audit_project,
)
from .models import PageSEOOverride, Redirect, SEOSettings


def _score_badge_html(score: int, grade: str):
    color_map = {
        'good': '#00e676',
        'warn': '#ffb300',
        'poor': '#ff5252',
    }
    color = color_map.get(grade, '#a3a3a3')
    return format_html(
        '<span style="display:inline-block;padding:2px 7px;border:1px solid {0};color:{0};'
        'font-family:monospace;font-size:11px;font-weight:700;">{1}/100</span>',
        color,
        score,
    )


def _audit_panel_html(audit: dict, preview_title: str, preview_url: str, preview_desc: str):
    color_map = {
        'pass': '#00e676',
        'warn': '#ffb300',
        'fail': '#ff5252',
    }
    badge_map = {
        'pass': '[PASS]',
        'warn': '[WARN]',
        'fail': '[FAIL]',
    }
    rows = format_html_join(
        '',
        '<li style="margin:4px 0;font-family:monospace;font-size:12px;">'
        '<span style="color:{0};font-weight:700;">{1}</span> '
        '<strong style="color:#fff;">{2}:</strong> '
        '<span style="color:#bbb;">{3}</span></li>',
        (
            (color_map[c['status']], badge_map[c['status']], c['label'], c['detail'])
            for c in audit['checks']
        ),
    )

    return format_html(
        '<div style="background:#0a0a0a;border:1px solid #2b2b2b;padding:14px;max-width:760px;">'
        '<div style="margin-bottom:12px;padding-bottom:10px;border-bottom:1px solid #222;">'
        '<div style="font-family:monospace;font-size:11px;color:#777;text-transform:uppercase;margin-bottom:4px;">SERP Snippet Preview</div>'
        '<div style="font-family:Arial,sans-serif;font-size:12px;color:#9aa0a6;margin-bottom:2px;">{0}</div>'
        '<div style="font-family:Arial,sans-serif;font-size:18px;color:#8ab4f8;margin-bottom:3px;line-height:1.3;">{1}</div>'
        '<div style="font-family:Arial,sans-serif;font-size:13px;color:#bdc1c6;line-height:1.45;">{2}</div>'
        '</div>'
        '<div style="display:flex;align-items:center;gap:10px;margin-bottom:8px;">'
        '<span style="font-family:monospace;font-size:12px;color:#888;text-transform:uppercase;">SEO Audit Score:</span>'
        '{3}'
        '<span style="font-family:monospace;font-size:11px;color:#666;">({4} words)</span>'
        '</div>'
        '<ul style="list-style:none;margin:0;padding:0;">{5}</ul>'
        '</div>',
        preview_url,
        preview_title or '(Untitled)',
        preview_desc or 'Add a meta description to control your search snippet.',
        _score_badge_html(audit['score'], audit['grade']),
        audit['word_count'],
        rows,
    )


class SEOAdminMixin:
    """Reusable mixin giving content ModelAdmins a live SEO score badge, SERP preview, and audit panel."""

    seo_audit_func = None  # Override per ModelAdmin

    SEO_FIELDSET = (
        'SEO, Keywords & Crawling', {
            'classes': ('collapse',),
            'fields': (
                'seo_audit_panel',
                'seo_title',
                'focus_keyword',
                'meta_description',
                'meta_keywords',
                'og_image',
                'canonical_override',
                'noindex',
                'include_in_sitemap',
                'sitemap_priority',
                'sitemap_changefreq',
            ),
            'description': (
                'Save changes to refresh the live SEO score & SERP preview. '
                'Focus keyword drives the audit checklist; meta keywords are only emitted to HTML if enabled in Global SEO Settings.'
            ),
        },
    )

    def get_readonly_fields(self, request, obj=None):
        ro = list(super().get_readonly_fields(request, obj))
        if 'seo_audit_panel' not in ro:
            ro.append('seo_audit_panel')
        return ro

    def _run_audit(self, obj):
        if obj and obj.pk and self.seo_audit_func:
            return self.seo_audit_func(obj)
        return None

    def seo_score_badge(self, obj):
        audit = self._run_audit(obj)
        if not audit:
            return '-'
        return _score_badge_html(audit['score'], audit['grade'])
    seo_score_badge.short_description = 'SEO'

    def seo_audit_panel(self, obj):
        audit = self._run_audit(obj)
        if not audit:
            return format_html('<span style="color:#888;font-family:monospace;">Save this entry once to run the live SEO audit.</span>')
        base = SEOSettings.get_solo().clean_base_url
        title = getattr(obj, 'seo_title', '') or getattr(obj, 'title', '') or getattr(obj, 'label', '')
        desc = getattr(obj, 'meta_description', '') or getattr(obj, 'thesis', '') or getattr(obj, 'tagline', '')
        path = obj.get_absolute_url() if hasattr(obj, 'get_absolute_url') else getattr(obj, 'path', '/')
        return _audit_panel_html(audit, title, f"{base}{path}", desc)
    seo_audit_panel.short_description = 'Live Audit & SERP Preview'


@admin.register(SEOSettings)
class SEOSettingsAdmin(admin.ModelAdmin):
    readonly_fields = ('quick_links_panel', 'updated_at')
    fieldsets = (
        ('Dashboard & Live Endpoints', {
            'fields': ('quick_links_panel',),
        }),
        ('Canonical Host & Defaults', {
            'fields': ('canonical_base_url', 'title_suffix', 'default_meta_description', 'default_og_image', 'twitter_handle'),
        }),
        ('Search Engine Verification', {
            'fields': ('google_site_verification', 'bing_site_verification'),
            'description': 'Paste only the content="..." token from Google Search Console or Bing Webmaster Tools.',
        }),
        ('Analytics Integrations (Swup-Aware)', {
            'fields': ('gtm_id', 'ga4_measurement_id', 'plausible_domain', 'plausible_script_url', 'umami_website_id', 'umami_script_url'),
            'description': 'Configured IDs automatically track both full SSR loads and Swup client-side transitions. If GTM ID is set, standalone GA4 is skipped to avoid duplicate Google tags.',
        }),
        ('Organization Identity (JSON-LD sameAs)', {
            'fields': ('same_as_links',),
        }),
        ('Crawling, Sitemap & Robots Controls', {
            'fields': (
                'redirect_www_to_apex',
                'block_run_app_indexing',
                'emit_meta_keywords',
                'enable_sitemap',
                'enable_rss',
                'custom_robots_txt',
            ),
        }),
        ('Metadata', {
            'fields': ('updated_at',),
        }),
    )

    def quick_links_panel(self, obj):
        return format_html(
            '<div style="display:flex;flex-wrap:wrap;gap:10px;font-family:monospace;font-size:12px;">'
            '<a href="/admin/seo-dashboard/" style="padding:6px 10px;border:1px solid #fff;color:#fff;text-decoration:none;">[OPEN SEO DASHBOARD &rarr;]</a>'
            '<a href="/sitemap.xml" target="_blank" style="padding:6px 10px;border:1px solid #555;color:#ccc;text-decoration:none;">[/sitemap.xml]</a>'
            '<a href="/robots.txt" target="_blank" style="padding:6px 10px;border:1px solid #555;color:#ccc;text-decoration:none;">[/robots.txt]</a>'
            '<a href="/philosophy/feed/" target="_blank" style="padding:6px 10px;border:1px solid #555;color:#ccc;text-decoration:none;">[/philosophy/feed/]</a>'
            '<a href="/projects/feed/" target="_blank" style="padding:6px 10px;border:1px solid #555;color:#ccc;text-decoration:none;">[/projects/feed/]</a>'
            '</div>'
        )
    quick_links_panel.short_description = 'Tools & Endpoints'

    def has_add_permission(self, request):
        if self.model.objects.exists():
            return False
        return super().has_add_permission(request)

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(PageSEOOverride)
class PageSEOOverrideAdmin(admin.ModelAdmin):
    list_display = ('label', 'path', 'focus_keyword', 'seo_score_badge', 'robots_directives', 'include_in_sitemap', 'updated_at')
    list_filter = ('robots_directives', 'include_in_sitemap')
    search_fields = ('label', 'path', 'seo_title', 'meta_description', 'focus_keyword')
    readonly_fields = ('seo_audit_panel', 'updated_at')
    fieldsets = (
        ('Target Route', {
            'fields': ('label', 'path'),
        }),
        ('Live Audit & SERP Preview', {
            'fields': ('seo_audit_panel',),
        }),
        ('Metadata & Keywords', {
            'fields': ('seo_title', 'focus_keyword', 'meta_description', 'meta_keywords', 'og_image'),
        }),
        ('Crawling & Sitemap', {
            'fields': ('canonical_override', 'robots_directives', 'include_in_sitemap', 'sitemap_priority', 'sitemap_changefreq', 'updated_at'),
        }),
    )

    def seo_score_badge(self, obj):
        audit = audit_page_override(obj)
        return _score_badge_html(audit['score'], audit['grade'])
    seo_score_badge.short_description = 'SEO'

    def seo_audit_panel(self, obj):
        if not obj or not obj.pk:
            return format_html('<span style="color:#888;font-family:monospace;">Save once to generate preview and audit.</span>')
        base = SEOSettings.get_solo().clean_base_url
        audit = audit_page_override(obj)
        return _audit_panel_html(audit, obj.seo_title or obj.label, f"{base}{obj.path}", obj.meta_description)
    seo_audit_panel.short_description = 'Audit Breakdown'


@admin.register(Redirect)
class RedirectAdmin(admin.ModelAdmin):
    list_display = ('old_path', 'new_url', 'status_code', 'is_active', 'hit_count', 'updated_at')
    list_editable = ('status_code', 'is_active')
    list_filter = ('status_code', 'is_active')
    search_fields = ('old_path', 'new_url', 'notes')
    readonly_fields = ('hit_count', 'created_at', 'updated_at')
