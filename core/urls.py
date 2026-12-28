from django.urls import path
from django.views.generic import RedirectView
from . import views, api_views

app_name = 'core'

urlpatterns = [
    # In-Situ Live Editor API Endpoints
    path('api/live-editor/save/', api_views.live_save, name='api_live_save'),
    path('api/live-editor/media/', api_views.live_media_list, name='api_live_media'),

    path('', views.home, name='home'),
    path('connect/', views.connect, name='connect'),
    path('about/', views.about, name='about'),
    # Canonicalize /page/<slug>/ -> /<slug>/ (301) to prevent duplicate content URLs
    path(
        'page/<slug:slug>/',
        RedirectView.as_view(pattern_name='core:custom_page_direct', permanent=True),
        name='custom_page',
    ),
    path('<slug:slug>/', views.custom_page, name='custom_page_direct'),
]
