from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('auditlog', '0002_rename_auditlog_actio_created_1b5d6a_idx_auditlog_au_action_a7effb_idx_and_more'),
    ]

    operations = [
        migrations.AlterField(
            model_name='auditlog',
            name='action',
            field=models.CharField(
                max_length=40,
                choices=[
                    ('login', 'Login'),
                    ('logout', 'Logout'),
                    ('account_created', 'Account created'),
                    ('researcher_application', 'Researcher application submitted'),
                    ('researcher_approved', 'Researcher approved'),
                    ('researcher_rejected', 'Researcher rejected'),
                    ('job_created', 'Job created'),
                    ('job_deleted', 'Job deleted'),
                    ('job_closed', 'Job closed'),
                    ('survey_created', 'Survey created'),
                    ('survey_deleted', 'Survey deleted'),
                    ('survey_updated', 'Survey updated'),
                    ('survey_closed', 'Survey closed'),
                    ('survey_admin_deleted', 'Survey deleted by admin'),
                    ('job_report_submitted', 'Job report submitted'),
                    ('job_report_reviewed', 'Job report reviewed'),
                ],
            ),
        ),
    ]
