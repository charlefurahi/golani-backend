from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register('categories', views.AlbumCategoryViewSet, basename='album-category')
router.register('albums', views.AlbumViewSet, basename='album')
router.register('photos', views.PhotoViewSet, basename='photo')
urlpatterns = router.urls
