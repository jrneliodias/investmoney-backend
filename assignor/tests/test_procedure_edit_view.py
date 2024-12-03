from rest_framework import status
from rest_framework.test import APITestCase
from django.urls import reverse
from assignor.models import Procedure, ProcedureCategory
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from authentication.tests import BaseUserSetup


class ProcedureEditTest(BaseUserSetup):
    def setUp(self):
        super().setUp()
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

        self.procedure_data = {
            "assignor": self.assignor.id,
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

        self.authenticate(self.admin_user)

    def test_admin_edit_procedure_success(self):
        # Data for the procedure to be edited

        # Make PUT request to edite procedure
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

    def test_admin_edit_procedure_invalid_price_fails(self):
        # Data for the procedure to be edited

        # Make PUT request to edite procedure
        response = self.client.put(
            self.edit_url, data=self.procedure_invalid_price_data, format='json')

        # Check that the request was successful and procedure edited
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_admin_edit_procedure_invalid_id_fails(self):
        # Data for the procedure to be edited

        # Make PUT request to edite procedure
        response = self.client.put(
            reverse('procedure-update', args=[100]),
            data=self.procedure_data, format='json')

        # Check that the request was successful and procedure edited
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_admin_edit_procedure_name_success(self):
        # Data for the procedure to be edited
        procedure_new_name = {
            "name": "Foot Massage 2"
        }

        # Make PUT request to edite procedure
        response = self.client.patch(
            self.edit_url, data=procedure_new_name, format='json')
        print(response.data)

        # Check that the request was successful and procedure edited
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Verify the procedure was edited with expected data
        edited_procedure = Procedure.objects.get(name="Foot Cleanse".upper())
        self.assertEqual(edited_procedure.name, "Foot Cleanse".upper())

    def test_admin_update_procedure_name_with_procedure_name_already_exists_fails(self):
        # Data for the procedure to be edited
        Procedure.objects.create(
            assignor=self.assignor,
            name="Foot Hidratation",
            description="Deep concentrate of the foot skin",
            price=150.00,
            isActive=True,
            category=self.category
        )

        procedure_new_name = {
            "name": "Foot Cleanse"
        }

        # Make PUT request to edite procedure
        response = self.client.patch(
            self.edit_url, data=procedure_new_name, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("already exists", response.data["error"])

    def test_assignor_edit_own_procedure_success(self):
        # Data for the procedure to be edited
        self.authenticate(self.assignor_user)
        # Make PUT request to edite procedure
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

    def test_assignor_edit_own_procedure_without_send_assignor_id_success(self):
        # Data for the procedure to be edited
        self.authenticate(self.assignor_user)
        # Make PUT request to edite procedure
        self.procedure_data['assignor'] = None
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

    def test_assignor_edit_own_procedure_name_success(self):
        self.authenticate(self.assignor_user)
        # Data for the procedure to be edited
        procedure_new_name = {
            "name": "Foot Massage"
        }

        # Make PUT request to edite procedure
        response = self.client.patch(
            self.edit_url, data=procedure_new_name, format='json')

        # Check that the request was successful and procedure edited
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Verify the procedure was edited with expected data
        edited_procedure = Procedure.objects.get(id=self.procedure.id)
        self.assertEqual(
            edited_procedure.name,
            response.data.get('name').upper()
        )

    def test_assignor_edit_own_procedure_name_with_other_assignor_procedure_name_already_exists_fails(self):
        self.authenticate(self.assignor_user)
        procedure_new_name = {
            "name": self.procedure_2.name
        }

        response = self.client.patch(
            self.edit_url, data=procedure_new_name, format='json')

        # Check that the request was successful and procedure edited
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        # Verify the procedure was edited with expected data

    def test_assignor_edit_other_assignor_procedure_fails(self):
        self.authenticate(self.assignor_user_2)

        # Make PUT request to edite procedure
        response = self.client.put(
            self.edit_url,
            data=self.procedure_data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_drawee_edit_procedure_forbidden(self):
        self.authenticate(self.drawee_user)

        # Make PUT request to edite procedure
        response = self.client.put(
            self.edit_url,
            data=self.procedure_data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
