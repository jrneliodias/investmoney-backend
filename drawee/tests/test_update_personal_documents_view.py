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


class PersonUpdatePersonalDocumentsTest(APITestCase):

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

        # URL for updating the person
        self.url = reverse('drawee-update', kwargs={'id': self.person.pk})

    def test_update_personal_document(self):

        # Payload for updating one personal document
        new_identification_number = generate_cpf()
        updated_documents = {
            "personal_documents": [
                {
                    "id": self.document1.id,  # Updating the CPF document
                    "type_doc": "CPF",
                    "identification_number": new_identification_number,  # New CPF
                }
            ]
        }

        # Send a PATCH request to update the personal document
        response = self.client.patch(
            self.url, data=updated_documents, format='json')

        # Assert that the request was successful
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Refresh the personal document from the database

        self.document1.refresh_from_db()

        # Assert that the document was updated correctly
        self.assertEqual(self.document1.identification_number,
                         new_identification_number)

    def test_update_personal_RG_document(self):

        # Payload for updating one personal document
        new_identification_number = 'new_number'
        updated_documents = {
            "personal_documents": [
                {
                    "id": self.document2.id,  # Updating the CPF document
                    "type_doc": "RG",
                    "identification_number": new_identification_number,  # New CPF
                }
            ]
        }

        # Send a PATCH request to update the personal document
        response = self.client.patch(
            self.url, data=updated_documents, format='json')

        # Assert that the request was successful
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Refresh the personal document from the database

        self.document2.refresh_from_db()

        # Assert that the document was updated correctly
        self.assertEqual(self.document2.identification_number,
                         new_identification_number)

    def test_update_nonexistent_document(self):
        # Payload trying to update a nonexistent document
        updated_documents = {
            "personal_documents": [
                {
                    "id": 999,  # This ID does not exist
                    "type_doc": "CPF",
                    "identification_number": "09674045090",
                    "issuer_date": "2015-01-01"
                }
            ]
        }

        # Send a PATCH request with invalid document ID
        response = self.client.patch(
            self.url, data=updated_documents, format='json')

        # Assert that the request fails
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn(
            "PersonalDocument with id 999 does not exist", str(response.data))
