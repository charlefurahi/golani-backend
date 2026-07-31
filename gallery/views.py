from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django_filters.rest_framework import DjangoFilterBackend
from .models import Album, AlbumCategory, Photo
from .serializers import AlbumSerializer, AlbumListSerializer, AlbumCategorySerializer, PhotoSerializer


class IsAdminOrReadOnly(IsAuthenticatedOrReadOnly):
    def has_permission(self, request, view):
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return True
        return request.user and request.user.is_staff


class AlbumCategoryViewSet(viewsets.ModelViewSet):
    queryset = AlbumCategory.objects.all()
    serializer_class = AlbumCategorySerializer
    permission_classes = [IsAdminOrReadOnly]


class AlbumViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'is_published']
    search_fields = ['title', 'description']
    ordering_fields = ['event_date', 'created_at']

    def get_queryset(self):
        qs = Album.objects.select_related('category').all()
        if not (self.request.user and self.request.user.is_staff):
            qs = qs.filter(is_published=True)
        # Filter by category slug
        category_slug = self.request.query_params.get('category_slug')
        if category_slug:
            qs = qs.filter(category__slug=category_slug)
        return qs

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return AlbumSerializer
        return AlbumListSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=['post'], parser_classes=[MultiPartParser, FormParser])
    def photos(self, request, pk=None):
        album = self.get_object()
        images = request.FILES.getlist('images', [])
        if not images:
            image = request.FILES.get('image')
            if image:
                images = [image]
        if not images:
            return Response({'error': 'No images provided'}, status=status.HTTP_400_BAD_REQUEST)

        created = []
        for img in images:
            photo = Photo.objects.create(
                album=album,
                image=img,
                caption=request.data.get('caption', ''),
                uploaded_by=request.user,
            )
            created.append(PhotoSerializer(photo, context={'request': request}).data)

        # Set cover if album has none
        if not album.cover_photo and created:
            first_photo = Photo.objects.filter(album=album).first()
            if first_photo:
                album.cover_photo = first_photo.image
                album.save(update_fields=['cover_photo'])

        return Response(created, status=status.HTTP_201_CREATED)


class PhotoViewSet(viewsets.ModelViewSet):
    queryset = Photo.objects.select_related('album')
    serializer_class = PhotoSerializer
    permission_classes = [IsAdminOrReadOnly]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['album']
