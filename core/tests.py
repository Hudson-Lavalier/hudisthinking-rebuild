from django.test import TestCase, Client
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from .models import SiteConfiguration, DBTemplate, NavigationItem, CustomPage, AboutPage, MediaItem

class MetaEditabilityTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_default_template_renders_from_filesystem(self):
        response = self.client.get(reverse('core:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "HudIsThinking")

    def test_dbtemplate_overrides_filesystem(self):
        # Create an override for home.html in DB
        DBTemplate.objects.create(
            name="home.html",
            content="{% extends 'base.html' %}{% block content %}<h1>CUSTOM DB HOMEPAGE OVERRIDE</h1>{% endblock %}",
            is_active=True
        )
        response = self.client.get(reverse('core:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "CUSTOM DB HOMEPAGE OVERRIDE")

    def test_dbtemplate_deactivation_falls_back_to_filesystem(self):
        dbt = DBTemplate.objects.create(
            name="home.html",
            content="{% extends 'base.html' %}{% block content %}<h1>CUSTOM DB HOMEPAGE OVERRIDE</h1>{% endblock %}",
            is_active=False
        )
        response = self.client.get(reverse('core:home'))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "CUSTOM DB HOMEPAGE OVERRIDE")
        self.assertContains(response, "Philosophy &amp; Arguments")

    def test_site_configuration_custom_css_injection(self):
        config = SiteConfiguration.get_solo()
        config.custom_css = "body { letter-spacing: 0.15em; }"
        config.save()

        response = self.client.get(reverse('core:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "letter-spacing: 0.15em;")

    def test_navigation_items_render_in_header(self):
        NavigationItem.objects.create(
            label="Manifesto",
            url="/page/manifesto/",
            location="header",
            order=10,
            is_active=True
        )
        response = self.client.get(reverse('core:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Manifesto")

    def test_custom_page_rendering(self):
        dummy_img = SimpleUploadedFile("cover.jpg", b"\xff\xd8\xff\xe0dummyjpgcontent", content_type="image/jpeg")
        CustomPage.objects.create(
            title="Axioms of Thought",
            slug="axioms-of-thought",
            content="## Principle 1\nTruth is foundational.",
            featured_image=dummy_img,
            show_featured_image=True,
            is_published=True
        )
        # Legacy /page/<slug>/ URL 301-redirects to canonical /<slug>/
        legacy_response = self.client.get(reverse('core:custom_page', kwargs={'slug': 'axioms-of-thought'}))
        self.assertEqual(legacy_response.status_code, 301)
        response = self.client.get(reverse('core:custom_page_direct', kwargs={'slug': 'axioms-of-thought'}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Axioms of Thought")
        self.assertContains(response, "Truth is foundational.")
        self.assertContains(response, "featured-media-img")

    def test_media_item_model_and_embeds(self):
        dummy_media = SimpleUploadedFile("diagram.png", b"\x89PNGdummycontent", content_type="image/png")
        item = MediaItem.objects.create(
            title="Cosmological Lattice",
            file=dummy_media,
            media_type="image",
            description="Diagram of cosmic manifold."
        )
        self.assertIn("Cosmological Lattice", str(item))
        self.assertIn("![Cosmological Lattice]", item.markdown_embed)
        self.assertNotEqual(item.file_size_display, "0 B")

    def test_homepage_obsidian_graph_payload(self):
        import json, re
        from philosophy.models import Argument, PhilosophyCategory, PhilosophyTag
        from projects.models import Project

        cat = PhilosophyCategory.objects.create(name="Metaphysics", slug="metaphysics")
        tag = PhilosophyTag.objects.create(name="Free Will", slug="free-will")
        arg = Argument.objects.create(
            title="Published Web Essay",
            slug="published-web-essay",
            category=cat,
            thesis="Testing graph connections.",
            content="Body text for essay.",
            is_published=True,
        )
        arg.tags.add(tag)
        Argument.objects.create(title="Hidden Draft Node", slug="hidden-draft-node", content="Secret", is_published=False)
        Project.objects.create(title="Web Project", slug="web-project", tagline="Tag", description="Desc", is_published=True)

        resp = self.client.get(reverse('core:home'))
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode('utf-8')
        m = re.search(r'<script id="hit-graph-data" type="application/json">(.*?)</script>', html, re.DOTALL)
        self.assertIsNotNone(m)
        payload = json.loads(m.group(1))
        node_ids = {n['id'] for n in payload['nodes']}
        self.assertIn('root', node_ids)
        self.assertIn('hub:philosophy', node_ids)
        self.assertIn('hub:projects', node_ids)
        self.assertIn('hub:connect', node_ids)
        self.assertIn('arg:published-web-essay', node_ids)
        self.assertIn('tag:free-will', node_ids)
        self.assertIn('pcat:metaphysics', node_ids)
        self.assertIn('proj:web-project', node_ids)
        self.assertNotIn('arg:hidden-draft-node', node_ids)
        # Semantic fallback link stays in HTML for SEO
        self.assertContains(resp, '/philosophy/published-web-essay/')
        # Accessibility & PageSpeed guards
        self.assertContains(resp, 'id="hit-node-popover" class="hit-node-popover" aria-hidden="true" inert')
        self.assertContains(resp, 'width="38" height="38"')
        self.assertContains(resp, 'static/images/logo-nav.png')
        self.assertContains(resp, '/static/images/logo.png')

    def test_about_page_seed_and_preserves_custom_edits(self):
        from core.models import AboutPage
        import seed_about

        seed_about.seed_about()
        resp = self.client.get(reverse('core:about'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Hudson Amaral')
        self.assertContains(resp, 'Alan Gewirth')
        self.assertContains(resp, 'Christine Korsgaard')
        self.assertContains(resp, 'support@hudisthinking.com')
        self.assertNotContains(resp, '[Content placeholder')

        # Custom edits in Django Admin should not be overwritten by re-seeding
        about_obj = AboutPage.get_solo()
        about_obj.content = 'Custom admin override content.'
        about_obj.save()
        seed_about.seed_about()
        about_obj.refresh_from_db()
        self.assertEqual(about_obj.content, 'Custom admin override content.')

