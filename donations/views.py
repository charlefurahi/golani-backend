from django.conf import settings
from django.core.mail import send_mail
from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import DonationCampaign, Donation
from .serializers import DonationCampaignSerializer, DonationSerializer, GiveSerializer


class DonationRootView(APIView):
    """
    GET  /api/v1/donations/  — list all donations (staff) or own donations (user)
    POST /api/v1/donations/  — submit a donation (public, alias for /give/)
    """
    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def get(self, request):
        if request.user.is_staff:
            qs = Donation.objects.select_related('campaign', 'user').all()
        else:
            qs = Donation.objects.filter(user=request.user)
        return Response(DonationSerializer(qs, many=True).data)

    def post(self, request):
        # Delegate to GiveView logic
        view = GiveView()
        view.request = request
        view.format_kwarg = getattr(self, 'format_kwarg', None)
        return view.post(request)


class CampaignListView(generics.ListAPIView):
    queryset = DonationCampaign.objects.filter(is_active=True)
    serializer_class = DonationCampaignSerializer
    permission_classes = [permissions.AllowAny]


class GiveView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = GiveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        campaign = data.get('campaign_id') or data.get('campaign')
        if not campaign:
            campaign = DonationCampaign.objects.filter(is_default=True).first()

        donation = Donation.objects.create(
            campaign=campaign,
            user=request.user if request.user.is_authenticated else None,
            first_name=data['first_name'],
            last_name=data['last_name'],
            email=data['email'],
            phone=data.get('phone', ''),
            is_anonymous=data.get('is_anonymous', False),
            amount=data['amount'],
            currency=data.get('currency', 'TZS'),
            payment_method=data['payment_method'],
            message=data.get('message', ''),
            status='pending',
        )

        # Stripe integration
        if data['payment_method'] == 'stripe' and data.get('stripe_token') and settings.STRIPE_SECRET_KEY:
            try:
                import stripe
                stripe.api_key = settings.STRIPE_SECRET_KEY
                intent = stripe.PaymentIntent.create(
                    amount=int(float(data['amount']) * 100),
                    currency=data.get('currency', 'usd').lower(),
                    receipt_email=data['email'],
                    metadata={'donation_id': str(donation.id)},
                )
                donation.stripe_payment_intent = intent['id']
                donation.status = 'completed'
                donation.save()
            except Exception as e:
                donation.status = 'failed'
                donation.save()
                return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        else:
            # For cash/bank/mpesa mark completed (manual confirmation in real flow)
            donation.status = 'completed'
            donation.save()

        # Send receipt email
        name = 'Anonymous' if donation.is_anonymous else f"{donation.first_name} {donation.last_name}"
        send_mail(
            subject='Thank You for Your Donation – GolaniSDA Church',
            message=f"Dear {name},\n\nThank you for your generous donation of {donation.currency} {donation.amount}.\n\nYour giving is making a difference in our community.\n\nGod bless you,\nGolaniSDA Church",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[donation.email],
            fail_silently=True,
        )

        return Response({
            'message': 'Donation received. Thank you!',
            'receipt': DonationSerializer(donation).data,
        }, status=status.HTTP_201_CREATED)


class DonationReceiptView(generics.RetrieveAPIView):
    queryset = Donation.objects.all()
    serializer_class = DonationSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'id'


class DonationHistoryView(generics.ListAPIView):
    serializer_class = DonationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Donation.objects.filter(user=self.request.user)


class AdminDonationListView(generics.ListAPIView):
    queryset = Donation.objects.select_related('campaign', 'user').all()
    serializer_class = DonationSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        qs = super().get_queryset()
        status_param = self.request.query_params.get('status')
        if status_param:
            qs = qs.filter(status=status_param)
        return qs
