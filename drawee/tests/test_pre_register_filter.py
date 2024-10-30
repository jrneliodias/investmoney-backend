from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from drawee.models import PreRegister
from assignor.models import Procedure, ProcedureCategory, PreRegisterProcedure
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken


class PreRegisterFilterTest(APITestCase):
    def setUp(self):
        self.client = APIClient()
        # Authenticate the client using force_authenticate

        self.user = User.objects.create_user(
            username='jrneliodias', password='admin@2024')

        refresh = RefreshToken.for_user(self.user)

        self.access_token = str(refresh.access_token)

        # Authenticate the client using the JWT token
        self.client.credentials(
            HTTP_AUTHORIZATION='Bearer ' + self.access_token)

        self.category = ProcedureCategory.objects.create(
            name="Test Category"
        )

        self.procedure = Procedure.objects.create(
            name="Test Procedure",
            description="Test Procedure Description",
            isActive=True,
            category_id=self.category.id,
            price=100.00
        )

        self.pre_register = PreRegister.objects.create(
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
            name="Jane Doe",
            email="jane@example.com",
            cpf="13404209009",
            phone="0987654321",
            status="registred",

        )
        self.pre_register_procedure_2 = PreRegisterProcedure.objects.create(
            pre_register=self.pre_register_2,
            procedure=self.procedure,
            quantity=3
        )

    def test_filter_by_cpf(self):
        """Test filtering by CPF."""
        url = reverse(
            'pre-register-create-list')  # Update with your actual URL name
        response = self.client.get(url, {'cpf': '009'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Both records should match '009'
        self.assertEqual(len(response.data), 2)

    def test_filter_by_status(self):
        """Test filtering by status."""
        url = reverse('pre-register-create-list')
        response = self.client.get(url, {'status': 'pending'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['status'], 'pending')

    def test_filter_by_name(self):
        """Test filtering by name."""
        url = reverse('pre-register-create-list')
        response = self.client.get(url, {'name': 'Jane'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'], 'Jane Doe')

    def test_filter_by_email(self):
        """Test filtering by email."""
        url = reverse('pre-register-create-list')
        response = self.client.get(
            url, {'email': 'jane@example.com'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data
                         [0]['email'], 'jane@example.com')

    def test_filter_by_phone(self):
        """Test filtering by phone."""
        url = reverse('pre-register-create-list')
        response = self.client.get(url, {'phone': '1234'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['phone'], '1234567890')

    def test_filter_by_q(self):
        """Test filtering by the 'q' parameter across multiple fields."""
        url = reverse(
            'pre-register-create-list')  # Update with your actual URL name
        response = self.client.get(url, {'q': '009'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Both records should match '009'
        self.assertEqual(len(response.data), 2)
