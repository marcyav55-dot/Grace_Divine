from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import Category, Product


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

    def test_categories_and_products_are_publicly_readable(self):
        category = Category.objects.create(name="Informatique", slug="informatique")
        Product.objects.create(
            name="Souris", description="Souris USB", price="8.50",
            category=category, is_service=False,
        )
        categories = self.client.get("/api/services/categories/")
        products = self.client.get("/api/services/list/")
        self.assertEqual(categories.status_code, 200)
        self.assertEqual(products.status_code, 200)
        self.assertEqual(categories.data["results"][0]["slug"], "informatique")
        self.assertEqual(products.data["results"][0]["name"], "Souris")
