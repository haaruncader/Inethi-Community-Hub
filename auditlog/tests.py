from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import AuditLog


User = get_user_model()


class AuditLogAccessTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_user(email='audit-admin@example.com', password='pass1234', role='admin')
        self.user = User.objects.create_user(email='audit-user@example.com', password='pass1234')

    def test_only_admin_can_view_audit_logs(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('audit_log_list'))
        self.assertRedirects(response, reverse('landing'))

        self.client.force_login(self.admin)
        response = self.client.get(reverse('audit_log_list'))
        self.assertEqual(response.status_code, 200)

    def test_audit_log_search(self):
        AuditLog.objects.create(
            user=self.user,
            action=AuditLog.Action.JOB_CREATED,
            description='Created job Community Garden Helper',
            object_type='Advert',
            object_id=12,
        )
        self.client.force_login(self.admin)
        response = self.client.get(reverse('audit_log_list'), {'q': 'Community Garden'})
        self.assertContains(response, 'Community Garden Helper')
