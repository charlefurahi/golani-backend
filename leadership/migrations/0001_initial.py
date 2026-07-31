from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='ChurchLeader',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('full_name', models.CharField(max_length=200)),
                ('role', models.CharField(
                    choices=[
                        ('pastor', 'Pastor'),
                        ('elder', 'Elder'),
                        ('treasurer', 'Treasurer'),
                        ('secretary', 'Secretary'),
                        ('deacon', 'Deacon'),
                        ('deaconess', 'Deaconess'),
                        ('youth_leader', 'Youth Leader'),
                        ('women_ministry', 'Women Ministry Leader'),
                        ('head_deacon', 'Head Deacon'),
                        ('other', 'Other'),
                    ],
                    default='elder',
                    max_length=30,
                )),
                ('role_title', models.CharField(
                    blank=True,
                    help_text='Custom title override, e.g. "Associate Pastor" or "1st Elder"',
                    max_length=150,
                )),
                ('bio', models.TextField(blank=True, help_text='Brief description / testimony')),
                ('photo', models.ImageField(blank=True, null=True, upload_to='leadership/')),
                ('email', models.EmailField(blank=True, max_length=254)),
                ('phone', models.CharField(blank=True, max_length=30)),
                ('order', models.PositiveSmallIntegerField(
                    default=0,
                    help_text='Lower number = shown first. Pastor should be 0 or 1.',
                )),
                ('is_active', models.BooleanField(
                    default=True,
                    help_text='Uncheck to hide from website',
                )),
            ],
            options={
                'verbose_name': 'Church Leader',
                'verbose_name_plural': 'Church Leaders',
                'ordering': ['order', 'role', 'full_name'],
            },
        ),
    ]
