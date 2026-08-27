from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('notifications', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='notification',
            name='notification_type',
            field=models.CharField(
                choices=[
                    ('announcement', 'Announcement'),
                    ('application_status', 'Researcher Application Status'),
                    ('job_activity', 'Job Activity'),
                    ('survey_activity', 'Survey Activity'),
                ],
                max_length=30,
            ),
        ),
    ]
