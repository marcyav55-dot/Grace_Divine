from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase


class ContentPermissionsTests(APITestCase):
    def test_authenticated_non_staff_user_cannot_modify_slides(self):
        user = get_user_model().objects.create_user(
            username="reader", password="StrongPass!234"
        )
        self.client.force_authenticate(user=user)
        response = self.client.post(
            "/api/content/slides/",
            {"title": "Slide", "description": "Test"},
            format="json",
        )
        self.assertEqual(response.status_code, 403)

    def test_authenticated_non_staff_user_cannot_create_articles(self):
        user = get_user_model().objects.create_user(
            username="reader2", password="StrongPass!234"
        )
        self.client.force_authenticate(user=user)
        response = self.client.post(
            "/api/content/articles/",
            {"title": "Article", "content": "Test"},
            format="json",
        )
        self.assertEqual(response.status_code, 403)

    def test_public_push_subscription_cannot_list_or_delete_subscriptions(self):
        create = self.client.post(
            "/api/content/push-subscriptions/",
            {
                "endpoint": "https://push.example.test/subscription/unique",
                "p256dh": "public-key",
                "auth": "auth-secret",
            },
            format="json",
        )
        self.assertEqual(create.status_code, 201)

        listing = self.client.get("/api/content/push-subscriptions/")
        self.assertEqual(listing.status_code, 405)

        delete = self.client.delete(
            "/api/content/push-subscriptions/1/"
        )
        self.assertEqual(delete.status_code, 405)
