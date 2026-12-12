from rest_framework import serializers

from .models import Order


class OrderSerializer(serializers.ModelSerializer):
    """Expose les commandes sans rendre leurs champs métier modifiables."""

    class Meta:
        model = Order
        fields = "__all__"
        read_only_fields = ("user", "created_at", "status", "total_price")
