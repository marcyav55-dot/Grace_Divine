from django.urls import path
from rest_framework.routers import DefaultRouter

from .push_config import push_public_config
from .views import ArticleViewSet, PushSubscriptionViewSet, ServiceSlideViewSet

router = DefaultRouter()
router.register(r"slides", ServiceSlideViewSet, basename="serviceslide")
router.register(r"articles", ArticleViewSet, basename="article")
router.register(r"push-subscriptions", PushSubscriptionViewSet, basename="push-subscription")

urlpatterns = [path("push-config/", push_public_config, name="push-config")] + router.urls
