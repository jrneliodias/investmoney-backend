from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from drawee.models import Address
from assignor.models import Assignor
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from django.test import TestCase


class AssignorUpdateListViewTest(APITestCase):
    """
    Ensure an Assignor can be updated successfully with valid data.
    """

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

        self.address = Address.objects.create(
            street="Test Street",
            number="123",
            city="Test City",
            state="SP",
            country="Test Country",
            postal_code="12345678"
        )

        self.assignor = Assignor.objects.create(
            fantasy_name="Invest Money",
            social_reason="Invest Money",
            cnpj="15436940000448",
            address=self.address,
            phone="11987654321",
            email="u2R3M@example.com"
        )

        # Valid update payload
        self.valid_update_payload = {
            "fantasy_name": "Updated Invest Money",
            "social_reason": "Updated Invest Money",
            "cnpj": "15436940000448",
            "address": {
                "street": "Tv Curuzu 1810",
                "number": 345,
                "city": "São Paulo",
                "state": "SP",
                "country": "BR",
                "postal_code": "01000000"
            },
            "phone": "11999999999",
            "email": "updated@example.com"
        }

        # Invalid update payload (missing required fields)
        self.invalid_update_payload = {
            "fantasy_name": "",
            "social_reason": "",
            "cnpj": "123",  # Invalid CNPJ
            "address": {
                "street": "Tv Curuzu 1810",
                "number": 345,
                "city": "São Paulo",
                "state": "SP",
                "country": "BR",
                "postal_code": "01000000"
            },
            "phone": "",
            "email": "invalid-email"
        }

        # Partial valid update payload (only updating phone and email)
        self.valid_partial_payload = {
            "phone": "11999999999",
            "email": "updated@example.com"
        }

        # Partial invalid update payload (invalid email format)
        self.invalid_partial_payload = {
            "email": "invalid-email-format"
        }

    def test_update_assignor_success(self):
        """
        Ensure an Assignor can be updated successfully with valid data.
        """
        # Use the 'assignor-update' route and provide the assignor's ID
        response = self.client.put(
            reverse('assignor-update', args=[self.assignor.id]),
            self.valid_update_payload, format='json'
        )
        self.assignor.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.assignor.fantasy_name,
                         self.valid_update_payload['fantasy_name'])
        self.assertEqual(self.assignor.phone,
                         self.valid_update_payload['phone'])
        self.assertEqual(self.assignor.email,
                         self.valid_update_payload['email'])

    def test_update_assignor_invalid(self):
        """
        Ensure that updating an Assignor with invalid data fails.
        """
        response = self.client.put(
            reverse('assignor-update', args=[self.assignor.id]),
            self.invalid_update_payload, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('fantasy_name', response.data)
        self.assertIn('phone', response.data)
        self.assertIn('email', response.data)

    def test_partial_update_assignor_success(self):
        """
        Ensure an Assignor can be partially updated successfully with valid data.
        """
        response = self.client.patch(
            reverse('assignor-update', args=[self.assignor.id]),
            self.valid_partial_payload, format='json'
        )
        self.assignor.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.assignor.phone,
                         self.valid_partial_payload['phone'])
        self.assertEqual(self.assignor.email,
                         self.valid_partial_payload['email'])

    def test_partial_update_assignor_invalid(self):
        """
        Ensure that partially updating an Assignor with invalid data fails.
        """
        response = self.client.patch(
            reverse('assignor-update', args=[self.assignor.id]),
            self.invalid_partial_payload, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', response.data)
