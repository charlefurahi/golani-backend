from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('announcements', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='announcement',
            name='pdf_file',
            field=models.FileField(
                blank=True,
                help_text='PDF document for this announcement (optional)',
                null=True,
                upload_to='announcements/pdfs/',
            ),
        ),
        migrations.AddField(
            model_name='announcement',
            name='announcement_date',
            field=models.DateField(
                blank=True,
                help_text='The date this announcement refers to (e.g. event date or publication date)',
                null=True,
            ),
        ),
        migrations.AlterField(
            model_name='announcement',
            name='banner',
            field=models.ImageField(blank=True, null=True, upload_to='announcements/banners/'),
        ),
    ]
