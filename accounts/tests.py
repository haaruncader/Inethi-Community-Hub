from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from .forms import SignUpForm

User = get_user_model()

class SignUpTests(TestCase):
    """These tests cover user registration and account creation logic."""

    def setUp(self):
        """Initialize shared variables (like the registration URL) before running each test method."""
        self.signup_url = reverse('signup')

    def test_signup_page_loads(self):
        """Verify that the registration page is accessible (HTTP 200) and uses the expected template."""
        response = self.client.get(self.signup_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'signup.html')  # Adjust template name to match your view

    def test_successful_signup_creates_user(self):
        """Verify that posting valid user registration details successfully writes a new User record to the database."""
        response = self.client.post(self.signup_url, {
            'email': 'newuser@test.com',
            'password1': 'testpass123',
            'password2': 'testpass123',
        })
        self.assertTrue(User.objects.filter(email='newuser@test.com').exists())

    def test_signup_redirects_after_success(self):
        """Verify that a successful account creation returns an HTTP 302 redirect (e.g., redirecting to login or dashboard)."""
        response = self.client.post(self.signup_url, {
            'email': 'newuser2@test.com',
            'password1': 'testpass123',
            'password2': 'testpass123',
        })
        self.assertEqual(response.status_code, 302)

    def test_duplicate_email_rejected(self):
        """Verify that trying to sign up with an email already in the database invalidates the form and flags the email field."""
        User.objects.create_user(email='taken@test.com', password='testpass123')
        form = SignUpForm(data={
            'email': 'taken@test.com',
            'password1': 'testpass123',
            'password2': 'testpass123',
        })
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)

    def test_password_mismatch_rejected(self):
        """Verify that non-matching values in 'password1' and 'password2' trigger a form validation failure."""
        form = SignUpForm(data={
            'email': 'mismatch@test.com',
            'password1': 'testpass123',
            'password2': 'differentpass',
        })
        self.assertFalse(form.is_valid())


class LoginTests(TestCase):
    """These tests cover user authentication and session management."""

    def setUp(self):
        """Initialize common variables and seed a test user in the database before running each test method."""
        self.login_url = reverse('login')
        self.user = User.objects.create_user(email='logintest@test.com', password='correctpass123')

    def test_login_page_loads(self):
        """Verify that the login form page loads successfully with an HTTP 200 status."""
        response = self.client.get(self.login_url)
        self.assertEqual(response.status_code, 200)

    def test_login_with_correct_credentials(self):
        """Verify that submitting correct login details redirects (HTTP 302) and attaches the authenticated user's ID to the session."""
        response = self.client.post(self.login_url, {
            'username': 'logintest@test.com',
            'password': 'correctpass123',
        })
        self.assertEqual(response.status_code, 302)
        self.assertIn('_auth_user_id', self.client.session)

    def test_login_with_incorrect_password_fails(self):
        """Verify that submitting an incorrect password re-renders the login page (HTTP 200) without authenticating the session."""
        response = self.client.post(self.login_url, {
            'username': 'logintest@test.com',
            'password': 'wrongpassword',
        })
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_login_with_nonexistent_email_fails(self):
        """Verify that attempting to log in with an email address not registered in the system fails to authenticate."""
        response = self.client.post(self.login_url, {
            'username': 'doesnotexist@test.com',
            'password': 'anypassword',
        })
        self.assertNotIn('_auth_user_id', self.client.session)