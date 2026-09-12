from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.CreateModel(
            name='AuditLog',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('action', models.CharField(choices=[
                    ('login', 'Login'), ('logout', 'Logout'), ('account_created', 'Account created'),
                    ('researcher_application', 'Researcher application submitted'),
                    ('researcher_approved', 'Researcher approved'), ('researcher_rejected', 'Researcher rejected'),
                    ('job_created', 'Job created'), ('job_deleted', 'Job deleted'),
                    ('survey_created', 'Survey created'), ('survey_deleted', 'Survey deleted'),
                    ('job_report_submitted', 'Job report submitted'),
                    ('job_report_reviewed', 'Job report reviewed'),
                ], max_length=40)),
                ('object_type', models.CharField(blank=True, max_length=100)),
                ('object_id', models.PositiveBigIntegerField(blank=True, null=True)),
                ('description', models.TextField()),
                ('ip_address', models.GenericIPAddressField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('user', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='audit_logs', to=settings.AUTH_USER_MODEL)),
            ],
            options={'ordering': ['-created_at']},
        ),
        migrations.AddIndex(
            model_name='auditlog',
            index=models.Index(fields=['action', '-created_at'], name='auditlog_actio_created_1b5d6a_idx'),
        ),
        migrations.AddIndex(
            model_name='auditlog',
            index=models.Index(fields=['user', '-created_at'], name='auditlog_user_created_1a2b3c_idx'),
        ),
    ]
