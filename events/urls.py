from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register('categories', views.EventCategoryViewSet, basename='event-category')
router.register('', views.EventViewSet, basename='event')

urlpatterns = router.urls
