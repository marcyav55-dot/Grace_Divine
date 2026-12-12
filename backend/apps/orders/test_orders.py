from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.orders.models import Order
from apps.services.models import Category, Product

User = get_user_model()


class OrderTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="clientuser", email="client@example.com",
            password="clientpass123", role="client",
        )
        self.category = Category.objects.create(
            name="Accessoires commande", slug="accessoires-order-tests"
        )
        self.product = Product.objects.create(
            name="Clavier commande", description="Clavier USB",
            price=Decimal("150.00"), category=self.category, is_service=False,
        )
        self.client.force_authenticate(user=self.user)
        self.order_data = {
            "items": [{"product": self.product.pk, "quantity": 1}],
            "total_price": "0.01", "status": "paid",
        }

    def test_create_order(self):
        response = self.client.post(
            reverse("orders:order-list"), self.order_data, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        order = Order.objects.get(user=self.user)
        self.assertEqual(order.status, "pending")
        self.assertEqual(order.total_price, Decimal("150.00"))
        self.assertEqual(order.items.count(), 1)

    def test_order_requires_authentication(self):
        self.client.force_authenticate(user=None)
        response = self.client.post(
            reverse("orders:order-list"), self.order_data, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_customer_cannot_update_order_status(self):
        order = Order.objects.create(
            user=self.user, total_price=Decimal("100.00"), status="pending"
        )
        url = reverse("orders:order-detail", kwargs={"pk": order.pk})
        response = self.client.patch(url, {"status": "confirmed"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        order.refresh_from_db()
        self.assertEqual(order.status, "pending")

    def test_order_list_only_contains_current_users_orders(self):
        Order.objects.create(user=self.user, total_price=Decimal("100.00"), status="pending")
        Order.objects.create(user=self.user, total_price=Decimal("200.00"), status="confirmed")
        other = User.objects.create_user(
            username="other-order-user", email="other@example.com", password="pass"
        )
        Order.objects.create(user=other, total_price=Decimal("50.00"))
        response = self.client.get(reverse("orders:order-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_order_rejects_empty_items_and_ignores_client_total(self):
        invalid = self.client.post(
            reverse("orders:order-list"), {"items": []}, format="json"
        )
        self.assertEqual(invalid.status_code, status.HTTP_400_BAD_REQUEST)
        valid = self.client.post(
            reverse("orders:order-list"),
            {"items": [{"product": self.product.pk, "quantity": 2}], "total_price": "1.00"},
            format="json",
        )
        self.assertEqual(valid.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Decimal(valid.data["total_price"]), Decimal("300.00"))