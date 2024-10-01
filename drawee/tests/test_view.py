from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from drawee.models import Person, Spouse, Business, Address, PersonalDocument
from django.contrib.auth.models import User


class DraweeCreateListViewTest(APITestCase):
    def setUp(self):
        self.client = APIClient()

        # Create a user
        self.user = User.objects.create_user(
            username='testuser', password='testpass')

        # Authenticate the client using force_authenticate
        self.client.force_authenticate(user=self.user)

        self.list_url = reverse('drawee-create-list')
        self.valid_payload = {

            "full_name": "John Doe",
            "email": "a@gmail.com",
            "birth_date": "1980-01-01",
            "birthplace": "BR",
            "nationality": "Brazilian",
            "age": 40,
            "profession": "Software Engineer",
            "income": "75000.00",
            "marital_status": "Married",
            "email_confirmation_code": "ABC123",
            "phone_confirmation_code": "XYZ987",
            "mother_name": "Jane Doe",
            "father_name": "Robert Doe",
            "additional_phone": "5551234",
            "spouse": {
                "name": "Jane Doe",
                "nacionality": "Brazilian",
                "birthplace": "Brasil",
                "spouse_documents": [
                        {
                            "type_doc": "CPF",
                            "identification": "47468253439",
                            "document_issuer": "Government",
                            "issuer_date": "2005-06-30",
                            "issuer_state": "SP",
                            "issuing_institution": "POM"
                        }
                ]
            },
            "business": [
                {
                    "employer_name": "Tech Corp",
                    "cnpj": "12345678000195",
                    "phone": "99995559876",
                    "admission_date": "2010-02-15",
                    "residence_time": 10,
                    "housing_type": "Owned"
                }
            ],
            "addresses": [
                {
                    "address_line": "123 Main St",
                    "city": "São Paulo",
                    "state": "SP",
                    "country": "Brazil",
                    "postal_code": "01000-000",
                }
            ],
            "personal_documents": [
                {
                    "type_doc": "CPF",
                    "identification": "06018605864",
                    "document_issuer": "Government",
                    "issuer_date": "2005-06-30",
                    "issuer_state": "SP",
                    "issuing_institution": "POM"
                }
            ]

        }

        self.invalid_payload = {
            "full_name": "",
            "birth_date": "",
            "identification": ""
        }

    def test_create_drawee_sucess(self):
        """
        Ensure we can create a new drawee with valid data.
        """

        response = self.client.post(
            self.list_url, self.valid_payload, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEquals(Person.objects.count(), 1)
        self.assertEqual(Person.objects.get().full_name, 'John Doe')

    def test_create_drawee_fail(self):
        """
        Ensure we can't create a new drawee with invalid data.
        """

        response = self.client.post(
            self.list_url, self.invalid_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEquals(Person.objects.count(), 0)

    def test_create_drawee_duplicate_identification(self):
        """
        Ensure we can't create a new drawee with a duplicate identification.
        """

        # Create Person separately from related objects
        person_data = {
            "full_name": self.valid_payload["full_name"],
            "email": self.valid_payload["email"],
            "birth_date": self.valid_payload["birth_date"],
            "birthplace": self.valid_payload["birthplace"],
            "nationality": self.valid_payload["nationality"],
            "age": self.valid_payload["age"],
            "profession": self.valid_payload["profession"],
            "income": self.valid_payload["income"],
            "marital_status": self.valid_payload["marital_status"],
            "email_confirmation_code": self.valid_payload["email_confirmation_code"],
            "phone_confirmation_code": self.valid_payload["phone_confirmation_code"],
            "mother_name": self.valid_payload["mother_name"],
            "father_name": self.valid_payload["father_name"],
            "additional_phone": self.valid_payload["additional_phone"]
        }
        person = Person.objects.create(**person_data)

        spouse_data = {
            "name": self.valid_payload["spouse"]["name"],
            "nacionality": self.valid_payload["spouse"]["nacionality"],
            "birthplace": self.valid_payload["spouse"]["birthplace"]
        }
        spouse = Spouse.objects.create(user=person, **spouse_data)
        for spouse_document_data in self.valid_payload["spouse"]["spouse_documents"]:
            PersonalDocument.objects.create(
                user=person, spouse=spouse, **spouse_document_data)

        for business_data in self.valid_payload["business"]:
            Business.objects.create(person=person, **business_data)

        for address_data in self.valid_payload["addresses"]:
            Address.objects.create(person=person, **address_data)

        for document_data in self.valid_payload["personal_documents"]:
            PersonalDocument.objects.create(user=person, **document_data)

        response = self.client.post(
            self.list_url, self.valid_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEquals(Person.objects.count(), 1)

    def test_create_drawee_unauthorized(self):
        """
        Ensure we can't create a new drawee without authentication.
        """

        self.client.force_authenticate(user=None)
        response = self.client.post(
            self.list_url, self.valid_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEquals(Person.objects.count(), 0)
