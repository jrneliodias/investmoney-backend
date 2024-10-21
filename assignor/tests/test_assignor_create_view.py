from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from drawee.models import Address
from assignor.models import Assignor
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from django.test import TestCase


class AssignorCreateListViewTest(APITestCase):
    def setUp(self):
        self.client = APIClient()
        # Authenticate the client using force_authenticate

        self.user = User.objects.create_user(
            username='jrneliodias', password='admin@2024')
        refresh = RefreshToken.for_user(self.user)
        self.access_token = str(refresh.access_token)

        # Authenticate the client using the JWT token
        self.client.credentials(
            HTTP_AUTHORIZATION='Bearer ' + self.access_token)

        self.valid_assignor_payload = {
            "fantasy_name": "Invest Money",
            "social_reason": "Invest Money",
            "cnpj": "15436940000448",
            "phone": "11987654321",
            "email": "u2R3M@example.com",
            "address": {
                "street": "Tv Curuzu 1810",
                "number": 345,
                "city": "São Paulo",
                "state": "SP",
                "country": "BR",
                "postal_code": "01000000"
            }
        }

        self.invalid_assignor_payload = {
            "fantasy_name": "",
            "social_reason": "",
            "cnpj": "12.345.678/0001-95",
            "address": {
                "street": "Tv Curuzu 1810",
                "number": 345,
                "city": "São Paulo",
                "state": "SP",
                "country": "BR",
                "postal_code": "01000000"
            },
            "phone": "",
            "email": "testcompany@example.com"
        }

    def test_create_assignor_success(self):
        """
        Ensure an Assignor can be created successfully with valid data.
        """
        response = self.client.post(
            # Replace with your actual route name
            reverse('assignor-create-list'),
            self.valid_assignor_payload, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Assignor.objects.count(), 1)
        self.assertEqual(Assignor.objects.get().fantasy_name, "Invest Money")

    def test_create_assignor_invalid(self):
        """
        Ensure that creating an Assignor with invalid data fails.
        """
        response = self.client.post(
            # Replace with your actual route name
            reverse('assignor-create-list'),
            self.invalid_assignor_payload, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('fantasy_name', response.data)
        self.assertIn('phone', response.data)
