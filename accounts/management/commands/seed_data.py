"""
Management command: python manage.py seed_data
Seeds the database with initial data for GolaniSDA Church.
Safe to run multiple times — uses get_or_create throughout.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from sermons.models import SermonCategory, Speaker
from events.models import EventCategory
from donations.models import DonationCampaign
from announcements.models import Announcement

User = get_user_model()

ADMIN_EMAIL = 'admin@golanisda.org'
ADMIN_PASSWORD = 'Admin@1234'


class Command(BaseCommand):
    help = 'Seed initial data for GolaniSDA Church (safe to re-run)'

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING('\n🌱 Seeding GolaniSDA Church data...\n'))

        self._seed_admin()
        self._seed_sermon_categories()
        self._seed_event_categories()
        self._seed_donation_campaigns()
        self._seed_announcements()

        self.stdout.write(self.style.SUCCESS(
            '\n✅ Seed complete!\n'
            f'   Admin login  →  {ADMIN_EMAIL}  /  {ADMIN_PASSWORD}\n'
            '   Django Admin →  http://127.0.0.1:8000/admin/\n'
            '   API Docs     →  http://127.0.0.1:8000/api/docs/\n'
        ))

    # ------------------------------------------------------------------ #
    #  Admin superuser                                                     #
    # ------------------------------------------------------------------ #
    def _seed_admin(self):
        user, created = User.objects.get_or_create(
            email=ADMIN_EMAIL,
            defaults={
                'first_name': 'Admin',
                'last_name': 'GolaniSDA',
                'role': 'admin',
                'is_staff': True,
                'is_superuser': True,
                'is_active': True,
            }
        )

        # Always enforce correct flags so re-runs repair broken state
        needs_save = False
        for flag in ('is_staff', 'is_superuser', 'is_active'):
            if not getattr(user, flag):
                setattr(user, flag, True)
                needs_save = True

        if created:
            user.set_password(ADMIN_PASSWORD)
            needs_save = True
            self.stdout.write(self.style.SUCCESS(
                f'  ✓ Superuser created  →  {ADMIN_EMAIL}  /  {ADMIN_PASSWORD}'
            ))
        else:
            if needs_save:
                # Flags were wrong — fix them silently
                self.stdout.write(self.style.WARNING(
                    f'  ⚠ Superuser already exists — permissions repaired.'
                ))
            else:
                self.stdout.write(self.style.SUCCESS(
                    f'  ✓ Superuser OK  →  {ADMIN_EMAIL}'
                ))

        if needs_save:
            user.save()

    # ------------------------------------------------------------------ #
    #  Sermon categories                                                   #
    # ------------------------------------------------------------------ #
    def _seed_sermon_categories(self):
        categories = [
            'Gospel',
            'Family & Relationships',
            'Health & Wellness',
            'Prophecy & End Times',
            'Youth',
            'Evangelism',
            'Stewardship',
            'Prayer',
            'Sabbath',
            'Christian Living',
        ]
        created_count = 0
        for name in categories:
            _, created = SermonCategory.objects.get_or_create(name=name)
            if created:
                created_count += 1
        self.stdout.write(self.style.SUCCESS(
            f'  ✓ Sermon categories  →  {created_count} created, {len(categories) - created_count} already existed'
        ))

    # ------------------------------------------------------------------ #
    #  Event categories                                                    #
    # ------------------------------------------------------------------ #
    def _seed_event_categories(self):
        event_cats = [
            ('Worship Service',    '#6366F1'),
            ('Youth Program',      '#F59E0B'),
            ('Community Outreach', '#10B981'),
            ('Bible Study',        '#3B82F6'),
            ('Health & Wellness',  '#EF4444'),
            ('Social',             '#EC4899'),
            ('Evangelism',         '#8B5CF6'),
            ('Sabbath School',     '#F97316'),
            ('Prayer Meeting',     '#14B8A6'),
            ('Camp Meeting',       '#F43F5E'),
        ]
        created_count = 0
        for name, color in event_cats:
            _, created = EventCategory.objects.get_or_create(
                name=name, defaults={'color': color}
            )
            if created:
                created_count += 1
        self.stdout.write(self.style.SUCCESS(
            f'  ✓ Event categories   →  {created_count} created, {len(event_cats) - created_count} already existed'
        ))

    # ------------------------------------------------------------------ #
    #  Donation campaigns                                                  #
    # ------------------------------------------------------------------ #
    def _seed_donation_campaigns(self):
        campaigns = [
            {
                'title': 'General Tithe',
                'description': 'Support the general operations and ministry of GolaniSDA Church.',
                'is_default': True,
                'currency': 'TZS',
            },
            {
                'title': 'Building Fund',
                'description': 'Help us build and maintain our church facilities for the glory of God.',
                'goal_amount': 50_000_000,
                'currency': 'TZS',
            },
            {
                'title': 'Community Outreach',
                'description': 'Fund our community programs, charity work, and social welfare projects.',
                'currency': 'TZS',
            },
            {
                'title': 'Youth Ministry',
                'description': 'Support programs for our youth and young adults to grow in faith.',
                'currency': 'TZS',
            },
            {
                'title': 'Mission Fund',
                'description': 'Support local and international missionary work and evangelism efforts.',
                'currency': 'TZS',
            },
        ]
        created_count = 0
        for c in campaigns:
            _, created = DonationCampaign.objects.get_or_create(
                title=c['title'], defaults=c
            )
            if created:
                created_count += 1
        self.stdout.write(self.style.SUCCESS(
            f'  ✓ Donation campaigns →  {created_count} created, {len(campaigns) - created_count} already existed'
        ))

    # ------------------------------------------------------------------ #
    #  Announcements                                                       #
    # ------------------------------------------------------------------ #
    def _seed_announcements(self):
        admin = User.objects.filter(is_superuser=True).first()
        announcements = [
            {
                'title': 'Welcome to GolaniSDA Church Website!',
                'content': (
                    'We are thrilled to launch our new church website. '
                    'Stay connected for sermons, events, and church announcements. '
                    'God bless you!'
                ),
                'priority': 'high',
                'is_pinned': True,
            },
            {
                'title': 'Sabbath Service Every Saturday',
                'content': (
                    'Join us every Saturday for Sabbath School at 9:30 AM and '
                    'Divine Service at 11:00 AM. All are welcome!'
                ),
                'priority': 'normal',
                'is_pinned': False,
            },
        ]
        created_count = 0
        for a in announcements:
            _, created = Announcement.objects.get_or_create(
                title=a['title'],
                defaults={**a, 'author': admin}
            )
            if created:
                created_count += 1
        self.stdout.write(self.style.SUCCESS(
            f'  ✓ Announcements      →  {created_count} created, {len(announcements) - created_count} already existed'
        ))