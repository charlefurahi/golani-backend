from django.urls import path
from . import views

urlpatterns = [
    path('', views.ContactSendView.as_view()),
    path('newsletter/subscribe/', views.NewsletterSubscribeView.as_view()),
    path('newsletter/unsubscribe/', views.NewsletterUnsubscribeView.as_view()),
    path('admin/', views.AdminContactListView.as_view()),
    path('admin/<int:pk>/', views.AdminContactDetailView.as_view()),
]
