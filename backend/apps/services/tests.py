import base64

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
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

    def test_staff_can_create_product_with_category_id(self):
        category = Category.objects.create(name="Accessoires", slug="accessoires")
        staff = get_user_model().objects.create_user(
            username="catalog-admin", password="StrongPass!234", is_staff=True
        )
        image = SimpleUploadedFile(
            "pixel.png",
            base64.b64decode(
                "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGP4//8/AAX+Av4N70a4AAAAAElFTkSuQmCC"
            ),
            content_type="image/png",
        )
        self.client.force_authenticate(user=staff)
        response = self.client.post(
            "/api/services/list/",
            {
                "name": "Sacoche",
                "description": "Sacoche ordinateur",
                "price": "30.00",
                "category_id": str(category.pk),
                "is_service": "false",
                "image": image,
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data["category"]["slug"], "accessoires")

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
        self.assertIn("informatique", [item["slug"] for item in categories.data])
        self.assertIn("Souris", [item["name"] for item in products.data])
