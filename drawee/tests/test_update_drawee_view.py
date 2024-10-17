from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from drawee.models import Person, Address, Business, PersonalDocument, Spouse
from django.contrib.auth.models import User
import json


class PersonUpdateViewTest(APITestCase):
    def setUp(self):
        # Create user and authenticate
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser', password='testpass')
        self.client.force_authenticate(user=self.user)

        # Create initial Person, Address, Business, and PersonalDocument objects
        self.address = Address.objects.create(
            street="Old St", number=10, city="Old City", state="PA",
            country="BR", postal_code="12345678"
        )
        self.person = Person.objects.create(
            full_name="John Old", email="old@gmail.com", birth_date="1990-01-01",
            birthplace="Old City", nationality="BR", profession="Old Profession", income=50000,
            marital_status="single", email_confirmation_code="OLD123", phone_confirmation_code="OLD987",
            mother_name="Old Mother", father_name="Old Father", additional_phone="5551234", phone="5554321",
            address=self.address
        )
        self.business = Business.objects.create(
            person=self.person, employer_name="Old Corp", cnpj="12345678000195", phone="5556789",
            admission_date="2005-01-01", housing_type="Rent"
        )
        self.personal_document = PersonalDocument.objects.create(
            user=self.person, type_doc="CPF", identification_number="12345678909"
        )

        # URL for update endpoint
        self.url = reverse('drawee-update', kwargs={'id': self.person.pk})

        self.spouse = Spouse.objects.create(
            user=self.person,
            name="Jane Doe",
            nationality="BR",
            birthplace="Rio de Janeiro"
        )

        # Create a PersonalDocument object for the spouse
        self.spouse_document = PersonalDocument.objects.create(
            spouse=self.spouse,
            type_doc="CPF",
            identification_number="12345678900"
        )

        # Data for update tests

    def test_update_full_name(self):
        # Test updating the full_name field
        response = self.client.patch(
            self.url, data={"full_name": "John Doe"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.person.refresh_from_db()
        self.assertEqual(self.person.full_name, "John Doe")

    def test_update_email(self):
        # Test updating the email field
        response = self.client.patch(
            self.url, data={"email": "a@gmail.com"}, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.person.refresh_from_db()
        self.assertEqual(self.person.email, "a@gmail.com")

    def test_update_birth_date(self):
        # Test updating the birth_date field
        response = self.client.patch(
            self.url, data={"birth_date": "2004-10-16"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.person.refresh_from_db()
        self.assertEqual(str(self.person.birth_date), "2004-10-16")

    def test_update_address(self):
        # Test updating the address field
        new_address = {
            "street": "123 Main St",
            "number": 12,
            "city": "São Paulo",
            "state": "SP",
            "country": "BR",
            "postal_code": "66093802"
        }
        response = self.client.patch(
            self.url, data={"address": new_address}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.person.refresh_from_db()
        self.assertEqual(self.person.address.street, "123 Main St")
        self.assertEqual(self.person.address.number, '12')

    def test_update_business(self):
        # Test updating the business field
        new_business = [
            {
                "employer_name": "Tech Corp",
                "cnpj": "28042102000199",
                "phone": "99995559876",
                "admission_date": "2010-02-15",
                "housing_type": "Owned"
            }
        ]
        response = self.client.patch(
            self.url, data={"business": new_business}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.person.refresh_from_db()
        self.assertEqual(
            self.person.business.first().employer_name, "Tech Corp")

    def test_update_personal_documents(self):
        # Test updating personal_documents
        new_documents = [
            {
                "type_doc": "CPF",
                "identification_number": "87640130654",
                "issuer_date": None,
                "issuer_state": None,
                "issuing_institution": None
            },
            {
                "type_doc": "RG",
                "identification_number": "1233123",
                "issuer_date": "2014-10-01",
                "issuer_state": "SP",
                "issuing_institution": "SSP"
            }

        ]
        response = self.client.patch(
            self.url, data={"personal_documents": new_documents}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.person.refresh_from_db()

        # Assert the CPF document's identification number
        cpf_document = self.person.personal_documents.filter(
            type_doc="CPF").first()
        self.assertIsNotNone(cpf_document)
        self.assertEqual(cpf_document.identification_number, "87640130654")

        # Assert the RG document's identification number
        rg_document = self.person.personal_documents.filter(
            type_doc="RG").first()
        self.assertIsNotNone(rg_document)
        self.assertEqual(rg_document.identification_number, "1233123")

    def test_update_cpf(self):
        # Test updating personal_documents
        new_documents = [
            {
                "type_doc": "CPF",
                "identification_number": "87640130654",
                "issuer_date": None,
                "issuer_state": None,
                "issuing_institution": None
            }
        ]
        response = self.client.patch(
            self.url, data={"personal_documents": new_documents}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.person.refresh_from_db()

        # Assert the CPF document's identification number
        cpf_document = self.person.personal_documents.filter(
            type_doc="CPF").first()
        self.assertIsNotNone(cpf_document)
        self.assertEqual(cpf_document.identification_number, "87640130654")

    def test_update_RG(self):
        # Test updating personal_documents
        new_documents = [
            {
                "type_doc": "RG",
                "identification_number": "1233123",
                "issuer_date": "2014-10-01",
                "issuer_state": "SP",
                "issuing_institution": "SSP"
            }
        ]
        response = self.client.patch(
            self.url, data={"personal_documents": new_documents}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.person.refresh_from_db()

        # Assert the CPF document's identification number
        rg_document = self.person.personal_documents.filter(
            type_doc="RG").first()
        self.assertIsNotNone(rg_document)
        self.assertEqual(rg_document.identification_number, "1233123")
