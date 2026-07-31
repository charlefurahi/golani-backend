"""
sermons/views.py  –  GolaniSDA Church

FIXES & IMPROVEMENTS:
  1. Added 'category' to filterset_fields so ?category=faith works via DRF
     filter backend (previously only the custom ?topic= param worked).
  2. Cleaner is_staff / published check: use request.user.is_authenticated
     instead of relying on AnonymousUser truthiness.
  3. Serializer context always passed to ensure absolute media URLs are built.
  4. featured and topics actions include serializer context for media URLs.
"""
from rest_framework import viewsets, filters, status
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q

from .models import Sermon, SermonCategory, Speaker
from .serializers import SermonSerializer, SermonCategorySerializer, SpeakerSerializer


class IsAdminOrReadOnly(IsAuthenticatedOrReadOnly):
    """Allow safe methods for everyone; write access for staff only."""
    def has_permission(self, request, view):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        return bool(request.user and request.user.is_authenticated and request.user.is_staff)


class SermonViewSet(viewsets.ModelViewSet):
    serializer_class = SermonSerializer
    permission_classes = [IsAdminOrReadOnly]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    # FIX: added 'category' so ?category=faith works via DRF filter backend
    filterset_fields = ["is_featured", "is_published", "category"]
    search_fields = ["title", "description", "scripture", "speaker", "tags"]
    ordering_fields = ["preach_date", "sermon_date", "views_count", "created_at"]
    ordering = ["-preach_date"]

    def get_queryset(self):
        # FIX: use is_authenticated for a clear, reliable check
        is_staff = (
            self.request.user
            and self.request.user.is_authenticated
            and self.request.user.is_staff
        )
        qs = Sermon.objects.all()

        if not is_staff:
            qs = qs.filter(is_published=True)

        # ?search= — broad text match
        search = self.request.query_params.get("search", "").strip()
        if search:
            qs = qs.filter(
                Q(title__icontains=search)
                | Q(description__icontains=search)
                | Q(speaker__icontains=search)
                | Q(scripture__icontains=search)
                | Q(tags__icontains=search)
            )

        # ?topic= — category value match (kept for backwards compatibility)
        topic = self.request.query_params.get("topic", "").strip()
        if topic:
            qs = qs.filter(category__iexact=topic)

        # ?speaker= — partial speaker name match
        speaker = self.request.query_params.get("speaker", "").strip()
        if speaker:
            qs = qs.filter(speaker__icontains=speaker)

        return qs.distinct()

    def get_serializer_context(self):
        """Always include request so media files build as absolute URLs."""
        context = super().get_serializer_context()
        context["request"] = self.request
        return context

    def retrieve(self, request, *args, **kwargs):
        """Increment view count on detail fetch."""
        instance = self.get_object()
        instance.views_count += 1
        instance.save(update_fields=["views_count"])
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    @action(detail=False, methods=["get"], permission_classes=[AllowAny])
    def featured(self, request):
        """Return up to 6 featured sermons: GET /api/sermons/featured"""
        sermons = self.get_queryset().filter(is_featured=True)[:6]
        return Response(
            SermonSerializer(sermons, many=True, context={"request": request}).data
        )

    @action(detail=False, methods=["get"], permission_classes=[AllowAny])
    def topics(self, request):
        """Return all available category choices: GET /api/sermons/topics"""
        choices = [{"value": v, "label": l} for v, l in Sermon.CATEGORY_CHOICES]
        return Response(choices)



    @action(detail=True, methods=["post"], permission_classes=[AllowAny], url_path="view")
    def increment_view(self, request, pk=None):
        """Increment view count: POST /api/sermons/{id}/view/"""
        try:
            instance = self.get_object()
            instance.views_count += 1
            instance.save(update_fields=["views_count"])
            return Response({"views_count": instance.views_count})
        except Exception:
            return Response({"detail": "ok"})

class SermonCategoryViewSet(viewsets.ModelViewSet):
    queryset = SermonCategory.objects.all()
    serializer_class = SermonCategorySerializer
    permission_classes = [IsAdminOrReadOnly]


class SpeakerViewSet(viewsets.ModelViewSet):
    queryset = Speaker.objects.all()
    serializer_class = SpeakerSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [filters.SearchFilter]
    search_fields = ["first_name", "last_name", "title"]
