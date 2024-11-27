from rest_framework import status
from rest_framework.test import APITestCase
from django.urls import reverse
from assignor.models import Procedure, ProcedureCategory
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from authentication.tests import BaseUserSetup


class UserCreateTest(BaseUserSetup):
    def setUp(self):
        super().setUp()

        self.create_url = reverse('user-create-list')

        self.valid_user_data = {
            "username": "00913404209",
            "password": "testpassword",
            "email": "o9yL1@example.com",
            "groups": "drawee"
        }

    def test_admin_create_user_success(self):
        self.authenticate(self.admin_user)
        response = self.client.post(
            self.create_url, self.valid_user_data, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            response.data["username"],
            self.valid_user_data["username"]
        )
        self.assertEqual(
            response.data["email"],
            self.valid_user_data["email"]
        )
        self.assertEqual(
            response.data["groups"],
            [self.valid_user_data["groups"]]
        )

    def test_assignor_create_user_fails(self):
        self.authenticate(self.assignor_user)
        response = self.client.post(
            self.create_url, self.valid_user_data, format='json')

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_drawee_create_user_fails(self):
        self.authenticate(self.drawee_user)
        response = self.client.post(
            self.create_url, self.valid_user_data, format='json')

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
