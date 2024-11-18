from rest_framework import status
from django.urls import reverse
from assignor.models import ProcedureCategory
from authentication.tests import BaseUserSetup


class ProcedureCategoryListTest(BaseUserSetup):
    def setUp(self):
        super().setUp()

        # Define URL for creating a procedure
        self.create_url = reverse('procedure-category-create-list')

        self.authenticate(self.admin_user)

        ProcedureCategory.objects.create(
            name="Skincare Facial",
        )

    def test_admin_list_procedure_category_success(self):
        # Data for the procedure to be created

        # Make POST request to create procedure
        response = self.client.get(
            self.create_url, format='json')

        # Check that the request was successful and procedure created
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_assignor_list_procedure_category_success(self):
        # Data for the procedure to be created
        self.authenticate(self.assignor_user)
        # Make get request to create procedure
        response = self.client.get(
            self.create_url, format='json')

        # Check that the request was successful and procedure created
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_drawee_list_procedure_category_forbidden(self):
        self.authenticate(self.drawee_user)

        # Make get request to create procedure
        response = self.client.get(
            self.create_url, format='json')

        # Check that the request was successful and procedure created
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
