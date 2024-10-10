from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from drawee.models import PreRegister, Drawee, Address
from assignor.models import Assignor
from django.contrib.auth.models import User


class PreRegisterCreateListViewTest(APITestCase):
    def setUp(self):
        self.client = APIClient()

        # Create a user
        self.user = User.objects.create_user(
            username='testuser', password='testpass')

        # Authenticate the client using force_authenticate
        self.client.force_authenticate(user=self.user)

        self.list_url = reverse('drawee-create-list')

     # Create a Drawee instance to be linked to the PreRegister
        # Create related Address and Assignor
        address = Address.objects.create(
            person_id=1,
            street='123 Main St',
            city='São Paulo',
            state='SP',
            country='BR',
            postal_code='01000-000'
        )

        self.assignor = Assignor.objects.create(
            fantasy_name="Test Assignor",
            social_reason="Assignor Ltd",
            cnpj="12345678000195",
            address=address,
            phone="5555555555",
            email="assignor@example.com"
        )

        # Create a Drawee instance linked to the Assignor
        self.drawee = Drawee.objects.create(
            person_id=1,
            assignor=self.assignor,
            status='pending'
        )

        # Define valid payload for PreRegister
        self.valid_payload = {
            "drawee": self.drawee.id,
            "name": "John Doe",
            "email": "johndoe@example.com",
            "phone": "12345678901",
            "register_link": "https://example.com/register/123",
            "status": "pending"
        }

        # Define invalid payload (invalid email, invalid phone)
        self.invalid_payload = {
            "drawee": self.drawee.id,
            "name": "Jane Doe",
            "email": "invalid-email",  # Invalid email
            "phone": "123",            # Invalid phone
            "register_link": "https://example.com/register/123",
            "status": "pending"
        }

        # Replace with your actual URL name
        self.create_url = reverse('pre-register-create')

    def test_create_pre_register_success(self):
        response = self.client.post(
            self.create_url, data=self.valid_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(PreRegister.objects.count(), 1)

    def test_create_pre_register_invalid(self):
        response = self.client.post(
            self.create_url, data=self.invalid_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(PreRegister.objects.count(), 0)
