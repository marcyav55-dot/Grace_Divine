from decimal import Decimal

from django.db import transaction
from rest_framework import serializers

from apps.services.models import Product
from .models import Order, OrderItem


class OrderItemInputSerializer(serializers.Serializer):
    product = serializers.IntegerField(min_value=1)
    quantity = serializers.IntegerField(min_value=1, max_value=100)


class OrderItemSerializer(serializers.ModelSerializer):
    line_total = serializers.DecimalField(
        max_digits=12, decimal_places=2, read_only=True
    )

    class Meta:
        model = OrderItem
        fields = ("id", "product", "product_name", "unit_price", "quantity", "line_total")


class OrderSerializer(serializers.ModelSerializer):
    """Accepte uniquement des identifiants et quantités ; prix et statut serveur."""

    items = OrderItemInputSerializer(many=True, write_only=True)
    lines = OrderItemSerializer(source="items", many=True, read_only=True)

    class Meta:
        model = Order
        fields = ("id", "created_at", "status", "total_price", "items", "lines")
        read_only_fields = ("id", "created_at", "status", "total_price", "lines")

    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError("Une commande doit contenir au moins un produit.")
        product_ids = [item["product"] for item in items]
        if len(product_ids) != len(set(product_ids)):
            raise serializers.ValidationError("Un produit ne peut apparaître qu'une seule fois.")
        return items

    @transaction.atomic
    def create(self, validated_data):
        requested_items = validated_data.pop("items")
        product_ids = [item["product"] for item in requested_items]
        products = {
            product.pk: product
            for product in Product.objects.select_for_update().filter(
                pk__in=product_ids, is_service=False
            )
        }
        if len(products) != len(product_ids):
            raise serializers.ValidationError(
                {"items": "Un ou plusieurs produits sont introuvables ou non achetables."}
            )

        total = Decimal("0.00")
        lines = []
        for requested in requested_items:
            product = products[requested["product"]]
            quantity = requested["quantity"]
            unit_price = product.price
            total += unit_price * quantity
            lines.append(
                OrderItem(
                    order=order,
                    product=product,
                    product_name=product.name,
                    unit_price=unit_price,
                    quantity=quantity,
                )
            )
        total = total.quantize(Decimal("0.01"))
        if total > Decimal("99999999.99"):
            raise serializers.ValidationError({"items": "Le montant total dépasse la limite autorisée."})

        order = Order.objects.create(
            user=self.context["request"].user,
            total_price=total,
        )
        for line in lines:
            line.order = order
        OrderItem.objects.bulk_create(lines)
        return order
