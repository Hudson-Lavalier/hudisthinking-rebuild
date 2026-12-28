from django.contrib.syndication.views import Feed
from django.http import Http404
from django.urls import reverse
from philosophy.models import Argument
from projects.models import Project
from .models import SEOSettings


class PhilosophyFeed(Feed):
    title = "HudIsThinking — Philosophy & Arguments"
    link = "/philosophy/"
    description = "Formal philosophical arguments, essays, and dialectical inquiries by HudIsThinking."

    def __call__(self, request, *args, **kwargs):
        if not SEOSettings.get_solo().enable_rss:
            raise Http404("RSS feeds are disabled.")
        return super().__call__(request, *args, **kwargs)

    def items(self):
        return Argument.objects.filter(is_published=True, noindex=False).order_by('-published_date', '-id')[:20]

    def item_title(self, item):
        return item.title

    def item_description(self, item):
        return item.meta_description or item.thesis or item.title

    def item_link(self, item):
        base = SEOSettings.get_solo().clean_base_url
        return f"{base}{item.get_absolute_url()}"

    def item_pubdate(self, item):
        return item.updated_at

    def item_categories(self, item):
        cats = []
        if item.category:
            cats.append(item.category.name)
        cats.extend(t.name for t in item.tags.all())
        return cats


class ProjectsFeed(Feed):
    title = "HudIsThinking — Projects & Software Releases"
    link = "/projects/"
    description = "Indie games, dialectical tools, and desktop software releases from HudIsThinking."

    def __call__(self, request, *args, **kwargs):
        if not SEOSettings.get_solo().enable_rss:
            raise Http404("RSS feeds are disabled.")
        return super().__call__(request, *args, **kwargs)

    def items(self):
        return Project.objects.filter(is_published=True, noindex=False).order_by('-release_date', '-id')[:20]

    def item_title(self, item):
        return f"{item.title} (v{item.version})"

    def item_description(self, item):
        return item.meta_description or item.tagline or item.title

    def item_link(self, item):
        base = SEOSettings.get_solo().clean_base_url
        return f"{base}{item.get_absolute_url()}"

    def item_pubdate(self, item):
        return item.updated_at

    def item_categories(self, item):
        return [item.project_type.name] if item.project_type else []
