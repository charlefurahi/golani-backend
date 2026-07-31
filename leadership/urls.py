from rest_framework.routers import DefaultRouter
from .views import ChurchLeaderViewSet, LeaderInquiryViewSet

router = DefaultRouter()
router.register(r'leaders',   ChurchLeaderViewSet,  basename='leadership')
router.register(r'inquiries', LeaderInquiryViewSet, basename='leader-inquiry')

urlpatterns = router.urls
