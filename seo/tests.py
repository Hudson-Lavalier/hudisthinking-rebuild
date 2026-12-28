import xml.etree.ElementTree as ET
from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from core.models import CustomPage
from philosophy.models import Argument, PhilosophyCategory
from projects.models import Project, ProjectCategory
from .audit import audit_argument, run_seo_audit
from .models import PageSEOOverride, Redirect, SEOSettings


class SEOSuiteTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.seo = SEOSettings.get_solo()
        self.seo.canonical_base_url = 'https://hudisthinking.com'
        self.seo.google_site_verification = 'gsc-test-token'
        self.seo.bing_site_verification = 'bing-test-token'
        self.seo.ga4_measurement_id = 'G-TEST123456'
        self.seo.plausible_domain = 'hudisthinking.com'
        self.seo.save()

        self.pcat = PhilosophyCategory.objects.create(name='Arguments', slug='arguments')
        self.arg = Argument.objects.create(
            title='On Epistemic Non-Convergence',
            slug='epistemic-non-convergence',
            category=self.pcat,
            thesis='Conflicting private experiences cannot jointly justify exclusive truth claims.',
            content=('Epistemic non-convergence poses a challenge. ' * 60),
            focus_keyword='non-convergence',
            meta_description='A formal essay on epistemic non-convergence, conflicting claims, and rational justification in philosophy.',
            meta_keywords='epistemology, philosophy',
            is_published=True,
        )
        self.draft_arg = Argument.objects.create(
            title='Hidden Draft Essay',
            slug='hidden-draft-essay',
            content='Draft body text.',
            is_published=False,
        )
        self.noindex_arg = Argument.objects.create(
            title='Unlisted Noindex Essay',
            slug='unlisted-noindex-essay',
            content='Unlisted body text.',
            is_published=True,
            noindex=True,
        )

        self.proj_cat = ProjectCategory.objects.create(name='Tools', slug='tools')
        self.project = Project.objects.create(
            title='Belief Board',
            slug='belief-board',
            project_type=self.proj_cat,
            tagline='Visual argument mapping workspace.',
            description='Build structured graphs of premises and counter-arguments. ' * 20,
            download_url='https://example.com/belief-board.zip',
            focus_keyword='argument mapping',
            is_published=True,
        )

        self.custom_page = CustomPage.objects.create(
            title='Privacy Policy',
            slug='privacy-policy',
            content='We respect your privacy. ' * 20,
            meta_description='Official Privacy Policy for HudIsThinking LLC.',
            is_published=True,
        )

        PageSEOOverride.objects.create(
            path='/',
            label='Homepage',
            seo_title='HudIsThinking | Home',
            meta_description='Formal philosophy, dialectical tools, and indie software.',
            focus_keyword='HudIsThinking',
        )

        User = get_user_model()
        self.staff = User.objects.create_superuser('stafftest', 's@example.com', 'strongpass123!')

    def test_robots_txt_production(self):
        resp = self.client.get('/robots.txt', HTTP_HOST='hudisthinking.com')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp['Content-Type'], 'text/plain; charset=utf-8')
        self.assertContains(resp, 'Disallow: /admin/')
        self.assertContains(resp, 'Sitemap: https://hudisthinking.com/sitemap.xml')
        self.assertNotIn('X-Robots-Tag', resp)

    @override_settings(ALLOWED_HOSTS=['*'])
    def test_robots_txt_and_header_block_run_app(self):
        resp = self.client.get('/robots.txt', HTTP_HOST='hudisthinking-repo-abc.a.run.app')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.content.decode().strip(), 'User-agent: *\nDisallow: /')
        self.assertEqual(resp['X-Robots-Tag'], 'noindex, nofollow')

        home = self.client.get('/', HTTP_HOST='hudisthinking-repo-abc.a.run.app')
        self.assertEqual(home['X-Robots-Tag'], 'noindex, nofollow')
        self.assertContains(home, '<meta name="robots" content="noindex, nofollow">')
        self.assertContains(home, '<link rel="canonical" href="https://hudisthinking.com/">')
        self.assertNotContains(home, 'googletagmanager.com')

    @override_settings(DEBUG=False, TESTING=False, ALLOWED_HOSTS=['*'], SECURE_SSL_REDIRECT=False)
    def test_www_redirects_301_to_apex(self):
        resp = self.client.get('/philosophy/?ref=test', HTTP_HOST='www.hudisthinking.com')
        self.assertEqual(resp.status_code, 301)
        self.assertEqual(resp['Location'], 'https://hudisthinking.com/philosophy/?ref=test')

    def test_sitemap_xml_validity_and_filtering(self):
        resp = self.client.get('/sitemap.xml', HTTP_HOST='hudisthinking.com')
        self.assertEqual(resp.status_code, 200)
        body = resp.content.decode('utf-8')
        ET.fromstring(body)  # Valid XML
        self.assertIn('https://hudisthinking.com/philosophy/epistemic-non-convergence/', body)
        self.assertIn('https://hudisthinking.com/projects/belief-board/', body)
        self.assertIn('https://hudisthinking.com/privacy-policy/', body)
        self.assertNotIn('hidden-draft-essay', body)
        self.assertNotIn('unlisted-noindex-essay', body)
        self.assertNotIn('/page/privacy-policy/', body)

    def test_rss_feeds_valid(self):
        for feed_url, expected in [
            ('/philosophy/feed/', 'On Epistemic Non-Convergence'),
            ('/projects/feed/', 'Belief Board'),
        ]:
            resp = self.client.get(feed_url, HTTP_HOST='hudisthinking.com')
            self.assertEqual(resp.status_code, 200)
            body = resp.content.decode('utf-8')
            root = ET.fromstring(body)
            self.assertEqual(root.tag, 'rss')
            self.assertIn(expected, body)
            self.assertNotIn('Hidden Draft Essay', body)

    def test_head_tags_verification_analytics_and_keywords_toggle(self):
        resp = self.client.get(self.arg.get_absolute_url(), HTTP_HOST='hudisthinking.com')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, '<meta name="google-site-verification" content="gsc-test-token">')
        self.assertContains(resp, '<meta name="msvalidate.01" content="bing-test-token">')
        self.assertContains(resp, 'G-TEST123456')
        self.assertContains(resp, 'plausible.io/js/script.js')
        self.assertContains(resp, 'twitter:card" content="summary_large_image"')
        self.assertContains(resp, 'og-default.png')
        self.assertContains(resp, '"BreadcrumbList"')
        self.assertContains(resp, '"@type": "Article"')
        self.assertNotContains(resp, '<meta name="keywords"')

        # Setting GTM ID takes precedence immediately after <head> (no duplicate Google tags)
        self.seo.gtm_id = 'GTM-MDVDS9VP'
        self.seo.save()
        gtm_resp = self.client.get(self.arg.get_absolute_url(), HTTP_HOST='hudisthinking.com')
        html = gtm_resp.content.decode('utf-8')
        head_pos = html.index('<head>')
        gtm_pos = html.index('https://www.googletagmanager.com/gtm.js?id=GTM-MDVDS9VP')
        self.assertGreater(gtm_pos, head_pos)
        self.assertLess(gtm_pos - head_pos, 150)
        self.assertNotIn('G-TEST123456', html)

        # Enable meta keywords toggle
        self.seo.emit_meta_keywords = True
        self.seo.save()
        resp2 = self.client.get(self.arg.get_absolute_url(), HTTP_HOST='hudisthinking.com')
        self.assertContains(resp2, '<meta name="keywords" content="epistemology, philosophy">')

    def test_filtered_list_pages_are_noindex_with_clean_canonical(self):
        r1 = self.client.get('/philosophy/?q=epistemic', HTTP_HOST='hudisthinking.com')
        self.assertContains(r1, '<meta name="robots" content="noindex, follow">')
        self.assertContains(r1, '<link rel="canonical" href="https://hudisthinking.com/philosophy/">')

        r2 = self.client.get('/projects/?type=tools', HTTP_HOST='hudisthinking.com')
        self.assertContains(r2, '<meta name="robots" content="noindex, follow">')
        self.assertContains(r2, '<link rel="canonical" href="https://hudisthinking.com/projects/">')

    def test_page_slug_redirects_301_to_direct_slug(self):
        resp = self.client.get('/page/privacy-policy/', HTTP_HOST='hudisthinking.com')
        self.assertEqual(resp.status_code, 301)
        self.assertTrue(resp['Location'].endswith('/privacy-policy/'))

    def test_managed_redirect_runs_on_404_and_increments_hit_count(self):
        red = Redirect.objects.create(old_path='/old-essay/', new_url='/philosophy/epistemic-non-convergence/', status_code=301)
        resp = self.client.get('/old-essay/', HTTP_HOST='hudisthinking.com')
        self.assertEqual(resp.status_code, 301)
        self.assertEqual(resp['Location'], '/philosophy/epistemic-non-convergence/')
        red.refresh_from_db()
        self.assertEqual(red.hit_count, 1)

    def test_edit_in_admin_hidden_from_anonymous_visitors(self):
        for url in [self.arg.get_absolute_url(), self.project.get_absolute_url(), self.custom_page.get_absolute_url()]:
            anon = self.client.get(url, HTTP_HOST='hudisthinking.com')
            self.assertNotContains(anon, '[Edit in Admin]')

        self.client.force_login(self.staff)
        staff_resp = self.client.get(self.arg.get_absolute_url(), HTTP_HOST='hudisthinking.com')
        self.assertContains(staff_resp, '[Edit in Admin]')

    def test_seo_dashboard_requires_staff(self):
        anon = self.client.get('/admin/seo-dashboard/', HTTP_HOST='hudisthinking.com')
        self.assertEqual(anon.status_code, 302)
        self.client.force_login(self.staff)
        staff_resp = self.client.get('/admin/seo-dashboard/', HTTP_HOST='hudisthinking.com')
        self.assertEqual(staff_resp.status_code, 200)
        self.assertContains(staff_resp, 'SEO &amp; Indexing Dashboard')
        self.assertContains(staff_resp, 'On Epistemic Non-Convergence')

    def test_audit_scoring(self):
        good = audit_argument(self.arg)
        self.assertGreaterEqual(good['score'], 75)
        poor = run_seo_audit(title='', description='', body='', slug='', focus_keyword='', has_image=False, is_published=True, noindex=False)
        self.assertLess(poor['score'], 30)

    def test_software_ld_includes_external_download_url(self):
        resp = self.client.get(self.project.get_absolute_url(), HTTP_HOST='hudisthinking.com')
        self.assertContains(resp, '"downloadUrl": "https://example.com/belief-board.zip"')

    def test_connect_page_seo_schema_and_ctas(self):
        resp = self.client.get('/connect/', HTTP_HOST='hudisthinking.com')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'https://connect.hudisthinking.com/register')
        self.assertContains(resp, 'Join Today')
        self.assertContains(resp, '"@type": "WebApplication"')
        self.assertContains(resp, '"@type": "FAQPage"')
        self.assertContains(resp, '16 core fields of philosophy')
