import os
from datetime import timedelta
from unittest import mock

from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from api.models import Article, Category, Comment, DailyLog, Exercise, User, WorkoutSession
from api.services.demo import DEMO_EMAIL_DOMAIN, create_demo_user, is_demo_user, purge_expired_demo_users


class DemoAccountTests(TestCase):
    def setUp(self):
        cache.clear()
        for i in range(6):
            Exercise.objects.create(name=f'Exercise {i}', muscle_group='chest', difficulty='beginner', description='x')

    def test_demo_button_creates_a_private_prefilled_account_and_signs_in(self):
        response = self.client.post(reverse('demo_login'), follow=True)
        self.assertEqual(response.status_code, 200)
        user = response.context['user']
        self.assertTrue(is_demo_user(user))
        self.assertTrue(user.is_onboarded)
        self.assertFalse(user.has_usable_password())
        self.assertEqual(user.plans.count(), 1)
        self.assertEqual(WorkoutSession.objects.filter(user=user, status='completed').count(), 9)
        self.assertEqual(DailyLog.objects.filter(user=user).count(), 14)
        self.assertGreater(user.stats.xp, 0)
        self.assertContains(response, 'data-testid="demo-banner"')

    def test_each_visitor_gets_a_separate_account(self):
        first = create_demo_user()
        second = create_demo_user()
        self.assertNotEqual(first.pk, second.pk)
        self.assertTrue(first.email.endswith('@' + DEMO_EMAIL_DOMAIN))

    def test_sample_history_lies_in_the_past(self):
        user = create_demo_user()
        oldest = WorkoutSession.objects.filter(user=user).order_by('started_at').first()
        self.assertLess(oldest.started_at, timezone.now() - timedelta(days=19))
        self.assertEqual(DailyLog.objects.filter(user=user).values('date').distinct().count(), 14)

    def test_demo_needs_post(self):
        self.assertEqual(self.client.get(reverse('demo_login')).status_code, 405)

    def test_demo_starts_are_rate_limited_per_network(self):
        for _ in range(10):
            self.client.post(reverse('demo_login'))
        before = User.objects.count()
        self.client.post(reverse('demo_login'))
        self.assertEqual(User.objects.count(), before)

    def test_expired_demo_accounts_are_deleted_and_others_kept(self):
        old = create_demo_user()
        User.objects.filter(pk=old.pk).update(date_joined=timezone.now() - timedelta(hours=25))
        recent = create_demo_user()
        member = User.objects.create_user('member', 'member@example.com', 'a-long-password-123')
        User.objects.filter(pk=member.pk).update(date_joined=timezone.now() - timedelta(days=30))
        purge_expired_demo_users()
        self.assertFalse(User.objects.filter(pk=old.pk).exists())
        self.assertTrue(User.objects.filter(pk=recent.pk).exists())
        self.assertTrue(User.objects.filter(pk=member.pk).exists())

    def test_demo_accounts_cannot_post_public_comments(self):
        author = User.objects.create_user('author', 'author@example.com', 'a-long-password-123')
        category = Category.objects.create(name='Tips', slug='tips')
        article = Article.objects.create(title='Article', content='Text', author=author, category=category)
        self.client.post(reverse('demo_login'))
        self.client.post(reverse('article_detail', args=[article.slug]), {'content': 'Hello'})
        self.assertEqual(Comment.objects.count(), 0)


class SecureDefaultsTests(TestCase):
    def test_default_admin_password_is_disabled(self):
        admin = User.objects.create_superuser('admin', 'admin@fitwell.local', 'adminpassword')
        with mock.patch.dict(os.environ, {'ADMIN_PASSWORD': ''}):
            call_command('secure_defaults', stdout=open(os.devnull, 'w'))
        admin.refresh_from_db()
        self.assertFalse(admin.check_password('adminpassword'))
        self.assertFalse(admin.has_usable_password())

    def test_default_admin_password_is_replaced_by_admin_password(self):
        admin = User.objects.create_superuser('admin', 'admin@fitwell.local', 'adminpassword')
        with mock.patch.dict(os.environ, {'ADMIN_PASSWORD': 'a-new-strong-password-42'}):
            call_command('secure_defaults', stdout=open(os.devnull, 'w'))
        admin.refresh_from_db()
        self.assertTrue(admin.check_password('a-new-strong-password-42'))

    def test_shared_demo_account_is_locked_and_custom_passwords_untouched(self):
        demo = User.objects.create_user('demo', 'demo@fitwell.com', 'demo123')
        admin = User.objects.create_superuser('admin', 'admin@fitwell.local', 'chosen-by-the-owner-77')
        call_command('secure_defaults', stdout=open(os.devnull, 'w'))
        demo.refresh_from_db()
        admin.refresh_from_db()
        self.assertFalse(demo.has_usable_password())
        self.assertTrue(admin.check_password('chosen-by-the-owner-77'))

    def test_seed_creates_no_admin_without_admin_password(self):
        with mock.patch.dict(os.environ, {'ADMIN_PASSWORD': ''}):
            call_command('seed_db', stdout=open(os.devnull, 'w'))
        self.assertFalse(User.objects.filter(username='admin').exists())
