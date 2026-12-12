import base64

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework import status
from rest_framework.test import APITestCase

from apps.content.models import ServiceSlide


class ServiceSlideTests(APITestCase):
    def setUp(self):
        staff = get_user_model().objects.create_user(
            username="content-manager", password="StrongPass!234", is_staff=True
        )
        self.client.force_authenticate(user=staff)
        self.slide = ServiceSlide.objects.create(
            title="Bienvenue Grâce Divine",
            description="Présentation du service",
        )

    def test_slide_list(self):
        response = self.client.get("/api/content/slides/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_slide_detail(self):
        response = self.client.get(f"/api/content/slides/{self.slide.pk}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_staff_can_create_slide(self):
        image = SimpleUploadedFile(
            "slide.png",
            base64.b64decode(
                "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGP4//8/AAX+Av4N70a4AAAAAElFTkSuQmCC"
            ),
            content_type="image/png",
        )
        response = self.client.post(
            "/api/content/slides/",
            {"title": "Nouveau slide", "description": "Description test", "image": image},
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
