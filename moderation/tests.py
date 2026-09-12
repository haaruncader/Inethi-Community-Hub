from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.contenttypes.models import ContentType
from django.contrib.auth import get_user_model
from .models import Report
from adverts.models import Advert
from auditlog.models import AuditLog


User = get_user_model()


class JobReportingTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(email='reporter@example.com', password='pass1234')
        self.owner = User.objects.create_user(email='owner@example.com', password='pass1234', role='researcher')
        self.admin = User.objects.create_user(email='admin@example.com', password='pass1234', role='admin')
        self.advert = Advert.objects.create(
            author=self.owner, title='Problem Job', summary='Job details', duration='1 week',
            experience_level='BEGINNER', payment_type='FIXED', budget_or_rate=100,
            project_type='ONE_TIME', skills_needed='Testing'
        )

    def test_user_can_report_job_and_see_status(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse('report_content', args=['adverts', 'advert', self.advert.pk]),
            {'reason': 'The poster is asking applicants for sexual services.'},
        )
        self.assertRedirects(response, reverse('advert_detail', args=[self.advert.pk]))
        report = Report.objects.get(reporter=self.user, object_id=self.advert.pk)
        self.assertEqual(report.status, Report.Status.PENDING)
        self.assertTrue(AuditLog.objects.filter(action=AuditLog.Action.JOB_REPORT_SUBMITTED).exists())

        response = self.client.get(reverse('my_job_reports'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Pending')

    def test_admin_can_search_and_review_job_reports(self):
        report = Report.objects.create(
            reporter=self.user,
            reason='Misleading job',
            content_type=ContentType.objects.get_for_model(Advert),
            object_id=self.advert.pk,
        )
        self.client.force_login(self.admin)
        response = self.client.get(reverse('job_reports_admin'), {'q': 'Misleading'})
        self.assertContains(response, 'Misleading job')

        response = self.client.post(reverse('resolve_report', args=[report.pk]))
        self.assertRedirects(response, reverse('job_reports_admin'))
        report.refresh_from_db()
        self.assertEqual(report.status, Report.Status.REVIEWED)
        self.assertTrue(AuditLog.objects.filter(action=AuditLog.Action.JOB_REPORT_REVIEWED).exists())

    def test_non_admin_cannot_open_admin_report_queue(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('job_reports_admin'))
        self.assertRedirects(response, reverse('landing'))
