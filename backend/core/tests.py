from rest_framework.test import APITestCase


class HealthApiTests(APITestCase):
    def test_health_endpoint_checks_database(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, {"status": "ok", "database": "ok"})
