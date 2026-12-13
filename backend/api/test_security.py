"""
Security tests: rate limits on the API, web login lockout, production
settings guard, health check and API documentation.
"""
import os
import subprocess
import sys
from pathlib import Path
from unittest import mock

from django.core.cache import caches
from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework.throttling import ScopedRateThrottle

from api.models import User

BACKEND_DIR = Path(__file__).resolve().parent.parent
LOW_RATES = {'anon': '1000/min', 'user': '1000/min', 'auth': '3/min', 'register': '2/hour', 'token_refresh': '3/min'}


class ApiRateLimitTests(APITestCase):
    def setUp(self):
        caches['shared'].clear()
        User.objects.create_user(username='runner', email='runner@example.com', password='Correct-Horse-42')

    def test_login_is_blocked_after_too_many_attempts(self):
        url = reverse('api:token_obtain_pair')
        with mock.patch.object(ScopedRateThrottle, 'THROTTLE_RATES', LOW_RATES):
            codes = [self.client.post(url, {'email': 'runner@example.com', 'password': 'wrong'}).status_code
                     for _ in range(4)]
        # wrong passwords are rejected (400 from this serializer) but not throttled yet
        self.assertTrue(all(code in (400, 401) for code in codes[:3]), codes)
        self.assertEqual(codes[3], 429)

    def test_rate_limit_also_blocks_the_right_password(self):
        # Once the limit is reached, even a correct password must wait:
        # otherwise the limit would leak whether a guess was right.
        url = reverse('api:token_obtain_pair')
        with mock.patch.object(ScopedRateThrottle, 'THROTTLE_RATES', LOW_RATES):
            for _ in range(3):
                self.client.post(url, {'email': 'runner@example.com', 'password': 'wrong'})
            ok = self.client.post(url, {'email': 'runner@example.com', 'password': 'Correct-Horse-42'})
        self.assertEqual(ok.status_code, 429)
        self.assertIn('Retry-After', ok.headers)

    def test_registration_is_rate_limited(self):
        url = reverse('api:register')
        with mock.patch.object(ScopedRateThrottle, 'THROTTLE_RATES', LOW_RATES):
            codes = [self.client.post(url, {'username': f'new{i}', 'email': f'new{i}@example.com',
                                            'password': 'Another-Strong-Pass-9'}).status_code for i in range(3)]
        self.assertNotEqual(codes[0], 429)
        self.assertEqual(codes[2], 429)

    def test_production_settings_define_every_scope(self):
        from django.conf import settings
        rates = settings.REST_FRAMEWORK['DEFAULT_THROTTLE_RATES']
        for scope in ('anon', 'user', 'auth', 'register', 'token_refresh'):
            self.assertIn(scope, rates)


@override_settings(LOGIN_MAX_FAILURES=3, LOGIN_LOCKOUT_SECONDS=60)
class WebLoginLockoutTests(TestCase):
    def setUp(self):
        caches['shared'].clear()
        self.user = User.objects.create_user(username='walker', email='walker@example.com', password='Correct-Horse-42')
        self.url = reverse('login')

    def _post(self, password):
        return self.client.post(self.url, {'username': 'walker@example.com', 'password': password})

    def test_locks_after_max_failures(self):
        for _ in range(3):
            self.assertEqual(self._post('wrong').status_code, 200)
        locked = self._post('Correct-Horse-42')
        self.assertEqual(locked.status_code, 429)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_success_resets_the_counter(self):
        self._post('wrong')
        self._post('wrong')
        ok = self._post('Correct-Horse-42')
        self.assertEqual(ok.status_code, 302)
        self.client.logout()
        for _ in range(2):
            self._post('wrong')
        self.assertEqual(self._post('Correct-Horse-42').status_code, 302)


