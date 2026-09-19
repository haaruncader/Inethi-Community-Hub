from django.test import TestCase
from django.urls import reverse
from accounts.models import User
from .models import ResearchTopic, Comment


class ResearchTopicModelTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user(email='author@example.com', password='pass123', role='researcher')

    def test_str_returns_title(self):
        topic = ResearchTopic.objects.create(author=self.author, title='AI Ethics', description='Desc')
        self.assertEqual(str(topic), 'AI Ethics')

    def test_topic_created_without_optional_fields(self):
        topic = ResearchTopic.objects.create(author=self.author, title='Bare Topic', description='Desc')
        self.assertFalse(topic.link)
        self.assertFalse(topic.image)
        self.assertFalse(topic.video)


class ResearchTopicCreateViewTests(TestCase):
    def setUp(self):
        self.researcher = User.objects.create_user(email='researcher@example.com', password='pass123', role='researcher')
        self.regular_user = User.objects.create_user(email='user@example.com', password='pass123')

    def test_regular_user_cannot_create_topic(self):
        self.client.login(email='user@example.com', password='pass123')
        response = self.client.post(reverse('topic_create'), {
            'title': 'Should Not Save', 'description': 'Desc'
        })
        self.assertEqual(ResearchTopic.objects.count(), 0)

    def test_researcher_can_create_topic(self):
        self.client.login(email='researcher@example.com', password='pass123')
        response = self.client.post(reverse('topic_create'), {
            'title': 'Valid Topic', 'description': 'Desc', 'link': '', 'tags_input': 'AI, Ethics'
        })
        self.assertEqual(ResearchTopic.objects.count(), 1)
        topic = ResearchTopic.objects.first()
        self.assertEqual(topic.author, self.researcher)


class ResearchTopicEditPermissionTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user(email='author@example.com', password='pass123', role='researcher')
        self.other_researcher = User.objects.create_user(email='other@example.com', password='pass123', role='researcher')
        self.admin = User.objects.create_user(email='admin@example.com', password='pass123', role='admin')
        self.topic = ResearchTopic.objects.create(author=self.author, title='Original Title', description='Desc')

    def test_author_can_edit_own_topic(self):
        self.client.login(email='author@example.com', password='pass123')
        response = self.client.post(reverse('topic_edit', args=[self.topic.pk]), {
            'title': 'Updated Title', 'description': 'Updated Desc', 'link': '', 'tags_input': ''
        })
        self.topic.refresh_from_db()
        self.assertEqual(self.topic.title, 'Updated Title')

    def test_other_researcher_cannot_edit(self):
        self.client.login(email='other@example.com', password='pass123')
        self.client.post(reverse('topic_edit', args=[self.topic.pk]), {
            'title': 'Hacked Title', 'description': 'Desc', 'link': '', 'tags_input': ''
        })
        self.topic.refresh_from_db()
        self.assertEqual(self.topic.title, 'Original Title')

    def test_admin_cannot_edit_others_topic(self):
        """Editing is author-only, unlike deletion which admins can also do."""
        self.client.login(email='admin@example.com', password='pass123')
        self.client.post(reverse('topic_edit', args=[self.topic.pk]), {
            'title': 'Admin Edited', 'description': 'Desc', 'link': '', 'tags_input': ''
        })
        self.topic.refresh_from_db()
        self.assertEqual(self.topic.title, 'Original Title')


class ResearchTopicDeletePermissionTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user(email='author@example.com', password='pass123', role='researcher')
        self.other_user = User.objects.create_user(email='other@example.com', password='pass123')
        self.admin = User.objects.create_user(email='admin@example.com', password='pass123', role='admin')
        self.topic = ResearchTopic.objects.create(author=self.author, title='Topic', description='Desc')

    def test_admin_can_delete_others_topic(self):
        self.client.login(email='admin@example.com', password='pass123')
        self.client.post(reverse('topic_delete', args=[self.topic.pk]))
        self.assertEqual(ResearchTopic.objects.filter(pk=self.topic.pk).count(), 0)

    def test_random_user_cannot_delete(self):
        self.client.login(email='other@example.com', password='pass123')
        self.client.post(reverse('topic_delete', args=[self.topic.pk]))
        self.assertEqual(ResearchTopic.objects.filter(pk=self.topic.pk).count(), 1)


class CommentTests(TestCase):
    def setUp(self):
        self.topic_author = User.objects.create_user(email='author@example.com', password='pass123', role='researcher')
        self.commenter = User.objects.create_user(email='commenter@example.com', password='pass123')
        self.topic = ResearchTopic.objects.create(author=self.topic_author, title='Topic', description='Desc')

    def test_logged_in_user_can_post_comment(self):
        self.client.login(email='commenter@example.com', password='pass123')
        self.client.post(reverse('topic_detail', args=[self.topic.pk]), {'body': 'Great topic!'})
        self.assertEqual(Comment.objects.filter(topic=self.topic).count(), 1)
        comment = Comment.objects.first()
        self.assertEqual(comment.author, self.commenter)

    def test_comment_str_representation(self):
        comment = Comment.objects.create(topic=self.topic, author=self.commenter, body='Test')
        self.assertIn(str(self.commenter), str(comment))

    def test_author_can_delete_own_comment(self):
        comment = Comment.objects.create(topic=self.topic, author=self.commenter, body='Test')
        self.client.login(email='commenter@example.com', password='pass123')
        self.client.post(reverse('comment_delete', args=[comment.pk]))
        self.assertEqual(Comment.objects.filter(pk=comment.pk).count(), 0)

    def test_non_owner_cannot_delete_comment(self):
        comment = Comment.objects.create(topic=self.topic, author=self.commenter, body='Test')
        random_user = User.objects.create_user(email='random@example.com', password='pass123')
        self.client.login(email='random@example.com', password='pass123')
        self.client.post(reverse('comment_delete', args=[comment.pk]))
        self.assertEqual(Comment.objects.filter(pk=comment.pk).count(), 1)


class TopicListFilterTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user(email='author@example.com', password='pass123', role='researcher')
        self.topic1 = ResearchTopic.objects.create(author=self.author, title='Machine Learning Basics', description='Desc')
        self.topic2 = ResearchTopic.objects.create(author=self.author, title='Water Sanitation', description='Desc')

    def test_search_filters_by_title(self):
        response = self.client.get(reverse('topic_list'), {'q': 'Machine'})
        self.assertContains(response, 'Machine Learning Basics')
        self.assertNotContains(response, 'Water Sanitation')
# Create your tests here.
