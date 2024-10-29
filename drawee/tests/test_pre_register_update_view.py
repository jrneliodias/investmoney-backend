from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from drawee.models import PreRegister
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from utils.helpers import generate_cpf
from assignor.models import Procedure, ProcedureCategory


class PreRegisterUpdateViewTest(APITestCase):
    def setUp(self):
        self.client = APIClient()
        # Create a user and authenticate the client
        self.user = User.objects.create_user(
            username='jrneliodias', password='admin@2024')
        refresh = RefreshToken.for_user(self.user)
        self.access_token = str(refresh.access_token)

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

        # Create a valid PreRegister instance
        self.preregister = PreRegister.objects.create(
            name="John Doe",
            email="johndoe@example.com",
            cpf=generate_cpf(),
            phone="11987654321",
            status="pending",
            procedure=self.procedure
        )

        # Valid update payload
        self.valid_update_payload = {
            "name": "Jane Doe",
            "email": "janedoe@example.com",
            "phone": "11998765432",
            "cpf": generate_cpf(),
            "status": "pending",
            "procedure": self.procedure.id
        }
        self.valid_update_only_status = {
            "status": "registred"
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
                                  kwargs={'id': self.preregister.id})

    def test_update_preregister_success(self):
        """
        Ensure a PreRegister can be updated successfully with valid data.
        """
        response = self.client.put(
            self.update_url,
            self.valid_update_payload, format='json'
        )

        self.preregister.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.preregister.name,
                         self.valid_update_payload['name'])
        self.assertEqual(self.preregister.email,
                         self.valid_update_payload['email'])
        self.assertEqual(self.preregister.phone,
                         self.valid_update_payload['phone'])
        self.assertEqual(self.preregister.status,
                         self.valid_update_payload['status']),

    def test_update_preregister_status(self):
        """
        Ensure a PreRegister status  can be updated successfully with registred.
        """
        response = self.client.patch(
            self.update_url,
            self.valid_update_only_status, format='json'
        )

        self.preregister.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.preregister.status,
                         self.valid_update_only_status['status'])

    def test_update_preregister_invalid_cpf(self):
        """
        Ensure updating a PreRegister with an invalid CPF fails.
        """
        response = self.client.patch(
            self.update_url,
            self.invalid_cpf_update_payload, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('cpf', response.data)

    def test_update_preregister_missing_email(self):
        """
        Ensure updating a PreRegister without an email fails.
        """
        response = self.client.patch(
            self.update_url,
            self.missing_email_update_payload, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', response.data)
