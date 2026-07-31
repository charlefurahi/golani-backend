from datetime import timedelta

from django.utils import timezone
from django.db import models
from rest_framework import viewsets, filters
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django_filters.rest_framework import DjangoFilterBackend

from .models import Announcement
from .serializers import AnnouncementSerializer


class IsAdminOrReadOnly(IsAuthenticatedOrReadOnly):
    def has_permission(self, request, view):
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return True
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_staff
        )


class AnnouncementPagination(PageNumberPagination):
    page_size = 12
    page_size_query_param = 'page_size'
    max_page_size = 100


class AnnouncementViewSet(viewsets.ModelViewSet):
    serializer_class   = AnnouncementSerializer
    permission_classes = [IsAdminOrReadOnly]
    pagination_class   = AnnouncementPagination
    parser_classes     = [MultiPartParser, FormParser, JSONParser]
    filter_backends    = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields   = ['priority', 'is_pinned', 'is_published']
    search_fields      = ['title', 'content']
    ordering_fields    = ['created_at', 'priority', 'announcement_date']
    ordering           = ['-is_pinned', '-created_at']

    def get_queryset(self):
        qs = Announcement.objects.select_related('author')
        is_staff = (
            self.request.user
            and self.request.user.is_authenticated
            and self.request.user.is_staff
        )
        if not is_staff:
            tomorrow = timezone.now().replace(
                hour=0, minute=0, second=0, microsecond=0
            ) + timedelta(days=1)
            qs = qs.filter(is_published=True).filter(
                models.Q(expire_date__isnull=True)
                | models.Q(expire_date__gte=tomorrow)
            )
        return qs

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
