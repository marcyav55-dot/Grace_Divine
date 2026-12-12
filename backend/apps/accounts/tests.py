from rest_framework.test import APITestCase
from django.urls import reverse


class RegistrationSecurityTests(APITestCase):
    def test_public_registration_cannot_assign_admin_role(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "new-client",
                "email": "client@example.com",
                "password": "StrongPass!234",
                "role": "admin",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["role"], "client")
