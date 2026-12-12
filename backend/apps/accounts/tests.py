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

    def test_registration_rejects_short_password(self):
        response = self.client.post(
            reverse("register"),
            {"username": "weak-client", "email": "weak@example.com", "password": "123"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_login_returns_jwt_and_profile_requires_token(self):
        user = get_user_model().objects.create_user(
            username="login-user", email="login@example.com",
            password="A-Long-Unique-Password-2026!",
        )
        login = self.client.post(
            reverse("token_obtain_pair"),
            {"username": user.username, "password": "A-Long-Unique-Password-2026!"},
            format="json",
        )
        self.assertEqual(login.status_code, 200)
        self.assertIn("access", login.data)
        self.assertIn("refresh", login.data)

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        profile = self.client.get(reverse("profile"))
        self.assertEqual(profile.status_code, 200)
        self.assertEqual(profile.data["username"], user.username)
