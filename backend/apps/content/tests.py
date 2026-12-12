from django.contrib.auth import get_user_model
from django.test import override_settings
from rest_framework.test import APITestCase

from .models import Article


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

    def test_public_api_only_lists_published_articles(self):
        Article.objects.create(title="Brouillon", slug="brouillon", content="Privé")
        Article.objects.create(
            title="Publié", slug="publie", content="Public", is_published=True
        )
        response = self.client.get("/api/content/articles/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([article["slug"] for article in response.data], ["publie"])

    @override_settings(VAPID_PUBLIC_KEY='public-test-key')
    def test_public_push_config_returns_configured_key(self):
        response = self.client.get('/api/content/push-config/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['vapid_public_key'], 'public-test-key')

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
        self.assertNotIn("p256dh", create.data)
        self.assertNotIn("auth", create.data)

        listing = self.client.get("/api/content/push-subscriptions/")
        self.assertEqual(listing.status_code, 405)
        delete = self.client.delete("/api/content/push-subscriptions/1/")
        self.assertEqual(delete.status_code, 405)
