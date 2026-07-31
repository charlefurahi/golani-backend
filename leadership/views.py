from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.permissions import IsAuthenticatedOrReadOnly, AllowAny

from .models import ChurchLeader, LeaderInquiry
from .serializers import ChurchLeaderSerializer, LeaderInquirySerializer


class IsAdminOrReadOnly(IsAuthenticatedOrReadOnly):
    def has_permission(self, request, view):
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return True
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_staff
        )


class ChurchLeaderViewSet(viewsets.ModelViewSet):
    serializer_class   = ChurchLeaderSerializer
    permission_classes = [IsAdminOrReadOnly]
    parser_classes     = [MultiPartParser, FormParser, JSONParser]
    filter_backends    = [filters.SearchFilter, filters.OrderingFilter]
    search_fields      = ['full_name', 'role', 'role_title', 'bio']
    ordering_fields    = ['order', 'role', 'full_name']
    ordering           = ['order', 'role', 'full_name']

    def get_queryset(self):
        is_staff = (
            self.request.user
            and self.request.user.is_authenticated
            and self.request.user.is_staff
        )
        qs = ChurchLeader.objects.all()
        if not is_staff:
            qs = qs.filter(is_active=True)

        # Optional ?role= filter
        role = self.request.query_params.get('role', '').strip()
        if role:
            qs = qs.filter(role__iexact=role)

        return qs

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


class LeaderInquiryViewSet(viewsets.ModelViewSet):
    """
    POST /api/v1/leadership/inquiries/   — public (submit inquiry)
    GET  /api/v1/leadership/inquiries/   — staff only (list all)
    PATCH/DELETE                         — staff only
    """
    serializer_class   = LeaderInquirySerializer
    parser_classes     = [JSONParser, FormParser]

    def get_permissions(self):
        if self.action == 'create':
            return [AllowAny()]
        return [IsAdminOrReadOnly()]

    def get_queryset(self):
        return LeaderInquiry.objects.all()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {'detail': 'Your inquiry has been submitted. We will be in touch soon.'},
            status=status.HTTP_201_CREATED
        )
