from rest_framework import status
from rest_framework.test import APITestCase
from django.urls import reverse
from assignor.models import Procedure, ProcedureCategory
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from authentication.tests import BaseUserSetup


class ProcedureCategoryUpdateTest(BaseUserSetup):
    def setUp(self):
        super().setUp()

        # Define URL for creating a procedure

        self.procedure_category_data = {
            "name": "Skincare",
        }

        self.procedure_category = ProcedureCategory.objects.create(
            name="Skincare Facial",
        )

        self.udpate_url = reverse(
            'procedure-category-update', args=[self.procedure_category.id])

        self.authenticate(self.admin_user)

    def test_admin_udpate_procedure_category_success(self):
        # Data for the procedure to be created

        # Make POST request to create procedure
        response = self.client.put(
            self.udpate_url,
            data=self.procedure_category_data,
            format='json'
        )

        # Check that the request was successful and procedure created
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_admin_udpate_procedure_category_with_duplicate_name_fails(self):
        # Data for the procedure to be created
        self.procedure_category_2 = ProcedureCategory.objects.create(
            name="Skincare",
        )

        # Make POST request to create procedure
        response = self.client.put(
            self.udpate_url,
            data=self.procedure_category_data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_assignor_update_procedure_category_success(self):
        # Data for the procedure to be created
        self.authenticate(self.assignor_user)
        # Make POST request to create procedure
        response = self.client.put(
            self.udpate_url,
            data=self.procedure_category_data,
            format='json'
        )

        # Check that the request was successful and procedure created
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_assignor_update_procedure_category_with_duplicate_name_fails(self):
        # Data for the procedure to be created
        ProcedureCategory.objects.create(
            name="Skincare",
        )

        self.authenticate(self.assignor_user)

        # Make POST request to create procedure
        response = self.client.put(
            self.udpate_url,
            data=self.procedure_category_data,
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_drawee_update_procedure_category_forbidden(self):
        self.authenticate(self.drawee_user)

        # Make POST request to create procedure
        response = self.client.put(
            self.udpate_url,
            data=self.procedure_category_data,
            format='json'
        )

        # Check that the request was successful and procedure created
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
