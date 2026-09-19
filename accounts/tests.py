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

class AdminSignupTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_signup_url = reverse('admin_signup')

    def test_admin_signup_page_loads(self):
        response = self.client.get(self.admin_signup_url)
        self.assertEqual(response.status_code, 200)

    def test_valid_code_creates_admin_account(self):
        from django.conf import settings
        response = self.client.post(self.admin_signup_url, {
            'email': 'newadmin@test.com',
            'password1': 'testpass123',
            'password2': 'testpass123',
            'admin_code': settings.ADMIN_SIGNUP_CODE,
        })
        user = User.objects.filter(email='newadmin@test.com').first()
        self.assertIsNotNone(user)
        self.assertEqual(user.role, 'admin')
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)

    def test_valid_code_redirects_after_success(self):
        from django.conf import settings
        response = self.client.post(self.admin_signup_url, {
            'email': 'newadmin2@test.com',
            'password1': 'testpass123',
            'password2': 'testpass123',
            'admin_code': settings.ADMIN_SIGNUP_CODE,
        })
        self.assertEqual(response.status_code, 302)

    def test_invalid_code_rejects_signup(self):
        response = self.client.post(self.admin_signup_url, {
            'email': 'fakeadmin@test.com',
            'password1': 'testpass123',
            'password2': 'testpass123',
            'admin_code': 'wrong-code-here',
        })
        self.assertFalse(User.objects.filter(email='fakeadmin@test.com').exists())

    def test_missing_code_rejects_signup(self):
        response = self.client.post(self.admin_signup_url, {
            'email': 'nocode@test.com',
            'password1': 'testpass123',
            'password2': 'testpass123',
        })
        self.assertFalse(User.objects.filter(email='nocode@test.com').exists())


class PasswordResetTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.reset_url = reverse('password_reset')
        self.user = User.objects.create_user(email='resetme@test.com', password='oldpass123')

    def test_password_reset_page_loads(self):
        response = self.client.get(self.reset_url)
        self.assertEqual(response.status_code, 200)

    def test_valid_email_sends_reset_email(self):
        from django.core import mail
        response = self.client.post(self.reset_url, {'email': 'resetme@test.com'})
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('resetme@test.com', mail.outbox[0].to)

    def test_valid_email_redirects_to_done_page(self):
        response = self.client.post(self.reset_url, {'email': 'resetme@test.com'})
        self.assertRedirects(response, reverse('password_reset_done'))

    def test_nonexistent_email_does_not_send_email(self):
        from django.core import mail
        response = self.client.post(self.reset_url, {'email': 'nobody@test.com'})
        self.assertEqual(len(mail.outbox), 0)

    def test_nonexistent_email_still_redirects(self):
        """Django never reveals whether an email exists, to prevent account enumeration."""
        response = self.client.post(self.reset_url, {'email': 'nobody@test.com'})
        self.assertRedirects(response, reverse('password_reset_done'))

    def test_reset_confirm_link_allows_password_change(self):
        from django.contrib.auth.tokens import default_token_generator
        from django.utils.http import urlsafe_base64_encode
        from django.utils.encoding import force_bytes

        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        token = default_token_generator.make_token(self.user)

        confirm_url = reverse('password_reset_confirm', kwargs={'uidb64': uid, 'token': token})
        response = self.client.get(confirm_url, follow=True)
        self.assertEqual(response.status_code, 200)

    def test_password_actually_changes_after_reset(self):
        from django.contrib.auth.tokens import default_token_generator
        from django.utils.http import urlsafe_base64_encode
        from django.utils.encoding import force_bytes

        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        token = default_token_generator.make_token(self.user)

        confirm_url = reverse('password_reset_confirm', kwargs={'uidb64': uid, 'token': token})
        session = self.client.session

        response = self.client.get(confirm_url, follow=True)
        final_url = response.redirect_chain[-1][0] if response.redirect_chain else confirm_url

        response = self.client.post(final_url, {
            'new_password1': 'brandnewpass456',
            'new_password2': 'brandnewpass456',
        })

        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('brandnewpass456'))