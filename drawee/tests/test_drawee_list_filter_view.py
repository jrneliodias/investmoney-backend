from rest_framework.test import APITestCase, APIClient
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from drawee.models import Person, Spouse, PersonalDocument, Address, Business
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken
from utils.helpers import generate_cpf
from django.contrib.auth.models import User
import json


class DraweeFilterTest(APITestCase):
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

        self.address = Address.objects.create(
            street="Street",
            city="City",
            state="SP",
            country="BR",
            postal_code="12345678",
            number="123"
        )
        # Create a person instance
        self.person = Person.objects.create(
            full_name="John Doe",
            email="john@example.com",
            phone="5551234567",
            birth_date="1990-01-01",
            birthplace="City",
            nationality="BR",
            profession="Engineer",
            income="75000.00",
            marital_status="married",
            mother_name="Jane Doe",
            father_name="Robert Doe",
            email_confirmation_code="CODE123",
            phone_confirmation_code="CODE456",
            additional_phone="5559876543",
            address_id=self.address.id
        )

        # Create a spouse for the person
        self.spouse = Spouse.objects.create(
            user=self.person,
            name="Jane Doe",
            nationality="BR",
            birthplace="City",
        )

        # Create initial personal documents for the person
        self.document1 = PersonalDocument.objects.create(
            user=self.person,
            type_doc="CPF",
            identification_number="01409862003",
        )

        self.document2 = PersonalDocument.objects.create(
            user=self.person,
            type_doc="RG",
            identification_number="987654321",
            issuer_date="2010-06-30",
            issuer_state="SP",
            issuing_institution="SSP",

        )
        self.address2 = Address.objects.create(
            street="Avenue",
            city="New City",
            state="RJ",
            country="BR",
            postal_code="87654321",
            number="456"
        )

        # Create another person instance
        self.person2 = Person.objects.create(
            full_name="Alice Doe",
            email="alice.smith@example.com",
            phone="5559876543",
            birth_date="1985-05-15",
            birthplace="New City",
            nationality="BR",
            profession="Doctor",
            income="120000.00",
            marital_status="single",
            mother_name="Sarah Smith",
            father_name="David Smith",
            email_confirmation_code="CONFIRM123",
            phone_confirmation_code="CONFIRM789",
            additional_phone="5556543210",
            address_id=self.address2.id
        )

        # Create a spouse for the new person
        self.spouse2 = Spouse.objects.create(
            user=self.person2,
            name="Michael Smith",
            nationality="BR",
            birthplace="New City",
        )

        # Create initial personal documents for the new person
        self.document3 = PersonalDocument.objects.create(
            user=self.person2,
            type_doc="CPF",
            identification_number="11223344556",
        )

        self.document4 = PersonalDocument.objects.create(
            user=self.person2,
            type_doc="RG",
            identification_number="876543210",
            issuer_date="2008-04-15",
            issuer_state="RJ",
            issuing_institution="SSP",
        )

        # URL for updating the person
        self.list_url = reverse('drawee-create-list')

    def test_filter_by_name(self):
        """Test filtering drawees by name."""
        response = self.client.get(f"{self.list_url}?q=John")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['full_name'], 'John Doe')

    def test_filter_by_full_identification_number(self):
        """Test filtering drawees by CPF number."""
        response = self.client.get(
            f"{self.list_url}?q={self.document1.identification_number}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['full_name'], 'John Doe')

    def test_filter_by_partial_identification_number(self):
        """Test filtering drawees by CPF number."""
        response = self.client.get(
            f"{self.list_url}?q={self.document1.identification_number[0:3]}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['full_name'], 'John Doe')

    def test_filter_by_partial_name(self):
        """Test filtering drawees by partial name."""
        response = self.client.get(
            f"{self.list_url}?q={self.person2.full_name[0:3]}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]['full_name'], self.person2.full_name)

    def test_filter_by_partial_identification_number(self):
        """Test filtering drawees by partial identification number."""
        response = self.client.get(
            f"{self.list_url}?q={self.document3.identification_number[0:5]}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['full_name'], self.person2.full_name)
        self.assertEqual(
            response.data[0]['personal_documents'][0]['identification_number'], self.document3.identification_number
        )

    def test_filter_by_combined_fields(self):
        """Test filtering drawees using combined fields (name and identification number)."""
        response = self.client.get(f"{self.list_url}?q=Doe")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Both John and Jane should match
        self.assertEqual(len(response.data), 2)

    def test_no_results(self):
        """Test filtering with no matching results."""
        response = self.client.get(f"{self.list_url}?q=NonExistentName")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_no_results_with_identification_number(self):
        """Test filtering with no matching results."""
        response = self.client.get(f"{self.list_url}?q=999999999")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)
