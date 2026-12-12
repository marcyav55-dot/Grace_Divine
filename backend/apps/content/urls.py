from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import ServiceSlideViewSet, ArticleViewSet, PushSubscriptionViewSet
from .push_config import push_public_config

router = DefaultRouter()
router.register(r'slides', ServiceSlideViewSet, basename='slide')       # /api/content/slides/
router.register(r'articles', ArticleViewSet, basename='article')          # /api/content/articles/
router.register(r'push-subscriptions', PushSubscriptionViewSet)  # /api/content/push-subscriptions/

urlpatterns = [path('push-config/', push_public_config, name='push-config')] + router.urls
