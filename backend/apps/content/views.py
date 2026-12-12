from rest_framework import mixins, permissions, viewsets
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from core.permissions import IsStaffOrReadOnly
from .models import Article, PushSubscription, ServiceSlide
from .serializers import (
    ArticleSerializer,
    PushSubscriptionSerializer,
    ServiceSlideSerializer,
)


class ServiceSlideViewSet(viewsets.ModelViewSet):
    """Lecture publique des slides actifs ; gestion réservée au personnel."""

    serializer_class = ServiceSlideSerializer
    permission_classes = [IsStaffOrReadOnly]

    def get_queryset(self):
        queryset = ServiceSlide.objects.all()
        if self.request.user.is_staff:
            return queryset
        return queryset.filter(is_active=True)


class ArticleViewSet(viewsets.ModelViewSet):
    """Lecture publique des articles publiés ; gestion réservée au personnel."""

    serializer_class = ArticleSerializer
    lookup_field = "slug"
    permission_classes = [IsStaffOrReadOnly]

    def get_queryset(self):
        queryset = Article.objects.all()
        if self.request.user.is_staff:
            return queryset
        return queryset.filter(is_published=True)


class PushSubscriptionViewSet(
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    """Autorise l'inscription push publique, sans exposer les abonnements."""

    queryset = PushSubscription.objects.all()
    serializer_class = PushSubscriptionSerializer
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "push_subscriptions"

    def create(self, request, *args, **kwargs):
        endpoint = request.data.get("endpoint")
        if endpoint and PushSubscription.objects.filter(endpoint=endpoint).exists():
            # Ne pas renvoyer les clés d'authentification d'un abonnement existant.
            return Response({"detail": "Subscription already exists."}, status=200)
        return super().create(request, *args, **kwargs)
