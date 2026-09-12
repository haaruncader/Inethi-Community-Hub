from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('surveys', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='survey',
            name='survey_link',
            field=models.URLField(max_length=500, default='https://example.com/replace-this-link'),
            preserve_default=False,
        ),
        migrations.RemoveField(
            model_name='survey',
            name='participant_limit',
        ),
        migrations.DeleteModel(
            name='SurveySignup',
        ),
    ]
