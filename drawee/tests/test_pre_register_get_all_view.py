from rest_framework import status
from django.urls import reverse
from drawee.models import PreRegister
from assignor.models import Procedure, ProcedureCategory, PreRegisterProcedure
from utils.helpers import generate_cpf
import json
from authentication.tests import BaseUserSetup


class PreRegisterListViewTest(BaseUserSetup):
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
        self.cpf_test = generate_cpf()

        self.pre_register = PreRegister.objects.create(
            assignor=self.assignor,
            name="John Doe",
            email="johndoe@example.com",
            cpf=self.cpf_test,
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

    def test_admin_get_preregister_success(self):
        self.authenticate(self.admin_user)
        """
        Ensure a PreRegister can be created successfully with valid data.
        """
        response = self.client.get(
            reverse('pre-register-create-list'), format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(len(response.data[0]['procedures']), 2)
        self.assertEqual(response.data[0]['name'], 'John Doe')
        self.assertEqual(response.data[0]['email'], 'johndoe@example.com')
        self.assertEqual(response.data[0]['cpf'], self.cpf_test)
        self.assertEqual(response.data[0]['phone'], '11987654321')
        self.assertEqual(response.data[0]['status'], 'pending')
        self.assertEqual(
            response.data[0]['procedures'][0]['procedure']['name'], 'Test Procedure'.upper())
        self.assertEqual(
            response.data[0]['procedures'][0]['procedure']['price'], '100.00')
        self.assertEqual(
            response.data[0]['procedures'][0]['quantity'], 1)

    def test_admin_get_preregister_with_id_success(self):
        self.authenticate(self.admin_user)
        """
        Ensure a PreRegister can be created successfully with valid data.
        """
        url = reverse('pre-register-create-list') + \
            f'{str(self.pre_register.id)}/'

        response = self.client.get(url, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['procedures']), 2)
        self.assertEqual(response.data['name'], 'John Doe')
        self.assertEqual(response.data['email'], 'johndoe@example.com')
        self.assertEqual(response.data['cpf'], self.cpf_test)
        self.assertEqual(response.data['phone'], '11987654321')
        self.assertEqual(response.data['status'], 'pending')
        self.assertEqual(
            response.data['procedures'][0]['procedure']['name'], 'Test Procedure'.upper())
        self.assertEqual(
            response.data['procedures'][0]['procedure']['price'], '100.00')
        self.assertEqual(
            response.data['procedures'][0]['quantity'], 1)

    def test_assignor_get_preregister_success(self):
        self.authenticate(self.assignor_user)
        """
        Ensure a PreRegister can be created successfully with valid data.
        """
        response = self.client.get(
            reverse('pre-register-create-list'), format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(len(response.data[0]['procedures']), 2)
        self.assertEqual(response.data[0]['name'], 'John Doe')
        self.assertEqual(response.data[0]['email'], 'johndoe@example.com')
        self.assertEqual(response.data[0]['cpf'], self.cpf_test)
        self.assertEqual(response.data[0]['phone'], '11987654321')
        self.assertEqual(response.data[0]['status'], 'pending')
        self.assertEqual(
            response.data[0]['procedures'][0]['procedure']['name'], 'Test Procedure'.upper())
        self.assertEqual(
            response.data[0]['procedures'][0]['procedure']['price'], '100.00')
        self.assertEqual(
            response.data[0]['procedures'][0]['quantity'], 1)

    def test_assignor_get_preregister_with_id_success(self):
        self.authenticate(self.assignor_user)
        """
        Ensure a PreRegister can be created successfully with valid data.
        """
        url = reverse('pre-register-create-list') + \
            f'{str(self.pre_register.id)}/'

        response = self.client.get(url, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['procedures']), 2)
        self.assertEqual(response.data['name'], 'John Doe')
        self.assertEqual(response.data['email'], 'johndoe@example.com')
        self.assertEqual(response.data['cpf'], self.cpf_test)
        self.assertEqual(response.data['phone'], '11987654321')
        self.assertEqual(response.data['status'], 'pending')
        self.assertEqual(
            response.data['procedures'][0]['procedure']['name'], 'Test Procedure'.upper())
        self.assertEqual(
            response.data['procedures'][0]['procedure']['price'], '100.00')
        self.assertEqual(
            response.data['procedures'][0]['quantity'], 1)

    def test_assignor_2_get_preregister_empty_list(self):
        self.authenticate(self.assignor_user_2)
        """
        Ensure a PreRegister can be created successfully with valid data.
        """
        response = self.client.get(
            reverse('pre-register-create-list'), format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_assignor_2_get_preregister_with_id_fails(self):
        self.authenticate(self.assignor_user_2)
        """
        Ensure a PreRegister can not be get successfully with valid data from another assignor.
        """
        url = reverse('pre-register-create-list') + \
            f'{str(self.pre_register.id)}/'

        response = self.client.get(url, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_drawee_get_preregister_fails(self):
        self.authenticate(self.drawee_user)
        """
        Ensure a PreRegister can be created successfully with valid data.
        """
        response = self.client.get(
            reverse('pre-register-create-list'), format='json')

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_drawee_get_preregister_with_id_fails(self):
        self.authenticate(self.drawee_user)
        """
        Ensure a PreRegister can be created successfully with valid data.
        """
        url = reverse('pre-register-create-list') + \
            f'{str(self.pre_register.id)}/'

        response = self.client.get(url, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
