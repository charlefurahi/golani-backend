from django.core.mail import send_mail
from django.conf import settings
from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from accounts.models import NewsletterSubscriber
from .models import ContactMessage
from .serializers import ContactMessageSerializer, AdminContactMessageSerializer


class ContactThrottle(AnonRateThrottle):
    rate = '10/hour'


class ContactSendView(generics.CreateAPIView):
    serializer_class = ContactMessageSerializer
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ContactThrottle]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        msg = serializer.save(ip_address=request.META.get('REMOTE_ADDR'))

        # Notify church staff
        send_mail(
            subject=f"New Contact Message: {msg.get_subject_display()} from {msg.name}",
            message=f"Name: {msg.name}\nEmail: {msg.email}\nPhone: {msg.phone}\n\nMessage:\n{msg.message}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.EMAIL_HOST_USER or 'info@golanisda.org'],
            fail_silently=True,
        )
        # Auto-reply
        send_mail(
            subject="We received your message – GolaniSDA Church",
            message=f"Dear {msg.name},\n\nThank you for reaching out. We have received your message and will get back to you shortly.\n\nGod bless,\nGolaniSDA Church",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[msg.email],
            fail_silently=True,
        )
        return Response({'message': 'Your message has been sent. We will be in touch soon!'}, status=status.HTTP_201_CREATED)


class NewsletterSubscribeView(generics.GenericAPIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        email = request.data.get('email', '').lower().strip()
        if not email:
            return Response({'error': 'Email is required'}, status=status.HTTP_400_BAD_REQUEST)
        subscriber, created = NewsletterSubscriber.objects.get_or_create(email=email)
        if not subscriber.is_active:
            subscriber.is_active = True
            subscriber.save()
        return Response({'message': 'You are now subscribed to our newsletter!'})


class NewsletterUnsubscribeView(generics.GenericAPIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        email = request.data.get('email', '').lower().strip()
        NewsletterSubscriber.objects.filter(email=email).update(is_active=False)
        return Response({'message': 'You have been unsubscribed from our newsletter.'})


class AdminContactListView(generics.ListAPIView):
    queryset = ContactMessage.objects.all()
    serializer_class = AdminContactMessageSerializer
    permission_classes = [permissions.IsAdminUser]
    filterset_fields = ['status', 'subject']
    search_fields = ['name', 'email', 'message']


class AdminContactDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = ContactMessage.objects.all()
    serializer_class = AdminContactMessageSerializer
    permission_classes = [permissions.IsAdminUser]
