from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import Survey
from auditlog.models import AuditLog


User = get_user_model()


class SurveyFlowTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(email='user-survey@example.com', password='pass1234')
        self.researcher = User.objects.create_user(
            email='researcher-survey@example.com', password='pass1234', role='researcher'
        )

    def test_only_researchers_can_post_surveys(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('survey_create'))
        self.assertRedirects(response, reverse('survey_list'))

        self.client.force_login(self.researcher)
        response = self.client.get(reverse('survey_create'))
        self.assertEqual(response.status_code, 200)

    def test_survey_uses_external_link_and_no_signup_model(self):
        self.client.force_login(self.researcher)
        response = self.client.post(reverse('survey_create'), {
            'title': 'Community Survey',
            'description': 'Tell us about your community experience.',
            'topic': 'Community',
            'estimated_minutes': 10,
            'survey_link': 'https://example.com/survey',
            'closing_date': '',
            'is_active': 'on',
        })
        survey = Survey.objects.get(title='Community Survey')
        self.assertRedirects(response, reverse('survey_detail', args=[survey.pk]))
        self.assertEqual(survey.survey_link, 'https://example.com/survey')
        self.assertTrue(AuditLog.objects.filter(action=AuditLog.Action.SURVEY_CREATED).exists())

        self.client.logout()
        response = self.client.get(reverse('survey_detail', args=[survey.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Take the Survey')
        self.assertContains(response, 'https://example.com/survey')
