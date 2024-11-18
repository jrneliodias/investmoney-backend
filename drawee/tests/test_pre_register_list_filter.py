from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from drawee.models import PreRegister
from assignor.models import Procedure, ProcedureCategory, PreRegisterProcedure
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from authentication.tests import BaseUserSetup
from utils.helpers import generate_cpf
import json


class PreRegisterListFilterTest(BaseUserSetup):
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

        self.pre_register = PreRegister.objects.create(
            assignor=self.assignor,
            name="John Doe",
            email="john@example.com",
            cpf="00913404209",
            phone="1234567890",
            status="pending",

        )
        self.pre_register_procedure = PreRegisterProcedure.objects.create(
            pre_register=self.pre_register,
            procedure=self.procedure,
            quantity=1
        )
        self.pre_register_2 = PreRegister.objects.create(
            assignor=self.assignor,
            name="Jane Doe",
            email="jane@example.com",
            cpf=generate_cpf(),
            phone="0987654321",
            status="registred",
        )

        self.pre_register_procedure_2 = PreRegisterProcedure.objects.create(
            pre_register=self.pre_register_2,
            procedure=self.procedure,
            quantity=3
        )

        self.procedure_assignor_2 = Procedure.objects.create(
            assignor=self.assignor_2,
            name="Test Procedure 2",
            description="Test Procedure 2 Description",
            isActive=True,
            category_id=self.category.id,
            price=90.00
        )

        self.pre_register_assignor_2 = PreRegister.objects.create(
            assignor=self.assignor_2,
            name="John Doe 2",
            email="john@example.com",
            cpf=generate_cpf(),
            phone="1234567890",
            status="pending",
        )

        self.pre_register_procedure_assignor_2 = PreRegisterProcedure.objects.create(
            pre_register=self.pre_register_assignor_2,
            procedure=self.procedure_assignor_2,
            quantity=11
        )

    def test_admin_list_pre_register_success(self):
        self.authenticate(self.admin_user)
        """Test filtering by CPF."""
        url = reverse(
            'pre-register-create-list')  # Update with your actual URL name
        response = self.client.get(url, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 3)
        # Both records should match '009'

    def test_admin_filter_by_cpf_success(self):
        self.authenticate(self.admin_user)
        """Test filtering by CPF."""
        url = reverse(
            'pre-register-create-list')  # Update with your actual URL name
        response = self.client.get(url, {'cpf': '009'}, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreater(len(response.data), 0)

    def test_admin_filter_by_status_success(self):
        """Test filtering by status."""
        self.authenticate(self.admin_user)
        url = reverse('pre-register-create-list')
        response = self.client.get(url, {'status': 'pending'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
        self.assertEqual(response.data[0]['status'], 'pending')

    def test_admin_filter_by_name_success(self):
        self.authenticate(self.admin_user)
        """Test filtering by name."""
        url = reverse('pre-register-create-list')
        response = self.client.get(url, {'name': 'Jane'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'], 'Jane Doe')

    def test_admin_filter_by_email_success(self):
        self.authenticate(self.admin_user)
        """Test filtering by email."""
        url = reverse('pre-register-create-list')
        response = self.client.get(
            url, {'email': 'jane@example.com'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data
                         [0]['email'], 'jane@example.com')

    def test_admin_filter_by_phone_success(self):
        self.authenticate(self.admin_user)
        """Test filtering by phone."""
        url = reverse('pre-register-create-list')
        response = self.client.get(url, {'phone': '1234'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
        self.assertEqual(response.data[0]['phone'], '1234567890')

    def test_admin_filter_by_q_success(self):
        self.authenticate(self.admin_user)
        """Test filtering by the 'q' parameter across multiple fields."""
        url = reverse(
            'pre-register-create-list')  # Update with your actual URL name
        response = self.client.get(url, {'q': '009'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Both records should match '009'
        self.assertGreater(len(response.data), 0)

    def test_assignor_list_pre_register_success(self):
        self.authenticate(self.assignor_user)
        """Test filtering by CPF."""
        url = reverse(
            'pre-register-create-list')  # Update with your actual URL name
        response = self.client.get(url, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Both records should match '009'
        self.assertGreater(len(response.data), 0)

    def test_assignor_2_list_pre_register_success(self):
        self.authenticate(self.assignor_user_2)
        """Test filtering by CPF."""
        url = reverse(
            'pre-register-create-list')  # Update with your actual URL name
        response = self.client.get(url, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Both records should match '009'
        self.assertGreater(len(response.data), 0)

    def test_assignor_filter_pre_register_by_name_success(self):
        self.authenticate(self.assignor_user)
        """Test filtering by CPF."""
        url = reverse(
            'pre-register-create-list')  # Update with your actual URL name
        response = self.client.get(
            url, {'email': 'john@example.com'}, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Both records should match '009'
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['email'], 'john@example.com')

    def test_drawee_list_pre_register_fails(self):
        self.authenticate(self.drawee_user)
        """Test filtering by CPF."""
        url = reverse(
            'pre-register-create-list')  # Update with your actual URL name
        response = self.client.get(url, format='json')

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
