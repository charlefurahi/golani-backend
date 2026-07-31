from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    path('register/', views.RegisterView.as_view()),
    path('login/', views.LoginView.as_view()),
    path('logout/', views.LogoutView.as_view()),
    path('token/refresh/', TokenRefreshView.as_view()),
    # Keep old path for compatibility
    path('refresh/', TokenRefreshView.as_view()),
    path('me/', views.MeView.as_view()),
    path('profile/', views.MeView.as_view()),
    path('change-password/', views.ChangePasswordView.as_view()),
    path('forgot-password/', views.ForgotPasswordView.as_view()),
    path('password-reset/', views.ForgotPasswordView.as_view()),
    path('reset-password/', views.ResetPasswordView.as_view()),
    path('password-reset/confirm/', views.ResetPasswordView.as_view()),
    # Admin user management
    path('users/', views.AdminUserListView.as_view()),
    path('users/<int:pk>/', views.AdminUserDetailView.as_view()),
    # Newsletter
    path('newsletter/subscribe/', views.NewsletterSubscribeView.as_view()),
    path('newsletter/unsubscribe/', views.NewsletterUnsubscribeView.as_view()),
]
