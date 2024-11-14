from rest_framework import status
from django.urls import reverse
from assignor.models import Procedure, ProcedureCategory
from authentication.tests import BaseUserSetup
import json


class ProcedureListTest(BaseUserSetup):
    def setUp(self):
        super().setUp()

        # Define URL for creating a procedure
        self.list_url = reverse('procedure-create-list')

        self.authenticate(self.admin_user)

        # Create a category to associate with the procedure
        self.category = ProcedureCategory.objects.create(name="Skincare")
        self.category_2 = ProcedureCategory.objects.create(name="Foot Care")
        # Define URL for creating a procedure

        self.procedure = Procedure.objects.create(
            assignor=self.assignor,
            name="Facial Cleanse",
            description="Deep concentrate of the skin",
            isActive=True,
            category_id=self.category.id,
            price=50.00,
        )
        self.procedure_2 = Procedure.objects.create(
            assignor=self.assignor_2,
            name="Foot Cleanse",
            description="Deep concentrate of the skin",
            isActive=True,
            category_id=self.category_2.id,
            price=50.00,
        )

    def test_admin_list_procedure_success(self):
        # Data for the procedure to be created

        # Make POST request to create procedure
        response = self.client.get(
            self.list_url, format='json')

        # Check that the request was successful and procedure created
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_assignor_list_procedure_success(self):
        # Data for the procedure to be created
        self.authenticate(self.assignor_user)
        # Make get request to create procedure
        response = self.client.get(
            self.list_url,
            format='json'
        )

        # Check that the request was successful and procedure created
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['assignor']
                         ['user'], self.assignor_user.id)

    def test_assignor_with_no_procedure_list_zero_procedure_success(self):
        # Data for the procedure to be created
        self.authenticate(self.assignor_user_2)
        # Make get request to create procedure
        response = self.client.get(
            self.list_url,
            format='json'
        )

        # Check that the request was successful and procedure created
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['assignor']
                         ['user'], self.assignor_user_2.id)

    def test_drawee_list_procedure_forbidden(self):
        self.authenticate(self.drawee_user)

        # Make get request to create procedure
        response = self.client.get(
            self.list_url, format='json')

        # Check that the request was successful and procedure created
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
