from django.test import TestCase, Client
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from .models import Project, ProjectCategory

class ProjectsTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.category = ProjectCategory.objects.create(
            name="Standalone Executables",
            slug="standalone-executables"
        )
        dummy_file = SimpleUploadedFile("demo_game.zip", b"PK\x03\x04dummycontent")
        self.project = Project.objects.create(
            title="Void Protocol",
            slug="void-protocol",
            project_type=self.category,
            tagline="An experimental atmospheric game prototype.",
            description="Controls: WASD to move. Space to interact.",
            version="0.1.0",
            platform="Windows x64",
            download_file=dummy_file
        )

    def test_project_str(self):
        self.assertIn("Void Protocol", str(self.project))

    def test_list_view_and_filtering(self):
        response = self.client.get(reverse('projects:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Void Protocol")
        self.assertContains(response, "Standalone Executables")

        filtered_res = self.client.get(reverse('projects:list') + '?type=standalone-executables')
        self.assertEqual(filtered_res.status_code, 200)
        self.assertContains(filtered_res, "Void Protocol")

    def test_project_search(self):
        res = self.client.get(reverse('projects:list') + '?q=Protocol')
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "Void Protocol")

        res_none = self.client.get(reverse('projects:list') + '?q=nonexistentproject')
        self.assertEqual(res_none.status_code, 200)
        self.assertNotContains(res_none, "Void Protocol")

    def test_detail_view(self):
        response = self.client.get(reverse('projects:detail', kwargs={'slug': self.project.slug}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "SoftwareApplication")
        self.assertContains(response, self.project.filename)
        self.assertContains(response, "Download Executable")
        self.assertContains(response, "WASD to move")

    def test_download_button_toggle(self):
        # Disable download button
        self.project.show_download_button = False
        self.project.save()

        # Check detail page
        response = self.client.get(reverse('projects:detail', kwargs={'slug': self.project.slug}))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "top-download-bar")
        self.assertNotContains(response, "Download Executable")

        # Check list page
        list_res = self.client.get(reverse('projects:list'))
        self.assertEqual(list_res.status_code, 200)
        self.assertNotContains(list_res, f"Download ({self.project.file_size_display})")



class ProjectPagesTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.cat = ProjectCategory.objects.create(name='Games', slug='games')
        self.p1 = Project.objects.create(
            title='Argument Board App',
            slug='argument-board-app',
            project_type=self.cat,
            tagline='Cork-board argument mapping workspace.',
            description='Detailed overview. ' * 40,
            is_published=True,
        )
        self.p2 = Project.objects.create(
            title='Terminal Trader',
            slug='terminal-trader-game',
            project_type=self.cat,
            tagline='Offline financial empire simulation.',
            description='Detailed simulation. ' * 40,
            is_published=True,
        )
        self.p3 = Project.objects.create(
            title='Underfoot',
            slug='ant-game',
            project_type=self.cat,
            tagline='Hex-grid ant colony simulation.',
            description='Detailed simulation. ' * 40,
            is_published=True,
        )

    def test_static_cover_image_used_in_page_and_og(self):
        resp = self.client.get(self.p1.get_absolute_url(), HTTP_HOST='hudisthinking.com')
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, '/static/images/projects/argument-board-app.png')
        self.assertContains(resp, 'og:image" content="https://hudisthinking.com/static/images/projects/argument-board-app.png"')

        resp2 = self.client.get(self.p2.get_absolute_url(), HTTP_HOST='hudisthinking.com')
        self.assertContains(resp2, '/static/images/projects/terminal-trader-game.png')

    def test_related_projects_excludes_current(self):
        resp = self.client.get(self.p1.get_absolute_url(), HTTP_HOST='hudisthinking.com')
        self.assertContains(resp, 'Related Projects')
        self.assertContains(resp, '/projects/terminal-trader-game/')
        self.assertContains(resp, '/projects/ant-game/')
        related_part = resp.content.decode('utf-8').split('Related Projects')[1]
        self.assertNotIn('href="/projects/argument-board-app/"', related_part)

    def test_project_access_callout_uses_matching_noun(self):
        game_resp = self.client.get(self.p2.get_absolute_url(), HTTP_HOST='hudisthinking.com')
        self.assertContains(game_resp, 'Want access to this game? Contact me at')
        self.assertContains(game_resp, 'support@hudisthinking.com')
        self.assertContains(game_resp, 'Do not redistribute, share, modify, remix, or use commercially')

        tool_cat = ProjectCategory.objects.create(name='Desktop Tools', slug='desktop-tools')
        tool = Project.objects.create(
            title='Interactive Writer Test',
            slug='interactive-writer-test',
            project_type=tool_cat,
            tagline='Writing app.',
            description='Body text.',
            is_published=True,
        )
        tool_resp = self.client.get(tool.get_absolute_url(), HTTP_HOST='hudisthinking.com')
        self.assertContains(tool_resp, 'Want access to this tool? Contact me at')

        fan = Project.objects.create(
            title='Arch Monochrome Shell',
            slug='arch-monochrome-shell',
            project_type=tool_cat,
            tagline='Fan setup.',
            description='Body text.',
            is_published=True,
        )
        fan_resp = self.client.get(fan.get_absolute_url(), HTTP_HOST='hudisthinking.com')
        self.assertContains(fan_resp, 'Questions, credit updates, or takedown requests?')
        self.assertNotContains(fan_resp, 'Want access to this')
        self.assertNotContains(fan_resp, 'Do not redistribute, share, modify, remix, or use commercially')
