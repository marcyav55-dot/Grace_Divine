from decimal import Decimal

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from apps.services.models import Category, Product
from .models import Order


class OrderWriteProtectionTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="buyer", password="StrongPass!234"
        )
        self.category = Category.objects.create(name="Informatique", slug="informatique")
        self.product = Product.objects.create(
            name="Clavier", description="Clavier USB", price=Decimal("25.50"),
            category=self.category, is_service=False,
        )
        self.client.force_authenticate(user=self.user)

    def test_server_calculates_total_and_ignores_client_price_and_status(self):
        response = self.client.post(
            "/api/orders/",
            {
                "items": [{"product": self.product.pk, "quantity": 2}],
                "total_price": "0.01",
                "status": "paid",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        order = Order.objects.get(pk=response.data["id"])
        self.assertEqual(order.user, self.user)
        self.assertEqual(order.total_price, Decimal("51.00"))
        self.assertEqual(order.status, "pending")
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(response.data["lines"][0]["product_name"], "Clavier")

    def test_customer_cannot_change_order_after_creation(self):
        order = Order.objects.create(user=self.user, total_price=Decimal("1.00"))
        response = self.client.patch(
            f"/api/orders/{order.pk}/", {"status": "paid"}, format="json"
        )
        self.assertEqual(response.status_code, 405)

    def test_customer_cannot_view_another_users_orders(self):
        other = get_user_model().objects.create_user(
            username="other", password="StrongPass!234"
        )
        Order.objects.create(user=other, total_price=Decimal("10.00"))
        response = self.client.get("/api/orders/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 0)

    def test_order_rejects_services_and_missing_products(self):
        response = self.client.post(
            "/api/orders/",
            {"items": [{"product": 999999, "quantity": 1}]},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
