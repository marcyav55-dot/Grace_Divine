from rest_framework.test import APITestCase


class ContactApiTests(APITestCase):
    def test_contact_message_is_saved(self):
        response = self.client.post(
            "/api/contact/send/",
            {"nom": "Client test", "telephone": "+243 999 000 000", "message": "Demande de devis."},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["nom"], "Client test")

    def test_contact_message_rejects_invalid_phone_and_short_message(self):
        response = self.client.post(
            "/api/contact/send/",
            {"nom": "Client test", "telephone": "abc", "message": "x"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
