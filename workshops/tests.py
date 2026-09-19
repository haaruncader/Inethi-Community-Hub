# workshops/tests.py
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from accounts.models import User
from .models import Workshop, WorkshopSignup


class WorkshopModelTests(TestCase):
    def setUp(self):
        self.researcher = User.objects.create_user(
            email='researcher@example.com', password='pass123', role='researcher'
        )
        self.workshop = Workshop.objects.create(
            researcher=self.researcher, title='Test Workshop', description='Desc',
            format='online', online_link='https://example.com',
            start_time=timezone.now() + timedelta(days=1),
            end_time=timezone.now() + timedelta(days=1, hours=2),
            capacity=2,
        )

    def test_str_returns_title(self):
        self.assertEqual(str(self.workshop), 'Test Workshop')

    def test_is_open_true_by_default(self):
        self.assertTrue(self.workshop.is_open)

    def test_is_open_false_when_full(self):
        p1 = User.objects.create_user(email='p1@example.com', password='pass123')
        p2 = User.objects.create_user(email='p2@example.com', password='pass123')
        WorkshopSignup.objects.create(workshop=self.workshop, participant=p1)
        WorkshopSignup.objects.create(workshop=self.workshop, participant=p2)
        self.assertFalse(self.workshop.is_open)

    def test_spots_left_decreases_with_signups(self):
        self.assertEqual(self.workshop.spots_left, 2)
        participant = User.objects.create_user(email='p@example.com', password='pass123')
        WorkshopSignup.objects.create(workshop=self.workshop, participant=participant)
        self.assertEqual(self.workshop.spots_left, 1)


class WorkshopPermissionTests(TestCase):
    def setUp(self):
        self.researcher = User.objects.create_user(email='researcher@example.com', password='pass123', role='researcher')
        self.regular_user = User.objects.create_user(email='user@example.com', password='pass123')

    def test_regular_user_cannot_create_workshop(self):
        self.client.login(email='user@example.com', password='pass123')
        response = self.client.get(reverse('workshop_create'))
        self.assertEqual(Workshop.objects.count(), 0)

    def test_researcher_can_create_workshop(self):
        self.client.login(email='researcher@example.com', password='pass123')
        response = self.client.get(reverse('workshop_create'))
        self.assertEqual(response.status_code, 200)


class WorkshopSignupTests(TestCase):
    def setUp(self):
        self.researcher = User.objects.create_user(email='researcher@example.com', password='pass123', role='researcher')
        self.participant = User.objects.create_user(email='participant@example.com', password='pass123')
        self.workshop = Workshop.objects.create(
            researcher=self.researcher, title='Workshop', description='Desc',
            format='online', online_link='https://example.com',
            start_time=timezone.now() + timedelta(days=1),
            end_time=timezone.now() + timedelta(days=1, hours=2),
        )

    def test_signup_creates_record(self):
        self.client.login(email='participant@example.com', password='pass123')
        self.client.post(reverse('workshop_signup', args=[self.workshop.pk]))
        self.assertTrue(
            WorkshopSignup.objects.filter(workshop=self.workshop, participant=self.participant).exists()
        )

    def test_cannot_signup_twice_at_database_level(self):
        WorkshopSignup.objects.create(workshop=self.workshop, participant=self.participant)
        with self.assertRaises(Exception):
            WorkshopSignup.objects.create(workshop=self.workshop, participant=self.participant)

    def test_cancel_signup_removes_record(self):
        WorkshopSignup.objects.create(workshop=self.workshop, participant=self.participant)
        self.client.login(email='participant@example.com', password='pass123')
        self.client.post(reverse('workshop_cancel_signup', args=[self.workshop.pk]))
        self.assertFalse(
            WorkshopSignup.objects.filter(workshop=self.workshop, participant=self.participant).exists()
        )


class ExpiredWorkshopCleanupTests(TestCase):
    def setUp(self):
        self.researcher = User.objects.create_user(email='researcher@example.com', password='pass123', role='researcher')

    def test_expired_workshop_removed_on_list_view(self):
        expired = Workshop.objects.create(
            researcher=self.researcher, title='Expired', description='Desc',
            format='online', online_link='https://example.com',
            start_time=timezone.now() - timedelta(days=2),
            end_time=timezone.now() - timedelta(days=1),
        )
        self.client.get(reverse('workshop_list'))
        self.assertFalse(Workshop.objects.filter(pk=expired.pk).exists())