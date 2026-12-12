import base64

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework import status
from rest_framework.test import APITestCase

from apps.services.models import Category, Product

User = get_user_model()
PNG_BYTES = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGP4//8/AAX+Av4N70a4AAAAAElFTkSuQmCC"
)


def uploaded_test_image():
    return SimpleUploadedFile("test.png", PNG_BYTES, content_type="image/png")


class CategoryTests(APITestCase):
    def setUp(self):
        self.staff = User.objects.create_user(
            username="category-manager", password="StrongPass!234", is_staff=True
        )
        self.client.force_authenticate(user=self.staff)
        self.category_data = {"name": "Forage", "slug": "forage-api-test"}

    def test_create_category(self):
        response = self.client.post(
            "/api/services/categories/", self.category_data, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Category.objects.filter(name="Forage").exists())

    def test_create_category_duplicate_slug(self):
        Category.objects.create(name="Forage exist", slug="forage-api-test")
        response = self.client.post(
            "/api/services/categories/", self.category_data, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_category_list_is_public(self):
        Category.objects.create(name="Forage", slug="forage-list-test")
        self.client.force_authenticate(user=None)
        response = self.client.get("/api/services/categories/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("forage-list-test", [item["slug"] for item in response.data])


class ProductTests(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(
            name="Forage Test", slug="forage-product-test"
        )
        self.staff = User.objects.create_user(
            username="product-manager", password="StrongPass!234", is_staff=True
        )
        self.client.force_authenticate(user=self.staff)
        self.product_data = {
            "name": "Forage professionnel",
            "description": "Service de forage de puits",
            "price": "150.00",
            "category_id": str(self.category.pk),
            "is_service": "true",
            "image": uploaded_test_image(),
        }

    def test_create_product(self):
        response = self.client.post(
            "/api/services/list/", self.product_data, format="multipart"
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        product = Product.objects.get(name="Forage professionnel")
        self.assertEqual(product.category, self.category)
        self.assertTrue(product.is_service)

    def test_product_price_validation(self):
        invalid_data = self.product_data.copy()
        invalid_data["price"] = "invalid"
        response = self.client.post(
            "/api/services/list/", invalid_data, format="multipart"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_product_list_filtered_by_category(self):
        category2 = Category.objects.create(name="Entretien Test", slug="entretien-product-test")
        Product.objects.create(
            name="Forage pro", description="Forage", price="100.00",
            category=self.category, is_service=True,
        )
        Product.objects.create(
            name="Entretien pro", description="Entretien", price="200.00",
            category=category2, is_service=False,
        )
        self.client.force_authenticate(user=None)
        response = self.client.get(
            "/api/services/list/", {"category": self.category.pk}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["name"], "Forage pro")
