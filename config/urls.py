from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.views.static import serve
from seo.views import robots_txt, seo_dashboard_view
from seo.sitemaps import sitemap_view
from seo.feeds import PhilosophyFeed, ProjectsFeed
from security.views import security_dashboard_view

# Customize Admin portal titles
admin.site.site_header = "HudIsThinking Admin"
admin.site.site_title = "HudIsThinking"
admin.site.index_title = "Archive & Software Management"

urlpatterns = [
    path('admin/seo-dashboard/', seo_dashboard_view, name='seo_dashboard'),
    path('admin/security-dashboard/', security_dashboard_view, name='security_dashboard'),
    path('admin/', admin.site.urls),
    path('robots.txt', robots_txt, name='robots_txt'),
    path('sitemap.xml', sitemap_view, name='sitemap_xml'),
    path('philosophy/feed/', PhilosophyFeed(), name='philosophy_feed'),
    path('projects/feed/', ProjectsFeed(), name='projects_feed'),
    path('philosophy/', include('philosophy.urls')),
    path('projects/', include('projects.urls')),
    path('', include('core.urls')),
    # Serve media files (game downloads, uploads) in both dev and production
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
]
