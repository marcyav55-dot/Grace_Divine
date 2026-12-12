from rest_framework import serializers

from .models import ServiceSlide, Article, PushSubscription


class ServiceSlideSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceSlide
        fields = "__all__"
        read_only_fields = ("id", "created_at")


class ArticleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Article
        fields = (
            "id", "title", "slug", "excerpt", "content", "image",
            "author", "is_published", "created_at", "published_at",
        )
        read_only_fields = ("id", "created_at", "published_at")


class PushSubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PushSubscription
        fields = ("id", "endpoint", "p256dh", "auth")
        read_only_fields = ("id",)
        extra_kwargs = {
            "p256dh": {"write_only": True},
            "auth": {"write_only": True},
        }
