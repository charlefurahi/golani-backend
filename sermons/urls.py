"""
sermons/urls.py  –  GolaniSDA Church

BUG FIX: Previously the SermonViewSet was registered under r"sermons" which,
when included at api/sermons/, produced the double URL /api/sermons/sermons/.
Fixed to register at r"" so it correctly resolves to /api/sermons/.

Endpoints:
  GET  /api/sermons/              – list all published sermons (paginated)
  GET  /api/sermons/<id>/         – sermon detail (increments view count)
  GET  /api/sermons/featured/     – up to 6 featured sermons
  GET  /api/sermons/topics/       – available category choices
  GET  /api/sermons/categories/   – sermon category list
  GET  /api/sermons/speakers/     – speaker list
"""
from django.urls import path
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()

# FIX: was r"sermons" — caused /api/sermons/sermons/ double path
router.register(r"", views.SermonViewSet, basename="sermon")
router.register(r"categories", views.SermonCategoryViewSet, basename="sermon-category")
router.register(r"speakers", views.SpeakerViewSet, basename="speaker")

urlpatterns = router.urls
