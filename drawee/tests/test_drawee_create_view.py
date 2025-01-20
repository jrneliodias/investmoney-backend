from rest_framework import status
from django.urls import reverse
from drawee.models import Enterprise, Person, Address, Business, PersonalDocument, Spouse
from django.contrib.auth.models import User
from authentication.tests import BaseUserSetup
import json


class DraweeCreateListViewTest(BaseUserSetup):
    def setUp(self):
        super().setUp()
        self.list_url = reverse('drawee-create-list')

        self.drawee_data = {
            "user": self.drawee_user.id,
            "assignor": self.assignor.id,
            "person": self.person3.id,
            "history_summary": None,
            "status": "pending"
        }

        self.drawee_data_no_user = {
            **self.drawee_data,
            "user": None
        }

    def test_admin_create_drawee_sucess(self):
        """
        Ensure we can create a new drawee with valid data.
        """
        self.authenticate(self.admin_user)

        response = self.client.post(
            self.list_url, self.drawee_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_admin_create_drawee_no_user_success(self):
        """
        Ensure we can create a new drawee with valid data.
        """
        self.authenticate(self.admin_user)

        response = self.client.post(
            self.list_url, self.drawee_data_no_user, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_admin_create_drawee_missing_assignor_fails(self):
        self.authenticate(self.admin_user)
        self.drawee_data['assignor'] = None
        response = self.client.post(
            self.list_url, self.drawee_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_admin_create_drawee_missing_person_fails(self):
        self.authenticate(self.admin_user)
        self.drawee_data['person'] = None
        response = self.client.post(
            self.list_url, self.drawee_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_assignor_create_drawee_sucess(self):
        """
        Ensure we can create a new drawee with valid data.
        """
        self.authenticate(self.assignor_user)

        response = self.client.post(
            self.list_url, self.drawee_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_assignor_create_drawee_no_user_sucess(self):
        """
        Ensure we can create a new drawee with valid data.
        """
        self.authenticate(self.assignor_user)

        response = self.client.post(
            self.list_url, self.drawee_data_no_user, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_assignor_create_drawee_missing_assignor_fails(self):
        self.authenticate(self.assignor_user)
        self.drawee_data['assignor'] = None
        response = self.client.post(
            self.list_url, self.drawee_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_assignor_create_drawee_missing_person_fails(self):
        self.authenticate(self.assignor_user)
        self.drawee_data['person'] = None
        response = self.client.post(
            self.list_url, self.drawee_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_assignor_create_another_assignor_drawee_fails(self):
        self.authenticate(self.assignor_user_2)
        self.drawee_data['assignor'] = self.assignor.id
        response = self.client.post(
            self.list_url, self.drawee_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_drawee_create_own_drawee_success(self):
        self.authenticate(self.drawee_user)
        response = self.client.post(
            self.list_url, self.drawee_data, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
