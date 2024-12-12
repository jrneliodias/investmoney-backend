from rest_framework import status
from django.urls import reverse
from drawee.models import PreRegister
from utils.helpers import generate_cpf
from assignor.models import Procedure, ProcedureCategory, PreRegisterProcedure
from authentication.tests import BaseUserSetup
import json


class PreRegisterUpdateViewTest(BaseUserSetup):
    def setUp(self):
        super().setUp()

        self.category = ProcedureCategory.objects.create(
            name="Test Category"
        )

        self.procedure = Procedure.objects.create(
            assignor=self.assignor,
            name="Test Procedure",
            description="Test Procedure Description",
            isActive=True,
            category_id=self.category.id,
            price=100.00
        )

        self.procedure2 = Procedure.objects.create(
            assignor=self.assignor,
            name="Test Procedure 2",
            description="Test Procedure 2 Description",
            isActive=True,
            category_id=self.category.id,
            price=90.00
        )

        self.procedure3 = Procedure.objects.create(
            assignor=self.assignor,
            name="Test Procedure 3",
            description="Test Procedure 3 Description",
            isActive=True,
            category_id=self.category.id,
            price=545.00
        )

        # Create a valid PreRegister instance
        self.pre_register = PreRegister.objects.create(
            assignor=self.assignor,
            name="John Doe",
            email="johndoe@example.com",
            cpf=generate_cpf(),
            phone="11987654321",
            status="pending",
        )

        self.pre_register_procedure = PreRegisterProcedure.objects.create(
            pre_register=self.pre_register,
            procedure=self.procedure,
            quantity=1
        )
        self.pre_register_procedure_2 = PreRegisterProcedure.objects.create(
            pre_register=self.pre_register,
            procedure=self.procedure2,
            quantity=3
        )

        self.new_cpf = generate_cpf()

        # Valid update payload
        self.valid_update_payload = {
            "assignor": self.assignor.id,
            "name": "Jane Doe",
            "email": "janedoe@example.com",
            "phone": "11998765432",
            "cpf": self.new_cpf,
            "status": "pending",
            "procedures": [
                {
                    "id": self.pre_register_procedure.id,
                    "procedure": self.procedure.id,
                    "quantity": 100
                }
            ]
        }
        self.valid_update_all_existing_procedures_payload = {
            **self.valid_update_payload,
            "procedures": [
                {
                    "id": self.pre_register_procedure.id,
                    "procedure": self.procedure.id,
                    "quantity": 100
                },
                {
                    "id": self.pre_register_procedure_2.id,
                    "procedure": self.procedure2.id,
                    "quantity": 34
                }
            ]
        }
        self.valid_update_with_new_procedures_payload = {
            **self.valid_update_payload,
            "procedures": [
                {
                    "procedure": self.procedure3.id,
                    "quantity": 17
                }
            ]
        }

        self.valid_update_only_status = {
            "status": "registered"
        }
        self.same_cpf_update_payload = {

            "cpf": self.new_cpf,
        }

        # Invalid CPF (wrong length)
        self.invalid_cpf_update_payload = {
            "name": "Jane Doe",
            "email": "janedoe@example.com",
            "cpf": "123",  # Invalid CPF
            "phone": "11998765432",
            "status": "pending"
        }

        # Missing required field (email)
        self.missing_email_update_payload = {
            "name": "Jane Doe",
            "email": None,
            "phone": "11998765432",
            "status": "pending"
        }

        self.update_url = reverse('pre-register-update',
                                  kwargs={'id': self.pre_register.id})

        self.authenticate(self.admin_user)

    def test_admin_update_one_procedure_from_preregister_success(self):
        """
        Ensure a PreRegister can be updated successfully with valid data.
        """

        response = self.client.put(
            self.update_url,
            self.valid_update_payload, format='json'
        )

        self.pre_register.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.pre_register.name,
                         self.valid_update_payload['name'])
        self.assertEqual(self.pre_register.email,
                         self.valid_update_payload['email'])
        self.assertEqual(self.pre_register.phone,
                         self.valid_update_payload['phone'])
        self.assertEqual(self.pre_register.status,
                         self.valid_update_payload['status']),
        self.assertEqual(self.pre_register.cpf,
                         self.valid_update_payload['cpf'])

    def test_admin_update_patch_only_one_procedure_from_preregister_success(self):
        """
        Ensure a PreRegister can be updated successfully with valid data.
        """

        response = self.client.patch(
            self.update_url,
            {'procedures': self.valid_update_payload['procedures']}, format='json'
        )

        self.pre_register.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(
            any(procedure['quantity'] == 100 for procedure in response.data['procedures']))

    def test_admin_update_patch_all_procedure_from_preregister_success(self):
        """
        Ensure a PreRegister can be updated successfully with valid data.
        """
        response = self.client.patch(
            self.update_url,
            {'procedures': self.valid_update_all_existing_procedures_payload['procedures']}, format='json'
        )

        self.pre_register.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['procedures'][0]['quantity'], 100)
        self.assertEqual(response.data['procedures'][1]['quantity'], 34)

    def test_admin_update_all_procedure_from_preregister_success(self):
        """
        Ensure a PreRegister can be updated successfully with valid data.
        """
        response = self.client.put(
            self.update_url,
            self.valid_update_all_existing_procedures_payload, format='json'
        )

        self.pre_register.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['procedures'][0]['quantity'], 100)
        self.assertEqual(response.data['procedures'][1]['quantity'], 34)

    def test_admin_update_pre_register_with_new_procedure_success(self):
        """
        Ensure a PreRegister can be updated successfully with new procedures.
        """
        response = self.client.put(
            self.update_url,
            self.valid_update_with_new_procedures_payload, format='json'
        )

        self.pre_register.refresh_from_db()

        data = response.data
        quantity = 17
        procedure_with_quantity_17 = next(
            (procedure for procedure in data['procedures']
             if procedure['quantity'] == quantity),
            None
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(procedure_with_quantity_17['quantity'], quantity)
        self.assertEqual(
            procedure_with_quantity_17['procedure'], self.procedure3.id)

    def test_admin_update_preregister_status_success(self):
        """
        Ensure a PreRegister status  can be updated successfully with registered.
        """
        response = self.client.patch(
            self.update_url,
            self.valid_update_only_status, format='json'
        )

        self.pre_register.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.pre_register.status,
                         self.valid_update_only_status['status'])

    def test_admin_update_preregister_invalid_cpf_fails(self):
        """
        Ensure updating a PreRegister with an invalid CPF fails.
        """
        response = self.client.patch(
            self.update_url,
            self.invalid_cpf_update_payload, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('cpf', response.data)

    def test_admin_update_preregister_missing_email_fails(self):
        """
        Ensure updating a PreRegister without an email fails.
        """
        response = self.client.patch(
            self.update_url,
            self.missing_email_update_payload, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', response.data)

    def test_admin_update_same_cpf_success(self):
        """
        Ensure updating a PreRegister with the same CPF fails.
        """
        response = self.client.patch(
            self.update_url,
            self.same_cpf_update_payload, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_assignor_own_data_update_patch_only_one_procedure_from_preregister_success(self):
        self.authenticate(self.assignor_user)
        """
        Ensure a PreRegister can be updated successfully with valid data.
        """

        response = self.client.patch(
            self.update_url,
            {'procedures': self.valid_update_payload['procedures']}, format='json'
        )

        self.pre_register.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(
            any(procedure['quantity'] == 100 for procedure in response.data['procedures']))

    def test_assignor_own_data_update_patch_all_procedure_from_preregister_success(self):
        self.authenticate(self.assignor_user)
        """
        Ensure a PreRegister can be updated successfully with valid data.
        """
        response = self.client.patch(
            self.update_url,
            {'procedures': self.valid_update_all_existing_procedures_payload['procedures']}, format='json'
        )

        self.pre_register.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['procedures'][0]['quantity'], 100)
        self.assertEqual(response.data['procedures'][1]['quantity'], 34)

    def test_assignor_own_data_update_all_procedure_from_preregister_success(self):
        self.authenticate(self.assignor_user)
        """
        Ensure a PreRegister can be updated successfully with valid data.
        """
        response = self.client.put(
            self.update_url,
            self.valid_update_all_existing_procedures_payload, format='json'
        )

        self.pre_register.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['procedures'][0]['quantity'], 100)
        self.assertEqual(response.data['procedures'][1]['quantity'], 34)

    def test_assignor_own_data_update_pre_register_with_new_procedure_success(self):
        self.authenticate(self.assignor_user)
        """
        Ensure a PreRegister can be updated successfully with new procedures.
        """
        response = self.client.put(
            self.update_url,
            self.valid_update_with_new_procedures_payload, format='json'
        )

        self.pre_register.refresh_from_db()
        data = response.data
        quantity = 17
        procedure_with_quantity_17 = next(
            (procedure for procedure in data['procedures']
             if procedure['quantity'] == quantity),
            None
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(procedure_with_quantity_17['quantity'], quantity)
        self.assertEqual(
            procedure_with_quantity_17['procedure'], self.procedure3.id)

    def test_assignor_own_data_update_preregister_status_success(self):
        self.authenticate(self.assignor_user)
        """
        Ensure a PreRegister status  can be updated successfully with registered.
        """
        response = self.client.patch(
            self.update_url,
            self.valid_update_only_status, format='json'
        )

        self.pre_register.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.pre_register.status,
                         self.valid_update_only_status['status'])

    def test_assignor_own_data_update_preregister_invalid_cpf_fails(self):
        self.authenticate(self.assignor_user)
        """
        Ensure updating a PreRegister with an invalid CPF fails.
        """
        response = self.client.patch(
            self.update_url,
            self.invalid_cpf_update_payload, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('cpf', response.data)

    def test_assignor_own_data_update_preregister_missing_email_fails(self):
        self.authenticate(self.assignor_user)
        """
        Ensure updating a PreRegister without an email fails.
        """
        response = self.client.patch(
            self.update_url,
            self.missing_email_update_payload, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', response.data)

    def test_assignor_own_data_update_same_cpf_success(self):
        self.authenticate(self.assignor_user)
        """
        Ensure updating a PreRegister with the same CPF fails.
        """
        response = self.client.patch(
            self.update_url,
            self.same_cpf_update_payload, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_assignor_another_assignor_data_update_fails(self):
        self.authenticate(self.assignor_user_2)
        """
        Ensure a PreRegister can be updated successfully with valid data.
        """

        response = self.client.patch(
            self.update_url,
            {'procedures': self.valid_update_payload['procedures']}, format='json'
        )

        self.pre_register.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_drawee_update_pre_register_fails(self):
        self.authenticate(self.drawee_user)
        """
        Ensure a PreRegister update fails with valid data.
        """

        response = self.client.patch(
            self.update_url,
            self.valid_update_payload, format='json'
        )

        self.pre_register.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
