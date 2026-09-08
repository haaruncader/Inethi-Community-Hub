# accounts/tests.py
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from .forms import SignUpForm

User = get_user_model()


class SignUpTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.signup_url = reverse('signup')

    def test_signup_page_loads(self):
        response = self.client.get(self.signup_url)
        self.assertEqual(response.status_code, 200)

    def test_successful_signup_creates_user(self):
        response = self.client.post(self.signup_url, {
            'email': 'newuser@test.com',
            'password1': 'testpass123',
            'password2': 'testpass123',
        })
        self.assertTrue(User.objects.filter(email='newuser@test.com').exists())

    def test_signup_redirects_after_success(self):
        response = self.client.post(self.signup_url, {
            'email': 'newuser2@test.com',
            'password1': 'testpass123',
            'password2': 'testpass123',
        })
        self.assertEqual(response.status_code, 302)

    def test_duplicate_email_rejected(self):
        User.objects.create_user(email='taken@test.com', password='testpass123')
        form = SignUpForm(data={
            'email': 'taken@test.com',
            'password1': 'testpass123',
            'password2': 'testpass123',
        })
        self.assertFalse(form.is_valid())
        self.assertIn('email', form.errors)

    def test_password_mismatch_rejected(self):
        form = SignUpForm(data={
            'email': 'mismatch@test.com',
            'password1': 'testpass123',
            'password2': 'differentpass',
        })
        self.assertFalse(form.is_valid())


class LoginTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.login_url = reverse('login')
        self.user = User.objects.create_user(email='logintest@test.com', password='correctpass123')

    def test_login_page_loads(self):
        response = self.client.get(self.login_url)
        self.assertEqual(response.status_code, 200)

    def test_login_with_correct_credentials(self):
        response = self.client.post(self.login_url, {
            'username': 'logintest@test.com',
            'password': 'correctpass123',
        })
        self.assertEqual(response.status_code, 302)  

    def test_login_with_incorrect_password_fails(self):
        response = self.client.post(self.login_url, {
            'username': 'logintest@test.com',
            'password': 'wrongpassword',
        })
        self.assertEqual(response.status_code, 200) 
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_login_with_nonexistent_email_fails(self):
        response = self.client.post(self.login_url, {
            'username': 'doesnotexist@test.com',
            'password': 'anypassword',
        })
        self.assertFalse(response.wsgi_request.user.is_authenticated)