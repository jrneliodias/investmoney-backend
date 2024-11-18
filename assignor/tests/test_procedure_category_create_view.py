from rest_framework import status
from rest_framework.test import APITestCase
from django.urls import reverse
from assignor.models import Procedure, ProcedureCategory
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from authentication.tests import BaseUserSetup


class ProcedureCategoryCreateTest(BaseUserSetup):
    def setUp(self):
        super().setUp()

        # Define URL for creating a procedure
        self.create_url = reverse('procedure-category-create-list')

        self.procedure_category_data = {
            "name": "Skincare   Facial   ",
        }

        self.authenticate(self.admin_user)

    def test_admin_create_procedure_category(self):
        # Data for the procedure to be created

        # Make POST request to create procedure
        response = self.client.post(
            self.create_url, data=self.procedure_category_data, format='json')

        # Check that the request was successful and procedure created
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_admin_create_procedure_category_with_duplicate_name(self):
        # Data for the procedure to be created
        ProcedureCategory.objects.create(
            name="Skincare Facial",
        )

        # Make POST request to create procedure
        response_1 = self.client.post(
            self.create_url, data=self.procedure_category_data, format='json')

        self.assertEqual(response_1.status_code, status.HTTP_400_BAD_REQUEST)

    def test_assignor_create_procedure_category(self):
        # Data for the procedure to be created
        self.authenticate(self.assignor_user)
        # Make POST request to create procedure
        response = self.client.post(
            self.create_url, data=self.procedure_category_data, format='json')

        # Check that the request was successful and procedure created
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_assignor_create_procedure_category_with_duplicate_name(self):
        # Data for the procedure to be created
        ProcedureCategory.objects.create(
            name="Skincare Facial",
        )

        self.authenticate(self.assignor_user)

        # Make POST request to create procedure
        response_1 = self.client.post(
            self.create_url, data=self.procedure_category_data, format='json')

        self.assertEqual(response_1.status_code, status.HTTP_400_BAD_REQUEST)

    def test_drawee_create_procedure_category_forbidden(self):
        self.authenticate(self.drawee_user)

        # Make POST request to create procedure
        response = self.client.post(
            self.create_url, data=self.procedure_category_data, format='json')

        # Check that the request was successful and procedure created
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
