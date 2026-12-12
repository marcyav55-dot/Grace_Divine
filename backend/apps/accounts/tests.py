from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase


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
        created_user = get_user_model().objects.get(username="new-client")
        self.assertEqual(created_user.role, "client")
        self.assertFalse(created_user.is_staff)
        self.assertFalse(created_user.is_superuser)
