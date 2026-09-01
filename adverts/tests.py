from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Advert
from .forms import AdvertForm

User = get_user_model()


class AdvertModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='test@test.com', password='test123')
        self.advert = Advert.objects.create(
            author=self.user,
            title='Test Job',
            summary='Test summary',
            duration='1 week',
            budget_or_rate=100,
            skills_needed='Python'
        )

    def test_advert_creation(self):
        self.assertEqual(self.advert.title, 'Test Job')
        self.assertEqual(self.advert.author.email, 'test@test.com')

    def test_str_method(self):
        self.assertEqual(str(self.advert), 'Test Job (Fixed Price - R100)')


class AdvertFormValidationTests(TestCase):
    def test_rejects_sentence_in_skills(self):
        form = AdvertForm(data={
            'title': 'Test',
            'summary': 'Test summary',
            'duration': '1 week',
            'experience_level': 'BEGINNER',
            'payment_type': 'FIXED',
            'budget_or_rate': 100,
            'project_type': 'ONE_TIME',
            'skills_needed': 'Must know basic gardening and be able to lift heavy bags'
        })
        self.assertFalse(form.is_valid())
        self.assertIn('skills_needed', form.errors)

    def test_accepts_comma_separated_skills(self):
        form = AdvertForm(data={
            'title': 'Test',
            'summary': 'Test summary',
            'duration': '1 week',
            'experience_level': 'BEGINNER',
            'payment_type': 'FIXED',
            'budget_or_rate': 100,
            'project_type': 'ONE_TIME',
            'skills_needed': 'Painting, Gardening'
        })
        self.assertTrue(form.is_valid())


class AdvertViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(email='user@test.com', password='password123')
        self.create_url = reverse('advert_create')

    def test_unauthenticated_user_redirected(self):
        response = self.client.get(self.create_url)
        self.assertEqual(response.status_code, 302)  

    def test_authenticated_user_can_access_create_page(self):
        self.client.login(email='user@test.com', password='password123')
        response = self.client.get(self.create_url)
        self.assertEqual(response.status_code, 200)