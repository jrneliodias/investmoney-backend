from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from drawee.models import Address
from assignor.models import Assignor
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from django.test import TestCase
from authentication.tests import BaseUserSetup
import json


class AssignorCreateListViewTest(BaseUserSetup):
    def setUp(self):
        super().setUp()

        self.authenticate(self.admin_user)

        self.valid_assignor_payload = {
            "fantasy_name": "Invest Mall",
            "social_reason": "Invest Mall",
            "cnpj": "66417020000170",
            "phone": "11987654321",
            "email": "u2R3M@example.com",
            "username": "investmall",
            "password": "investmall",
            "responsible_name": "Invest Mall",
            "responsible_email": "u2R3M@example.com",
            "responsible_phone": "11987654321",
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

    def test_create_assignor_invalid_payload_fail(self):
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

    def test_create_assignor_duplicate_cnpj(self):
        """
        Ensure that creating an Assignor with a duplicate CNPJ fails.
        """
        response = self.client.post(
            # Replace with your actual route name
            reverse('assignor-create-list'),
            self.valid_assignor_payload, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        # Try to create another Assignor with the same CNPJ
        response = self.client.post(
            # Replace with your actual route name
            reverse('assignor-create-list'),
            self.valid_assignor_payload, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('cnpj', response.data)

    def test_admin_create_assignor_passing_user_id_success(self):
        """
        Ensure an Assignor can be created successfully with valid data.
        """
        self.authenticate(self.admin_user)
        new_assignor_payload = {
            **self.valid_assignor_payload,
            "user": self.assignor_user_3.id,
            "username": None,
            "password": None
        }
        response = self.client.post(
            reverse('assignor-create-list'),
            new_assignor_payload, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_assignor_user_create_fail(self):
        """
        Ensure that assignor user can not create an assignor
        """
        self.authenticate(self.assignor_user)
        response = self.client.post(
            # Replace with your actual route name
            reverse('assignor-create-list'),
            self.valid_assignor_payload, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_drawee_user_create_fail(self):
        """
        Ensure that drawee user can not create an assignor
        """
        self.authenticate(self.drawee_user)
        response = self.client.post(
            # Replace with your actual route name
            reverse('assignor-create-list'),
            self.valid_assignor_payload, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
