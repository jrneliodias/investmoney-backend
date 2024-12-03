from rest_framework import status
from rest_framework.test import APITestCase
from django.urls import reverse
from assignor.models import Procedure, ProcedureCategory
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from authentication.tests import BaseUserSetup


class ProcedureCreateTest(BaseUserSetup):
    def setUp(self):
        super().setUp()

        # Create a category to associate with the procedure
        self.category = ProcedureCategory.objects.create(name="Skincare")
        # Define URL for creating a procedure
        self.create_url = reverse('procedure-create-list')

        self.assignor_procedure_data = {
            "assignor": self.assignor.id,
            "name": "Facial Cleanse",
            "description": "Deep cleansing of the skin",
            "price": "50.00",
            "isActive": True,
            "category": self.category.id  # Reference the existing category
        }
        self.assignor_2_procedure_data = {
            "assignor": self.assignor_2.id,
            "name": "Facial Cleanse",
            "description": "Deep cleansing of the skin",
            "price": "50.00",
            "isActive": True,
            "category": self.category.id  # Reference the existing category
        }

        self.procedure_invalid_price_data = {
            **self.assignor_procedure_data,
            "price": "-10.00"
        }
        self.authenticate(self.admin_user)

    def test_admin_create_procedure_success(self):
        # Data for the procedure to be created

        # Make POST request to create procedure

        response = self.client.post(
            self.create_url, data=self.assignor_procedure_data, format='json')

        # Check that the request was successful and procedure created
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        # Verify the procedure was created with expected data
        created_procedure = Procedure.objects.get(name="FACIAL CLEANSE")
        self.assertEqual(created_procedure.description,
                         "Deep cleansing of the skin")
        self.assertEqual(float(created_procedure.price), 50.00)
        self.assertEqual(created_procedure.isActive, True)
        self.assertEqual(created_procedure.category, self.category)

    def test_create_procedure_invalid_price_fails(self):
        # Data for the procedure to be created

        # Make POST request to create procedure
        response = self.client.post(
            self.create_url, data=self.procedure_invalid_price_data, format='json')

        # Check that the request was successful and procedure created
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_procedure_with_duplicate_name_fails(self):
        # Data for the procedure to be created
        Procedure.objects.create(
            assignor=self.assignor,
            name="FACIAL CLEANSE",
            description="Deep concentrate of the skin",
            price=50.00,
            isActive=True,
            category=self.category
        )

        # Make POST request to create procedure
        response_1 = self.client.post(
            self.create_url, data=self.assignor_procedure_data, format='json')

        self.assertEqual(response_1.status_code, status.HTTP_400_BAD_REQUEST)

    def test_assignor_create_own_procedure_success(self):
        self.authenticate(self.assignor_user)

        # Make POST request to create procedure
        response = self.client.post(
            self.create_url, data=self.assignor_procedure_data, format='json')

        # Check that the request was successful and procedure created
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_assignor_create_own_procedure_without_send_assignor_id_success(self):
        self.authenticate(self.assignor_user)
        self.assignor_procedure_data['assignor'] = None

        # Make POST request to create procedure
        response = self.client.post(
            self.create_url, data=self.assignor_procedure_data, format='json')
        # Check that the request was successful and procedure created
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['assignor'], self.assignor.id)

    def test_assignor_create_other_assignor_procedure_fails(self):
        self.authenticate(self.assignor_user)

        # Make POST request to create procedure
        response = self.client.post(
            self.create_url, data=self.assignor_2_procedure_data, format='json')
        # Check that the request was successful and procedure created
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_drawee_create_procedure_fails(self):
        self.authenticate(self.drawee_user)

        # Make POST request to create procedure
        response = self.client.post(
            self.create_url, data=self.assignor_procedure_data, format='json')
        # Check that the request was successful and procedure created
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
