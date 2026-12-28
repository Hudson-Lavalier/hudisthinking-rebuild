import json
from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from philosophy.models import Argument
from .models import SecurityEvent, SecuritySettings


class SecuritySuiteTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.sec = SecuritySettings.get_solo()
        self.sec.max_failed_logins = 3
        self.sec.lockout_window_minutes = 15
        self.sec.save()

        User = get_user_model()
        self.superuser = User.objects.create_superuser('hudtest', 'h@example.com', 'StrongPass123!')
        self.limited_staff = User.objects.create_user('limitedstaff', 'l@example.com', 'StrongPass123!', is_staff=True)
        self.arg = Argument.objects.create(
            title='Security Test Essay',
            slug='security-test-essay',
            content='Testing live editor security.',
        )

    def test_failed_login_logs_and_triggers_429_lockout(self):
        ip = '203.0.113.55'
        for _ in range(3):
            self.client.post(
                '/admin/login/',
                {'username': 'admin', 'password': 'wrong', 'next': '/admin/'},
                HTTP_X_FORWARDED_FOR=ip,
            )
        self.assertEqual(SecurityEvent.objects.filter(event_type='failed_login', ip_address=ip).count(), 3)
        # Privileged username 'admin' escalates severity to high
        self.assertEqual(SecurityEvent.objects.filter(event_type='failed_login', severity='high').count(), 3)

        # 4th attempt should be rate-limited (HTTP 429)
        blocked = self.client.post(
            '/admin/login/',
            {'username': 'admin', 'password': 'wrong', 'next': '/admin/'},
            HTTP_X_FORWARDED_FOR=ip,
        )
        self.assertEqual(blocked.status_code, 429)
        self.assertTrue(SecurityEvent.objects.filter(event_type='rate_limited', ip_address=ip).exists())

    def test_scanner_probes_logged_on_404_only(self):
        r = self.client.get('/.env', HTTP_X_FORWARDED_FOR='198.51.100.10')
        self.assertEqual(r.status_code, 404)
        self.assertTrue(SecurityEvent.objects.filter(event_type='scanner_probe', ip_address='198.51.100.10').exists())

        r2 = self.client.get('/wp-login.php', HTTP_X_FORWARDED_FOR='198.51.100.11')
        self.assertEqual(r2.status_code, 404)
        self.assertTrue(SecurityEvent.objects.filter(event_type='scanner_probe', ip_address='198.51.100.11').exists())

        # Normal 404 does NOT trigger scanner_probe noise
        r3 = self.client.get('/totally-normal-missing-page/', HTTP_X_FORWARDED_FOR='198.51.100.12')
        self.assertEqual(r3.status_code, 404)
        self.assertFalse(SecurityEvent.objects.filter(event_type='scanner_probe', ip_address='198.51.100.12').exists())

    def test_live_editor_api_logs_tamper_and_enforces_model_perms(self):
        # Anonymous -> 403 + logged as api_denied
        r_anon = self.client.post(
            '/api/live-editor/save/',
            data=json.dumps({'model': 'philosophy.argument', 'id': self.arg.id, 'fields': {'title': 'Nope'}}),
            content_type='application/json',
            HTTP_X_FORWARDED_FOR='192.0.2.9',
        )
        self.assertEqual(r_anon.status_code, 403)
        self.assertTrue(SecurityEvent.objects.filter(event_type='api_denied', ip_address='192.0.2.9').exists())

        # Staff user without change_argument permission -> 403 + logged
        self.client.force_login(self.limited_staff)
        r_perm = self.client.post(
            '/api/live-editor/save/',
            data=json.dumps({'model': 'philosophy.argument', 'id': self.arg.id, 'fields': {'title': 'Nope'}}),
            content_type='application/json',
        )
        self.assertEqual(r_perm.status_code, 403)

        # Malformed types return 400 (no 500 crash) + logged as api_tamper
        self.client.force_login(self.superuser)
        r_bad = self.client.post(
            '/api/live-editor/save/',
            data=json.dumps({'model': 123, 'id': self.arg.id, 'fields': ['not', 'a', 'dict']}),
            content_type='application/json',
        )
        self.assertEqual(r_bad.status_code, 400)
        self.assertTrue(SecurityEvent.objects.filter(event_type='api_tamper').exists())

        # Disallowed field -> 400 + logged as api_tamper
        r_field = self.client.post(
            '/api/live-editor/save/',
            data=json.dumps({'model': 'philosophy.argument', 'id': self.arg.id, 'fields': {'slug': 'hacked'}}),
            content_type='application/json',
        )
        self.assertEqual(r_field.status_code, 400)

        # Valid save by superuser -> 200 + logged as admin_save
        r_ok = self.client.post(
            '/api/live-editor/save/',
            data=json.dumps({'model': 'philosophy.argument', 'id': self.arg.id, 'fields': {'title': 'Clean Update'}}),
            content_type='application/json',
        )
        self.assertEqual(r_ok.status_code, 200)
        self.assertTrue(SecurityEvent.objects.filter(event_type='admin_save').exists())

    def test_security_dashboard_staff_only_and_actions(self):
        anon = self.client.get('/admin/security-dashboard/')
        self.assertEqual(anon.status_code, 302)

        SecurityEvent.objects.create(
            event_type='scanner_probe',
            severity='high',
            ip_address='198.51.100.77',
            summary='Test probe event',
        )
        self.client.force_login(self.superuser)
        dash = self.client.get('/admin/security-dashboard/')
        self.assertEqual(dash.status_code, 200)
        self.assertContains(dash, 'Security &amp; Weird Activity Log')
        self.assertContains(dash, 'Test probe event')

        # Resolve all action
        self.client.post('/admin/security-dashboard/', {'action': 'resolve_all'})
        self.assertEqual(SecurityEvent.objects.filter(is_resolved=False, severity='high').count(), 0)

    def test_defensive_headers_present(self):
        res = self.client.get('/')
        self.assertEqual(res.headers.get('X-Frame-Options'), 'SAMEORIGIN')
        self.assertEqual(res.headers.get('X-Content-Type-Options'), 'nosniff')
        self.assertIn('geolocation=()', res.headers.get('Permissions-Policy', ''))
