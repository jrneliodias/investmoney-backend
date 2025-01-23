from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from django.contrib.auth.models import Group


class PublicAssignorCreateViewTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        Group.objects.create(name='assignor')

        self.valid_payload = {
            "fantasy_name": "Test Company",
            "social_reason": "Test Company LTDA",
            "cnpj": "66417020000170",
            "phone": "11999999999",
            "email": "company@test.com",
            "username": "testcompany",
            "password": "testpass123",
            "responsible_name": "John Doe",
            "responsible_email": "john@test.com",
            "responsible_phone": "11988888888",
            "address": {
                "street": "Tv Curuzu 1810",
                "number": 345,
                "city": "São Paulo",
                "state": "SP",
                "country": "BR",
                "postal_code": "01000000"
            }
        }

    def test_create_assignor_success(self):
        response = self.client.post(
            reverse('public-assignor-create'),
            self.valid_payload,
            format='json'
        )
        print(response.data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('id', response.data)
        self.assertEqual(
            response.data['fantasy_name'], self.valid_payload['fantasy_name'])

    def test_create_assignor_invalid_data(self):
        invalid_payload = self.valid_payload.copy()
        invalid_payload.pop('cnpj')

        response = self.client.post(
            reverse('public-assignor-create'),
            invalid_payload,
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
