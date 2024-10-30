from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from drawee.models import PreRegister
from assignor.models import Procedure, ProcedureCategory
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from utils.helpers import generate_cpf


class PreRegisterCreateListViewTest(APITestCase):
    def setUp(self):
        self.client = APIClient()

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
        self.procedure2 = Procedure.objects.create(
            name="Test Procedure 2",
            description="Test Procedure 2 Description",
            isActive=True,
            category_id=self.category.id,
            price=90.00
        )

        self.valid_preregister_payload = {
            "name": "John Doe",
            "email": "johndoe@example.com",
            "cpf": generate_cpf(),  # A valid CPF
            "phone": "11987654321",
            "status": "pending",
            "procedures": [{
                "procedure": self.procedure.id,
                "quantity": 1
            }]
        }
        self.valid_preregister_multiple_procedures_payload = {
            "name": "John Doe",
            "email": "johndoe@example.com",
            "cpf": generate_cpf(),  # A valid CPF
            "phone": "11987654321",
            "status": "pending",
            "procedures": [{
                "procedure": self.procedure2.id,
                "quantity": 32
            },
                {
                "procedure": self.procedure.id,
                "quantity": 1
            }]
        }

        # Invalid CPF (invalid because it has fewer than 11 characters)
        self.invalid_cpf_payload = {
            **self.valid_preregister_payload,  # Spread valid payload
            "cpf": "123456789",  # Invalid CPF (too short)
        }

        # Missing required field (email)
        self.missing_email_payload = {
            **self.valid_preregister_payload,
            "email": None,
        }

        # Invalid phone number (too short)
        self.invalid_phone_payload = {
            **self.valid_preregister_payload,
            "phone": "12345",  # Invalid phone number (too short)
        }

        # Duplicate CPF payload (will trigger unique constraint violation)
        self.duplicate_cpf_payload = {
            **self.valid_preregister_payload,
        }

    def test_create_preregister_success(self):
        """
        Ensure a PreRegister can be created successfully with valid data.
        """
        response = self.client.post(
            reverse('pre-register-create-list'), self.valid_preregister_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(PreRegister.objects.count(), 1)

    def test_create_preregister_multiples_procedures_success(self):
        """
        Ensure a PreRegister can be created successfully with valid data.
        """
        response = self.client.post(
            reverse('pre-register-create-list'), self.valid_preregister_multiple_procedures_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(PreRegister.objects.count(), 1)

    def test_create_preregister_invalid_cpf(self):
        """
        Ensure creating a PreRegister with invalid CPF fails.
        """
        response = self.client.post(
            reverse('pre-register-create-list'), self.invalid_cpf_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('cpf', response.data)

    def test_create_preregister_missing_email(self):
        """
        Ensure creating a PreRegister without an email fails.
        """
        response = self.client.post(
            reverse('pre-register-create-list'), self.missing_email_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', response.data)

    def test_create_preregister_invalid_phone(self):
        """
        Ensure creating a PreRegister with an invalid phone number fails.
        """
        response = self.client.post(
            reverse('pre-register-create-list'), self.invalid_phone_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('phone', response.data)

    def test_create_preregister_duplicate_cpf(self):
        """
        Ensure creating a PreRegister with a duplicate CPF fails.
        """
        # First, create a valid PreRegister
        self.client.post(reverse('pre-register-create-list'),
                         self.valid_preregister_payload, format='json')

        # Try to create another PreRegister with the same CPF
        response = self.client.post(
            reverse('pre-register-create-list'), self.duplicate_cpf_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('cpf', response.data)
