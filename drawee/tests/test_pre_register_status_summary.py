from rest_framework.test import APITestCase
from django.urls import reverse
from drawee.models import PreRegister


class PreRegisterStatusCountViewTest(APITestCase):

    def setUp(self):
        # Create some PreRegister instances with different statuses
        PreRegister.objects.create(
            name="John Doe", email="john@example.com", cpf="12345678901", status="pending")
        PreRegister.objects.create(
            name="Jane Doe", email="jane@example.com", cpf="23456789012", status="registred")
        PreRegister.objects.create(
            name="Mike Smith", email="mike@example.com", cpf="34567890123", status="rejected")

    def test_get_pre_register_status_count(self):
        url = reverse('pre-register-status-summary')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        # Expected output: {'pending': 1, 'registred': 1, 'rejected': 1}
        self.assertEqual(response.json(), {
            'pending': 1,
            'registred': 1,
            'rejected': 1,
            'total': 3
        })
