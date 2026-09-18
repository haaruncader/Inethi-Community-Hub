from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('adverts', '0006_application_tags'),
    ]

    operations = [
        migrations.AddField(
            model_name='advert',
            name='end_date',
            field=models.DateTimeField(blank=True, help_text='When this job stops accepting applications.', null=True),
        ),
        migrations.AddField(
            model_name='advert',
            name='is_active',
            field=models.BooleanField(default=True),
        ),
    ]
