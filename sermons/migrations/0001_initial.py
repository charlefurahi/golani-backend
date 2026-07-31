from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="SermonCategory",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=100)),
                ("slug", models.SlugField(blank=True, unique=True)),
                ("description", models.TextField(blank=True)),
            ],
            options={"verbose_name_plural": "Sermon Categories", "ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="Speaker",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("first_name", models.CharField(max_length=100)),
                ("last_name", models.CharField(max_length=100)),
                ("title", models.CharField(blank=True, max_length=100)),
                ("bio", models.TextField(blank=True)),
                ("photo", models.ImageField(blank=True, null=True, upload_to="speakers/")),
                ("email", models.EmailField(blank=True, max_length=254)),
            ],
            options={"ordering": ["last_name", "first_name"]},
        ),
        migrations.CreateModel(
            name="Sermon",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=255)),
                ("slug", models.SlugField(blank=True, unique=True)),
                ("speaker", models.CharField(blank=True, max_length=200)),
                ("scripture", models.CharField(blank=True, max_length=200)),
                ("preach_date", models.DateField()),
                ("description", models.TextField(blank=True)),
                ("audio_file", models.FileField(blank=True, null=True, upload_to="sermons/audio/")),
                ("duration", models.CharField(blank=True, max_length=20)),
                ("category", models.CharField(
                    choices=[
                        ("faith", "Faith"), ("prayer", "Prayer"), ("salvation", "Salvation"),
                        ("holiness", "Holiness"), ("family", "Family"), ("prophecy", "Prophecy"),
                        ("worship", "Worship"), ("general", "General"),
                    ],
                    default="general", max_length=50,
                )),
                ("is_featured", models.BooleanField(default=False)),
                ("views_count", models.IntegerField(default=0)),
                ("video_url", models.URLField(blank=True)),
                ("thumbnail", models.ImageField(blank=True, null=True, upload_to="sermons/thumbnails/")),
                ("notes_pdf", models.FileField(blank=True, null=True, upload_to="sermons/notes/")),
                ("is_published", models.BooleanField(default=True)),
                ("tags", models.CharField(blank=True, max_length=500)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ["-preach_date"]},
        ),
    ]