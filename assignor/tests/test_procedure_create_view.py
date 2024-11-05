from rest_framework import status
from rest_framework.test import APITestCase
from django.urls import reverse
from assignor.models import Procedure, ProcedureCategory
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken


class ProcedureCreateTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='jrneliodias', password='admin@2024')
        refresh = RefreshToken.for_user(self.user)
        self.access_token = str(refresh.access_token)

        # Authenticate the client using the JWT token
        self.client.credentials(
            HTTP_AUTHORIZATION='Bearer ' + self.access_token)
        # Create a category to associate with the procedure
        self.category = ProcedureCategory.objects.create(name="Skincare")
        # Define URL for creating a procedure
        self.create_url = reverse('procedure-create-list')

        self.procedure_data = {
            "name": "Facial Cleanse",
            "description": "Deep cleansing of the skin",
            "price": "50.00",
            "isActive": True,
            "category": self.category.id  # Reference the existing category
        }

        self.procedure_invalid_price_data = {
            **self.procedure_data,
            "price": "-10.00"
        }

    def test_create_procedure(self):
        # Data for the procedure to be created

        # Make POST request to create procedure
        response = self.client.post(
            self.create_url, data=self.procedure_data, format='json')

        # Check that the request was successful and procedure created
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        # Verify the procedure was created with expected data
        created_procedure = Procedure.objects.get(name="FACIAL CLEANSE")
        self.assertEqual(created_procedure.description,
                         "Deep cleansing of the skin")
        self.assertEqual(float(created_procedure.price), 50.00)
        self.assertEqual(created_procedure.isActive, True)
        self.assertEqual(created_procedure.category, self.category)

    def test_create_procedure_invalid_price(self):
        # Data for the procedure to be created

        # Make POST request to create procedure
        response = self.client.post(
            self.create_url, data=self.procedure_invalid_price_data, format='json')

        # Check that the request was successful and procedure created
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_procedure_with_duplicate_name(self):
        # Data for the procedure to be created
        Procedure.objects.create(
            name="FACIAL CLEANSE",
            description="Deep concentrate of the skin",
            price=50.00,
            isActive=True,
            category=self.category
        )

        # Make POST request to create procedure
        response_1 = self.client.post(
            self.create_url, data=self.procedure_data, format='json')

        self.assertEqual(response_1.status_code, status.HTTP_400_BAD_REQUEST)
