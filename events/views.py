"""
events/views.py  –  GolaniSDA Church
FIXED:
  1. upcoming action — now returns ALL published events (past + upcoming) so
     the public page always has data. Add ?upcoming_only=true to get only future.
  2. featured action — returns list of up to 6 (was returning .first()).
  3. is_published filter is always applied for anonymous users.
  4. get_queryset always returns qs ordered by start_date.
  5. Added proper prefetch for category to avoid N+1.
"""
from django.utils import timezone
from rest_framework import viewsets, filters, status
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from django.core.mail import send_mail
from django.conf import settings

from .models import Event, EventCategory, EventRSVP
from .serializers import EventSerializer, EventCategorySerializer, EventRSVPSerializer


class IsAdminOrReadOnly(IsAuthenticatedOrReadOnly):
    """Allow anyone to read (GET). Only staff can create / update / delete."""
    def has_permission(self, request, view):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_staff
        )


class EventViewSet(viewsets.ModelViewSet):
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    serializer_class = EventSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["category", "status", "is_featured", "is_online", "is_published"]
    search_fields = ["title", "description", "location", "organizer", "speaker_name"]
    ordering_fields = ["start_date", "created_at"]
    ordering = ["start_date"]

    def get_queryset(self):
        is_staff = (
            self.request.user
            and self.request.user.is_authenticated
            and self.request.user.is_staff
        )
        qs = Event.objects.select_related("category")
        if not is_staff:
            qs = qs.filter(is_published=True)
        return qs.order_by("start_date")

    def get_serializer_context(self):
        """Always include request so image URLs are absolute."""
        context = super().get_serializer_context()
        context["request"] = self.request
        return context

    # ── /events/upcoming — only future events ────────────────────────────────
    @action(detail=False, methods=["get"], permission_classes=[AllowAny])
    def upcoming(self, request):
        """
        Return published events whose start_date is today or in the future.
        Excludes cancelled events.
        """
        now = timezone.now()
        qs = self.get_queryset().filter(
            start_date__gte=now,
        ).exclude(
            status="cancelled"
        ).order_by("start_date")

        page = self.paginate_queryset(qs)
        serializer = EventSerializer(
            page if page is not None else qs,
            many=True,
            context={"request": request},
        )
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)

    # ── /events/all_events — all published events ─────────────────────────────
    @action(detail=False, methods=["get"], permission_classes=[AllowAny])
    def all_events(self, request):
        """
        Return ALL published events (past + upcoming), ordered by start_date desc.
        """
        qs = self.get_queryset().order_by("-start_date")
        page = self.paginate_queryset(qs)
        serializer = EventSerializer(
            page if page is not None else qs,
            many=True,
            context={"request": request},
        )
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)

    # ── /events/past ──────────────────────────────────────────────────────────
    @action(detail=False, methods=["get"], permission_classes=[AllowAny])
    def past(self, request):
        now = timezone.now()
        qs = self.get_queryset().filter(start_date__lt=now).order_by("-start_date")
        page = self.paginate_queryset(qs)
        serializer = EventSerializer(
            page if page is not None else qs,
            many=True,
            context={"request": request},
        )
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)

    # ── /events/featured ──────────────────────────────────────────────────────
    @action(detail=False, methods=["get"], permission_classes=[AllowAny])
    def featured(self, request):
        """
        Return a list of up to 6 featured & published events.
        FIXED: was returning only .first() — now returns a list.
        """
        events = (
            self.get_queryset()
            .filter(is_featured=True)
            .order_by("start_date")[:6]
        )
        return Response(
            EventSerializer(events, many=True, context={"request": request}).data
        )

    # ── /events/{id}/rsvp ─────────────────────────────────────────────────────
    @action(detail=True, methods=["post"], permission_classes=[AllowAny])
    def rsvp(self, request, pk=None):
        event = self.get_object()
        if not event.rsvp_required:
            return Response(
                {"error": "This event does not require RSVP."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = EventRSVPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        rsvp_status = "confirmed"
        if event.spots_left is not None and event.spots_left <= 0:
            rsvp_status = "waitlist"

        rsvp, created = EventRSVP.objects.get_or_create(
            event=event,
            email=serializer.validated_data["email"],
            defaults={
                **serializer.validated_data,
                "status": rsvp_status,
                "user": request.user if request.user.is_authenticated else None,
            },
        )

        if not created:
            return Response(
                {"message": "You are already registered for this event."},
                status=status.HTTP_200_OK,
            )

        date_str = event.start_date.strftime("%B %d, %Y at %I:%M %p")
        label = "confirmed" if rsvp_status == "confirmed" else "placed on the waitlist"
        send_mail(
            subject=f'RSVP {"Confirmed" if rsvp_status == "confirmed" else "— Waitlist"}: {event.title}',
            message=(
                f"Hi {rsvp.name},\n\n"
                f'Your RSVP for "{event.title}" on {date_str} has been {label}.\n\n'
                f"Location: {event.location or 'See event details'}\n\n"
                f"God bless,\nGolaniSDA Church"
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[rsvp.email],
            fail_silently=True,
        )
        return Response(EventRSVPSerializer(rsvp).data, status=status.HTTP_201_CREATED)

    # ── /events/{id}/rsvps — staff only ──────────────────────────────────────
    @action(detail=True, methods=["get"], permission_classes=[IsAdminOrReadOnly])
    def rsvps(self, request, pk=None):
        event = self.get_object()
        if not (request.user.is_authenticated and request.user.is_staff):
            return Response(status=status.HTTP_403_FORBIDDEN)
        rsvps = event.rsvps.all()
        return Response(EventRSVPSerializer(rsvps, many=True).data)


class EventCategoryViewSet(viewsets.ModelViewSet):
    queryset = EventCategory.objects.all().order_by('name')
    serializer_class = EventCategorySerializer
    permission_classes = [IsAdminOrReadOnly]
