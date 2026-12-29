from django.test import TestCase, Client
from django.urls import reverse
from .models import Argument, PhilosophyCategory, PhilosophyTag

class PhilosophyTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.category = PhilosophyCategory.objects.create(
            name="Metaphysics",
            slug="metaphysics"
        )
        self.tag_ethics = PhilosophyTag.objects.create(
            name="Ethics",
            slug="ethics"
        )
        self.tag_freewill = PhilosophyTag.objects.create(
            name="Free Will",
            slug="free-will"
        )
        self.argument = Argument.objects.create(
            title="On the Bounds of Computational Perception",
            slug="on-the-bounds-of-computational-perception",
            category=self.category,
            thesis="Perception requires an observer bound by thermodynamic constraints.",
            content="## Premise 1\nAny system that perceives must expend energy.\n\n## Conclusion\nUnbounded awareness is non-physical."
        )
        self.argument.tags.add(self.tag_ethics, self.tag_freewill)

    def test_argument_str(self):
        self.assertIn("On the Bounds of Computational Perception", str(self.argument))

    def test_list_view_and_filtering(self):
        response = self.client.get(reverse('philosophy:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "On the Bounds of Computational Perception")
        self.assertContains(response, "Metaphysics")

        filtered_res = self.client.get(reverse('philosophy:list') + '?category=metaphysics')
        self.assertEqual(filtered_res.status_code, 200)
        self.assertContains(filtered_res, "On the Bounds of Computational Perception")

    def test_tag_filtering(self):
        res = self.client.get(reverse('philosophy:list') + '?tag=ethics')
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "On the Bounds of Computational Perception")
        self.assertContains(res, "Ethics")

    def test_search_filtering(self):
        # Search by word in thesis
        res = self.client.get(reverse('philosophy:list') + '?q=thermodynamic')
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "On the Bounds of Computational Perception")

        # Search by tag name
        res_tag = self.client.get(reverse('philosophy:list') + '?q=Free+Will')
        self.assertEqual(res_tag.status_code, 200)
        self.assertContains(res_tag, "On the Bounds of Computational Perception")

        # Negative search
        res_none = self.client.get(reverse('philosophy:list') + '?q=nonexistentkeyword')
        self.assertEqual(res_none.status_code, 200)
        self.assertNotContains(res_none, "On the Bounds of Computational Perception")

    def test_detail_view(self):
        # Update argument with justifications and references
        self.argument.justifications = "### Warrant for Premise 1\nThermodynamic entropy necessitates finite computational erasure."
        self.argument.references = "- Landauer, R. (1961). Irreversibility and heat generation in the computing process.\n- Bennett, C. H. (1982)."
        self.argument.save()

        response = self.client.get(reverse('philosophy:detail', kwargs={'slug': self.argument.slug}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Perception requires an observer")
        self.assertContains(response, "schema.org")
        self.assertContains(response, "Premise 1")
        self.assertContains(response, "Ethics")
        # Check accordions & citations
        self.assertContains(response, "Justifications / Elaborations")
        self.assertContains(response, "Thermodynamic entropy necessitates")
        self.assertContains(response, "References")
        self.assertContains(response, "Landauer, R.")
        self.assertContains(response, "Citation Format")
        self.assertContains(response, "cite-apa")
        self.assertContains(response, "cite-mla")
        self.assertIn("HudIsThinking LLC", self.argument.get_apa_citation)
        self.assertIn("On the Bounds of Computational Perception", self.argument.get_mla_citation)

    def test_classical_comparison_callouts_render(self):
        cases = [
            ('architectural-establishism-a-take-on-predeterminism', 'Pereboom'),
            ('the-argument-from-spiritual-non-convergence', 'Invisible Gardener'),
            ('why-god-is-ultimately-responsible-for-sins-occurrence', 'Mackie'),
        ]
        for slug, expected in cases:
            arg = Argument.objects.create(
                title=slug,
                slug=slug,
                category=self.category,
                thesis='Test thesis.',
                content='Test body.',
            )
            res = self.client.get(reverse('philosophy:detail', kwargs={'slug': arg.slug}))
            self.assertEqual(res.status_code, 200)
            body = res.content.decode('utf-8')
            self.assertIn(expected, body)
            self.assertIn('Related Classical Arguments', body)
            self.assertLess(body.index('Test body.'), body.index('Related Classical Arguments'))
            if slug == 'architectural-establishism-a-take-on-predeterminism':
                self.assertIn('Note on architectural determinism:', body)
                self.assertLess(body.index('Note on architectural determinism:'), body.index('Test body.'))
            self.assertIn('CC BY-ND 4.0', body)

    def test_sanitize_content_preserves_license_footer(self):
        import json, re
        with open('extracted_verbatim_articles.json', 'r', encoding='utf-8') as f:
            raw = json.load(f)
        for slug in (
            'the-argument-from-spiritual-non-convergence',
            'why-god-is-ultimately-responsible-for-sins-occurrence',
            'architectural-establishism-a-take-on-predeterminism',
        ):
            c = raw[slug]['content']
            last_details = list(re.finditer(r'</details>', c, re.IGNORECASE))
            self.assertTrue(last_details)
            tail = c[last_details[-1].end():]
            license_match = re.search(
                r'(<p\b[^>]*>(?:(?!</p>).)*(?:licensed\s+under|CC\s+BY-ND|creativecommons\.org).*?</p>)\s*$',
                tail,
                flags=re.IGNORECASE | re.DOTALL,
            )
            self.assertIsNotNone(license_match, f'Missing license footer match for {slug}')
            self.assertIn('CC BY-ND 4.0', license_match.group(1))

    def test_divine_hiddenness_essay_seeds_and_renders(self):
        import seed_essays
        seed_essays.seed_essays()
        arg = Argument.objects.get(slug='divine-hiddenness-why-is-everything-spiritual-hidden')
        self.assertEqual(arg.category.slug, 'essays')
        self.assertEqual(arg.category.name, 'Essays')
        self.assertTrue(arg.is_published)
        self.assertFalse(arg.noindex)
        res = self.client.get(reverse('philosophy:detail', kwargs={'slug': arg.slug}), HTTP_HOST='hudisthinking.com')
        self.assertEqual(res.status_code, 200)
        body = res.content.decode('utf-8')
        self.assertIn('Schellenberg', body)
        self.assertIn('Swinburne', body)
        self.assertIn('straw deity', body)
        self.assertIn('the-argument-from-spiritual-non-convergence', body)
        self.assertIn('Note on Quoted First-Person Passages', body)
        self.assertIn('CC BY-ND 4.0', body)
        self.assertIn('/static/images/philosophy/divine-hiddenness-why-is-everything-spiritual-hidden.jpg', body)
        self.assertIn('og:image" content="https://hudisthinking.com/static/images/philosophy/divine-hiddenness-why-is-everything-spiritual-hidden.jpg"', body)
        self.assertNotIn('noindex', body.lower())
        self.assertNotIn('While Hudson', body)
        self.assertNotIn('Hudson argues', body)

        sitemap_res = self.client.get('/sitemap.xml', HTTP_HOST='hudisthinking.com')
        self.assertEqual(sitemap_res.status_code, 200)
        self.assertContains(sitemap_res, f'/philosophy/{arg.slug}/')

        feed_res = self.client.get('/philosophy/feed/', HTTP_HOST='hudisthinking.com')
        self.assertEqual(feed_res.status_code, 200)
        self.assertContains(feed_res, f'/philosophy/{arg.slug}/')




