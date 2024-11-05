from rest_framework import status
from rest_framework.test import APITestCase
from django.urls import reverse
from assignor.models import Procedure, ProcedureCategory
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken


class ProcedureCategoryCreateTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='jrneliodias', password='admin@2024')
        refresh = RefreshToken.for_user(self.user)
        self.access_token = str(refresh.access_token)

        # Authenticate the client using the JWT token
        self.client.credentials(
            HTTP_AUTHORIZATION='Bearer ' + self.access_token)
        # Create a category to associate with the procedure

        # Define URL for creating a procedure
        self.create_url = reverse('procedure-category-create-list')

        self.procedure_category_data = {
            "name": "Skincare   Facial   ",
        }

    def test_create_procedure_category(self):
        # Data for the procedure to be created

        # Make POST request to create procedure
        response = self.client.post(
            self.create_url, data=self.procedure_category_data, format='json')

        # Check that the request was successful and procedure created
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_create_procedure_category_with_duplicate_name(self):
        # Data for the procedure to be created
        ProcedureCategory.objects.create(
            name="Skincare Facial",
        )

        # Make POST request to create procedure
        response_1 = self.client.post(
            self.create_url, data=self.procedure_category_data, format='json')

        self.assertEqual(response_1.status_code, status.HTTP_400_BAD_REQUEST)
