from rest_framework import status
from rest_framework.test import APITestCase
from django.urls import reverse
from assignor.models import Procedure, ProcedureCategory
from django.contrib.auth.models import User, Group
from rest_framework_simplejwt.tokens import RefreshToken
from authentication.tests import BaseUserSetup


class UserCreateTest(BaseUserSetup):
    def setUp(self):
        super().setUp()

        self.valid_user_data = {
            "username": "00913404209",
            "password": "testpassword",
            "email": "o9yL1@example.com",
            "groups": "drawee"
        }

        self.user = User.objects.create_user(
            username=self.valid_user_data["username"],
            password=self.valid_user_data["password"],
            email=self.valid_user_data["email"]
        )

        self.assignor_group = Group.objects.get(name='assignor')
        self.user.groups.add(self.assignor_group)

        self.valid_update_data = {
            "username": "00913404209",
            "password": "testpassword",
            "email": "o9yL1@example.com",
            "groups": "drawee"
        }

        self.update_url = reverse('user-update', args=[self.user.id])

    def test_admin_update_user_success(self):
        self.authenticate(self.admin_user)
        response = self.client.put(
            self.update_url, self.valid_user_data, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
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

    def test_admin_update_groups_user_success(self):
        self.authenticate(self.admin_user)
        response = self.client.patch(
            self.update_url, {"groups": "admin"}, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data["username"],
            self.valid_update_data["username"]
        )
        self.assertEqual(
            response.data["email"],
            self.valid_update_data["email"]
        )
        self.assertEqual(
            response.data["groups"],
            ['admin']
        )

    def test_assignor_update_user_fails(self):
        self.authenticate(self.assignor_user)
        response = self.client.post(
            self.update_url, self.valid_user_data, format='json')

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_drawee_update_user_fails(self):
        self.authenticate(self.drawee_user)
        response = self.client.post(
            self.update_url, self.valid_user_data, format='json')

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
