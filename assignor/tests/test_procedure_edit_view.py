from rest_framework import status
from rest_framework.test import APITestCase
from django.urls import reverse
from assignor.models import Procedure, ProcedureCategory
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken


class ProcedureEditTest(APITestCase):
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

        self.procedure = Procedure.objects.create(
            name="Facial Cleanse",
            description="Deep concentrate of the skin",
            isActive=True,
            category_id=self.category.id,
            price=50.00
        )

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
        self.edit_url = reverse('procedure-update', args=[self.procedure.id])

    def test_edit_procedure(self):
        # Data for the procedure to be edited

        # Make POST request to edite procedure
        response = self.client.put(
            self.edit_url, data=self.procedure_data, format='json')

        # Check that the request was successful and procedure edited
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Verify the procedure was edited with expected data
        edited_procedure = Procedure.objects.get(name="Facial Cleanse".upper())
        self.assertEqual(edited_procedure.description,
                         "Deep cleansing of the skin")
        self.assertEqual(float(edited_procedure.price), 50.00)
        self.assertEqual(edited_procedure.isActive, True)
        self.assertEqual(edited_procedure.category, self.category)

    def test_edit_procedure_invalid_price(self):
        # Data for the procedure to be edited

        # Make POST request to edite procedure
        response = self.client.put(
            self.edit_url, data=self.procedure_invalid_price_data, format='json')

        # Check that the request was successful and procedure edited
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_edit_procedure_invalid_id(self):
        # Data for the procedure to be edited

        # Make POST request to edite procedure
        response = self.client.put(
            reverse('procedure-update', args=[100]),
            data=self.procedure_data, format='json')

        # Check that the request was successful and procedure edited
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_edit_procedure_name(self):
        # Data for the procedure to be edited
        procedure_new_name = {
            "name": "Foot Cleanse"
        }

        # Make POST request to edite procedure
        response = self.client.patch(
            self.edit_url, data=procedure_new_name, format='json')

        # Check that the request was successful and procedure edited
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Verify the procedure was edited with expected data
        edited_procedure = Procedure.objects.get(name="Foot Cleanse".upper())
        self.assertEqual(edited_procedure.name, "Foot Cleanse".upper())

    def test_update_procedure_name_with_procedure_name_already_exists(self):
        # Data for the procedure to be edited
        Procedure.objects.create(
            name="Foot Cleanse",
            description="Deep concentrate of the skin",
            price=50.00,
            isActive=True,
            category=self.category
        )

        procedure_new_name = {
            "name": "Foot Cleanse"
        }

        # Make POST request to edite procedure
        response = self.client.patch(
            self.edit_url, data=procedure_new_name, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("already exists", response.data["error"])
