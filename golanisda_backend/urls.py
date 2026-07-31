from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

API = 'api/v1/'

urlpatterns = [
    # Django admin
    path('admin/', admin.site.urls),

    # Google OAuth2 Login (FREE — no payment needed)
    # Auto-provides:
    #   /social-auth/login/google-oauth2/    → send user to Google
    #   /social-auth/complete/google-oauth2/ → Google callback (add this as Authorized Redirect URI)
    path('social-auth/', include('social_django.urls', namespace='social')),

    # Auth (JWT login / register / refresh / logout)
    path(f'{API}auth/', include('accounts.urls')),

    # Church content
    path(f'{API}sermons/',       include('sermons.urls')),
    path(f'{API}events/',        include('events.urls')),
    path(f'{API}announcements/', include('announcements.urls')),
    path(f'{API}gallery/',       include('gallery.urls')),
    path(f'{API}donations/',     include('donations.urls')),
    path(f'{API}leadership/',    include('leadership.urls')),
    path(f'{API}contact/',       include('contact.urls')),

    # OpenAPI schema & docs
    path('api/schema/', SpectacularAPIView.as_view(),                         name='schema'),
    path('api/docs/',   SpectacularSwaggerView.as_view(url_name='schema'),    name='swagger-ui'),
    path('api/redoc/',  SpectacularRedocView.as_view(url_name='schema'),      name='redoc'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,  document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
