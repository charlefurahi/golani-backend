from django.urls import path
from . import views

urlpatterns = [
    # Frontend calls GET /donations/campaigns/ — ✅ exists
    path('campaigns/', views.CampaignListView.as_view()),

    # Frontend calls POST /donations/ (create donation) — was only /give/
    # Add root path: GET=list, POST=create
    path('', views.DonationRootView.as_view()),

    # Keep original endpoints
    path('give/', views.GiveView.as_view()),
    path('receipt/<uuid:id>/', views.DonationReceiptView.as_view()),
    path('history/', views.DonationHistoryView.as_view()),
    path('admin-list/', views.AdminDonationListView.as_view()),
]
