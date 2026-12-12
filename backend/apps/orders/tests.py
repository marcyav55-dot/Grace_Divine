from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase


class OrderWriteProtectionTests(APITestCase):
    def test_customer_cannot_submit_client_controlled_order_total_or_status(self):
        user = get_user_model().objects.create_user(
            username="buyer", password="StrongPass!234"
        )
        self.client.force_authenticate(user=user)
        response = self.client.post(
            "/api/orders/",
            {"total_price": "0.01", "status": "paid"},
            format="json",
        )
        self.assertEqual(response.status_code, 405)
