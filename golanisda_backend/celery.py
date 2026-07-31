"""
Celery configuration for GolaniSDA Church backend.
Reads broker/backend URL from Django settings (sourced from .env via python-decouple).
"""

import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'golanisda_backend.settings')

app = Celery('golanisda_backend')

# Use Django settings for all Celery config (prefixed with CELERY_)
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover tasks.py in all INSTALLED_APPS
app.autodiscover_tasks()


@app.task(bind=True, ignore_result=True)
def debug_task(self):
    """Health-check task — run with: celery -A golanisda_backend call golanisda_backend.celery.debug_task"""
    print(f'Request: {self.request!r}')
