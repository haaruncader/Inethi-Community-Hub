from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Advert
from .forms import AdvertForm

User = get_user_model()


class AdvertModelTests(TestCase):
    """Tests for the Advert model definition, fields, and string representations."""

    def setUp(self):
        """Create a default user and job listing for model tests."""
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
        """Verify that an Advert model instance is created with expected attributes."""
        self.assertEqual(self.advert.title, 'Test Job')
        self.assertEqual(self.advert.author.email, 'test@test.com')

    def test_str_method(self):
        """Verify the __str__ output of the Advert model for admin/display rendering."""
        self.assertEqual(str(self.advert), 'Test Job (Fixed Price - R100)')


class AdvertFormValidationTests(TestCase):
    """Tests for AdvertForm custom validation logic."""

    def test_rejects_sentence_in_skills(self):
        """Verify that skills containing more than 8 words without commas fail form validation."""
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
        """Verify that properly formatted comma-separated skills pass form validation."""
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
    """Tests for job listing creation and access permissions."""

    def setUp(self):
        """Create a standard user and set up common URL paths."""
        self.user = User.objects.create_user(email='user@test.com', password='password123')
        self.create_url = reverse('advert_create')

    def test_unauthenticated_user_redirected(self):
        """Verify that unauthenticated visitors are redirected away from job creation."""
        response = self.client.get(self.create_url)
        self.assertEqual(response.status_code, 302)

    def test_authenticated_user_can_access_create_page(self):
        """Verify that logged-in users can open the job post form page."""
        self.client.force_login(self.user)
        response = self.client.get(self.create_url)
        self.assertEqual(response.status_code, 200)


class AdvertEditViewTests(TestCase):
    """Tests covering job editing capabilities and security restrictions."""

    def setUp(self):
        """Create author, non-author, and an initial job listing for edit tests."""
        self.author = User.objects.create_user(email='author@test.com', password='pass1234')
        self.other_user = User.objects.create_user(email='other@test.com', password='pass1234')
        self.advert = Advert.objects.create(
            author=self.author,
            title='Original Job Title',
            summary='Original Summary',
            duration='1 week',
            experience_level='BEGINNER',
            payment_type='FIXED',
            budget_or_rate=500,
            project_type='ONE_TIME',
            skills_needed='Python, Django'
        )
        self.edit_url = reverse('advert_edit', args=[self.advert.pk])

    def test_unauthenticated_user_redirected_from_edit(self):
        """Verify that guests cannot access the edit page and get redirected."""
        response = self.client.get(self.edit_url)
        self.assertEqual(response.status_code, 302)

    def test_author_can_access_edit_page(self):
        """Verify that the job author can view the edit form."""
        self.client.force_login(self.author)
        response = self.client.get(self.edit_url)
        self.assertEqual(response.status_code, 200)

    def test_author_can_edit_job_successfully(self):
        """Verify that submitting valid updates as the author persists changes to the database."""
        self.client.force_login(self.author)
        response = self.client.post(self.edit_url, {
            'title': 'Updated Job Title',
            'summary': 'Updated Summary Content',
            'duration': '2 weeks',
            'experience_level': 'BEGINNER',
            'payment_type': 'FIXED',
            'budget_or_rate': 750,
            'project_type': 'ONE_TIME',
            'skills_needed': 'Python, Django, HTML'
        })
        self.assertRedirects(response, reverse('advert_detail', args=[self.advert.pk]))
        self.advert.refresh_from_db()
        self.assertEqual(self.advert.title, 'Updated Job Title')

    def test_non_author_cannot_edit_job(self):
        """Verify that logged-in users who do NOT own the job cannot post updates."""
        self.client.force_login(self.other_user)
        response = self.client.post(self.edit_url, {
            'title': 'Malicious Edit Title',
            'summary': 'Malicious Summary',
            'duration': '2 weeks',
            'experience_level': 'BEGINNER',
            'payment_type': 'FIXED',
            'budget_or_rate': 1000,
            'project_type': 'ONE_TIME',
            'skills_needed': 'Python'
        })
        # Should redirect back with an error message
        self.assertRedirects(response, reverse('advert_detail', args=[self.advert.pk]))
        self.advert.refresh_from_db()
        self.assertEqual(self.advert.title, 'Original Job Title')


class AdminJobDeletionTests(TestCase):
    """Tests covering job deletion permissions for administrators vs standard authors."""

    def setUp(self):
        """Create an admin user, standard user, and an advert to test deletion permissions."""
        self.admin = User.objects.create_user(email='admin-delete@example.com', password='pass1234', role='admin')
        self.researcher = User.objects.create_user(email='researcher-delete@example.com', password='pass1234', role='researcher')
        self.advert = Advert.objects.create(
            author=self.researcher, title='Delete Me', summary='Test job', duration='1 month',
            experience_level='BEGINNER', payment_type='FIXED', budget_or_rate=1000,
            project_type='ONE_TIME', skills_needed='Django'
        )

    def test_admin_can_delete_any_job(self):
        """Verify that platform admins can delete job listings regardless of author."""
        self.client.force_login(self.admin)
        response = self.client.post(reverse('advert_delete', args=[self.advert.pk]))
        self.assertRedirects(response, reverse('advert_list'))
        self.assertFalse(Advert.objects.filter(pk=self.advert.pk).exists())

    def test_researcher_can_only_delete_own_job(self):
        """Verify that non-admin users cannot delete jobs authored by someone else."""
        other = Advert.objects.create(
            author=self.admin, title='Admin Job', summary='Test job', duration='1 month',
            experience_level='BEGINNER', payment_type='FIXED', budget_or_rate=1000,
            project_type='ONE_TIME', skills_needed='Django'
        )
        self.client.force_login(self.researcher)
        response = self.client.post(reverse('advert_delete', args=[other.pk]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Advert.objects.filter(pk=other.pk).exists())