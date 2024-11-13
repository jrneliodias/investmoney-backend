from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from drawee.models import Address
from assignor.models import Assignor
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from django.test import TestCase
from authentication.tests import BaseUserSetup


class AssignorUpdateListViewTest(BaseUserSetup):
    """
    Ensure an Assignor can be updated successfully with valid data.
    """

    def setUp(self):
        super().setUp()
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

        self.authenticate(self.admin_user)

    def test_update_assignor_success(self):
        """
        Ensure an Assignor can be updated successfully with valid data.
        """
        # Use the 'assignor-update' route and provide the assignor's ID
        response = self.client.patch(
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

    def test_assignor_update_own_data(self):
        """
        Ensure an Assignor can update their own data successfully.
        """
        self.authenticate(self.assignor_user)

        response = self.client.patch(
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

    def test_assignor_update_other_assignor_data(self):
        """
        Ensure an Assignor can not update another Assignor's data.
        """
        self.authenticate(self.assignor_user)
        print(self.assignor_2.id)

        response = self.client.patch(
            reverse('assignor-update', args=[self.assignor_2.id]),
            self.valid_update_payload, format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_drawee_update_assignor_data_fail(self):
        """
        Ensure a Drawee can not update an Assignor's data.
        """
        self.authenticate(self.drawee_user)

        response = self.client.patch(
            reverse('assignor-update', args=[self.assignor.id]),
            self.valid_update_payload, format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
