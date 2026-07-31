from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('leadership', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='LeaderInquiry',
            fields=[
                ('id',          models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name',        models.CharField(max_length=200)),
                ('email',       models.EmailField(max_length=254)),
                ('phone',       models.CharField(blank=True, max_length=30)),
                ('subject',     models.CharField(max_length=300)),
                ('message',     models.TextField()),
                ('is_read',     models.BooleanField(default=False, help_text='Mark when admin has read')),
                ('replied',     models.BooleanField(default=False, help_text='Mark when admin has replied')),
                ('admin_notes', models.TextField(blank=True, help_text='Internal notes (not sent to sender)')),
                ('created_at',  models.DateTimeField(auto_now_add=True)),
            ],
            options={
                'verbose_name': 'Leader Inquiry',
                'verbose_name_plural': 'Leader Inquiries',
                'ordering': ['-created_at'],
            },
        ),
    ]
