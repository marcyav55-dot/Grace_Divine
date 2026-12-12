from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase


class ProductPermissionsTests(APITestCase):
    def test_anonymous_user_cannot_create_product(self):
        response = self.client.post(
            "/api/services/list/",
            {"name": "Produit test", "description": "Test", "price": "10.00"},
            format="json",
        )
        self.assertIn(response.status_code, (401, 403))

    def test_non_staff_user_cannot_create_product(self):
        user = get_user_model().objects.create_user(
            username="customer", password="StrongPass!234"
        )
        self.client.force_authenticate(user=user)
        response = self.client.post(
            "/api/services/list/",
            {"name": "Produit test", "description": "Test", "price": "10.00"},
            format="json",
        )
        self.assertEqual(response.status_code, 403)
