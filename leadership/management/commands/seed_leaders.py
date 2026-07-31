"""
leadership/management/commands/seed_leaders.py
Run: python manage.py seed_leaders

Creates default church leaders: 1 Pastor, 5 Elders, 1 Treasurer, 1 Secretary.
Safe to run multiple times — uses get_or_create.
"""
from django.core.management.base import BaseCommand
from leadership.models import ChurchLeader


LEADERS = [
    # Pastor first
    {
        'full_name': 'Pastor John Mwangi',
        'role': 'pastor',
        'role_title': 'Senior Pastor',
        'bio': (
            'Pastor John Mwangi has faithfully served GolaniSDA Church for over '
            '15 years. He is passionate about biblical preaching, discipleship, '
            'and equipping the congregation to live out the Gospel every day.'
        ),
        'order': 1,
    },
    # 5 Elders
    {
        'full_name': 'Elder Samuel Karanja',
        'role': 'elder',
        'role_title': '1st Elder',
        'bio': (
            'Elder Samuel Karanja serves as the head elder, providing spiritual '
            'oversight and supporting the pastoral ministry of our church.'
        ),
        'order': 2,
    },
    {
        'full_name': 'Elder David Omondi',
        'role': 'elder',
        'role_title': '2nd Elder',
        'bio': (
            'Elder David Omondi is dedicated to nurturing the faith of church '
            'members and leading midweek Bible study programs.'
        ),
        'order': 3,
    },
    {
        'full_name': 'Elder Peter Kamau',
        'role': 'elder',
        'role_title': '3rd Elder',
        'bio': (
            'Elder Peter Kamau oversees the Sabbath school ministries and '
            'mentors young adults in the faith.'
        ),
        'order': 4,
    },
    {
        'full_name': 'Elder Joseph Mutua',
        'role': 'elder',
        'role_title': '4th Elder',
        'bio': (
            'Elder Joseph Mutua leads the community outreach and social welfare '
            'programs of GolaniSDA Church.'
        ),
        'order': 5,
    },
    {
        'full_name': 'Elder James Njoroge',
        'role': 'elder',
        'role_title': '5th Elder',
        'bio': (
            'Elder James Njoroge serves in the worship committee and coordinates '
            'special Sabbath programs and evangelistic meetings.'
        ),
        'order': 6,
    },
    # Treasurer
    {
        'full_name': 'Sis. Grace Wanjiku',
        'role': 'treasurer',
        'role_title': 'Church Treasurer',
        'bio': (
            'Sis. Grace Wanjiku brings integrity and diligence to the financial '
            'stewardship of GolaniSDA Church, ensuring accountability in all '
            'funds and offerings.'
        ),
        'order': 7,
    },
    # Secretary
    {
        'full_name': 'Sis. Mary Achieng',
        'role': 'secretary',
        'role_title': 'Church Secretary',
        'bio': (
            'Sis. Mary Achieng coordinates church communications, maintains '
            'records, and ensures smooth administrative operations of the church.'
        ),
        'order': 8,
    },
]


class Command(BaseCommand):
    help = 'Seed default church leaders (Pastor, 5 Elders, Treasurer, Secretary)'

    def handle(self, *args, **options):
        created_count = 0
        for data in LEADERS:
            obj, created = ChurchLeader.objects.get_or_create(
                full_name=data['full_name'],
                defaults=data,
            )
            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f'  Created: {obj}'))
            else:
                self.stdout.write(f'  Exists:  {obj}')

        self.stdout.write(
            self.style.SUCCESS(
                f'\nDone. {created_count} new leader(s) created, '
                f'{len(LEADERS) - created_count} already existed.'
            )
        )