class HealthAndDocsTests(TestCase):
    def test_healthz_reports_database(self):
        response = self.client.get('/healthz/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'status': 'ok', 'database': 'ok'})

    def test_openapi_schema_lists_auth_endpoints(self):
        response = self.client.get('/swagger/?format=openapi')
        self.assertEqual(response.status_code, 200)
        schema = response.json()
        self.assertEqual(schema['basePath'], '/api')
        for path in ('/token/', '/token/refresh/', '/register/'):
            self.assertIn(path, schema['paths'])
        self.assertGreaterEqual(len(schema['paths']), 30)


class ProductionGuardTests(TestCase):
    def _import_settings(self, **env):
        clean = {k: v for k, v in os.environ.items() if k not in ('SECRET_KEY', 'DEBUG', 'RENDER', 'DATABASE_URL')}
        clean.update(env)
        return subprocess.run([sys.executable, '-c', 'import config.settings'], cwd=BACKEND_DIR,
                              env=clean, capture_output=True, text=True)

    def test_refuses_to_start_without_secret_key_when_debug_is_off(self):
        result = self._import_settings(DEBUG='False')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('SECRET_KEY is not set', result.stderr)

    def test_starts_with_a_secret_key(self):
        result = self._import_settings(DEBUG='False', SECRET_KEY='x' * 64)
        self.assertEqual(result.returncode, 0, result.stderr)


class SpoofedForwardedForTests(APITestCase):
    """A client can put anything in X-Forwarded-For: changing it must not reset the lockout."""

    def setUp(self):
        caches['shared'].clear()
        User.objects.create_user(username='walker', email='walker@example.com', password='Correct-Horse-42')

    @override_settings(LOGIN_MAX_FAILURES=50, LOGIN_MAX_FAILURES_PER_ACCOUNT=3)
    def test_web_login_account_lock_ignores_forwarded_for(self):
        url = reverse('login')
        for i in range(3):
            self.client.post(url, {'username': 'walker@example.com', 'password': 'wrong'},
                             HTTP_X_FORWARDED_FOR=f'203.0.113.{i}')
        response = self.client.post(url, {'username': 'walker@example.com', 'password': 'Correct-Horse-42'},
                                    HTTP_X_FORWARDED_FOR='198.51.100.7')
        self.assertEqual(response.status_code, 429)

    @override_settings(LOGIN_MAX_FAILURES=50, LOGIN_MAX_FAILURES_PER_ACCOUNT=3)
    def test_api_login_account_lock_ignores_forwarded_for(self):
        url = reverse('api:token_obtain_pair')
        codes = [self.client.post(url, {'email': 'walker@example.com', 'password': 'wrong'},
                                  HTTP_X_FORWARDED_FOR=f'203.0.113.{i}').status_code for i in range(3)]
        self.assertTrue(all(code in (400, 401) for code in codes), codes)
        locked = self.client.post(url, {'email': 'walker@example.com', 'password': 'Correct-Horse-42'},
                                  HTTP_X_FORWARDED_FOR='198.51.100.8')
        self.assertEqual(locked.status_code, 429)

    @override_settings(LOGIN_MAX_FAILURES=50, LOGIN_MAX_FAILURES_PER_ACCOUNT=3)
    def test_successful_api_login_resets_the_account_counter(self):
        url = reverse('api:token_obtain_pair')
        for _ in range(2):
            self.client.post(url, {'email': 'walker@example.com', 'password': 'wrong'})
        ok = self.client.post(url, {'email': 'walker@example.com', 'password': 'Correct-Horse-42'})
        self.assertEqual(ok.status_code, 200)
        for _ in range(2):
            self.client.post(url, {'email': 'walker@example.com', 'password': 'wrong'})
        again = self.client.post(url, {'email': 'walker@example.com', 'password': 'Correct-Horse-42'})
        self.assertEqual(again.status_code, 200)


class EmailLoginTests(APITestCase):
    """The JWT endpoint accepts an email (documented behaviour) or a username."""

    def setUp(self):
        caches['shared'].clear()
        User.objects.create_user(username='hiker', email='hiker@example.com', password='Correct-Horse-42')
        self.url = reverse('api:token_obtain_pair')

    def test_login_with_email(self):
        response = self.client.post(self.url, {'email': 'Hiker@Example.com', 'password': 'Correct-Horse-42'}, format='json')
        self.assertEqual(response.status_code, 200, response.content)
        self.assertIn('access', response.data)

    def test_login_with_username_still_works(self):
        response = self.client.post(self.url, {'username': 'hiker', 'password': 'Correct-Horse-42'}, format='json')
        self.assertEqual(response.status_code, 200)

    def test_unknown_email_and_wrong_password_look_the_same(self):
        unknown = self.client.post(self.url, {'email': 'nobody@example.com', 'password': 'x'}, format='json')
        wrong = self.client.post(self.url, {'email': 'hiker@example.com', 'password': 'x'}, format='json')
        self.assertEqual(unknown.status_code, wrong.status_code)
        self.assertEqual(unknown.data, wrong.data)

    def test_missing_identifier_is_rejected(self):
        response = self.client.post(self.url, {'password': 'Correct-Horse-42'}, format='json')
        self.assertEqual(response.status_code, 400)
