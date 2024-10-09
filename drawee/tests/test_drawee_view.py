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
        self.person_data = {
            "full_name": "John Doe",
            "email": "a@gmail.com",
            "birth_date": "1980-01-01",
            "birthplace": "São Paulo",
            "nationality": "BR",
            "profession": "Software Engineer",
            "income": "75000.00",
            "marital_status": "married",
            "email_confirmation_code": "ABC123",
            "phone_confirmation_code": "XYZ987",
            "mother_name": "Jane Doe",
            "father_name": "Robert Doe",
            "additional_phone": "5551234",
        }

        self.spouse_data = {
            "spouse": {
                "name": "Jane Doe",
                "nationality": "BR",
                "birthplace": "Santo André",
                "spouse_documents": [
                    {
                        "type_doc": "CPF",
                        "identification_number": "47468253439",
                    }
                ]
            },
        }
        self.business_data = {
            "business": [
                {
                    "employer_name": "Tech Corp",
                    "cnpj": "12345678000195",
                    "phone": "99995559876",
                    "admission_date": "2010-02-15",
                    "housing_type": "Owned"
                }
            ],
        }
        self.address_data = {
            "addresses": [
                {
                    "address_line": "123 Main St",
                    "city": "São Paulo",
                    "state": "SP",
                    "country": "BR",
                    "postal_code": "66093802",
                }
            ],
        }

        self.personal_document_data = {
            "personal_documents": [
                {
                    "type_doc": "CPF",
                    "identification_number": "00913404209",
                    "issuer_date": "2005-06-30",
                },
                {
                    "type_doc": "RG",
                    "identification_number": "123456789",
                    "issuer_date": "2005-06-30",
                    "issuer_state": "SP",
                    "issuing_institution": "SSP",
                    "issuer_date": "2021-01-01",
                }
            ]}

        # Valid CPF and RG personal documents
        self.personal_document_data_valid = {
            "personal_documents": [
                {
                    "type_doc": "CPF",
                    "identification_number": "12345678909",
                    "issuer_date": "2005-06-30",
                },
                {
                    "type_doc": "RG",
                    "identification_number": "123456789",
                    "issuer_date": "2021-01-01",
                    "issuer_state": "SP",
                    "issuing_institution": "SSP"
                }
            ]
        }

        # Missing CPF
        self.personal_document_data_missing_cpf = {
            "personal_documents": [
                {
                    "type_doc": "RG",
                    "identification_number": "123456789",
                    "issuer_date": "2021-01-01",
                    "issuer_state": "SP",
                    "issuing_institution": "SSP"
                }
            ]
        }

        # Missing RG
        self.personal_document_data_missing_rg = {
            "personal_documents": [
                {
                    "type_doc": "CPF",
                    "identification_number": "12345678909",
                    "issuer_date": None,
                    "issuer_state": None,
                    "issuing_institution": None
                }
            ]
        }

        self.valid_payload = {

            **self.person_data,
            **self.spouse_data,
            **self.business_data,
            **self.address_data,
            **self.personal_document_data



        }
        self.valid_payload_no_spouse = {

            **self.person_data,
            **self.business_data,
            **self.address_data,
            **self.personal_document_data

        }
        self.valid_payload_null_spouse = {

            **self.person_data,
            **self.business_data,
            **self.address_data,
            **self.personal_document_data,
            "spouse": None

        }
        self.payload_missing_cpf = {
            **self.person_data,
            **self.business_data,
            **self.address_data,
            **self.personal_document_data_missing_cpf
        }

        self.payload_missing_rg = {
            **self.person_data,
            **self.business_data,
            **self.address_data,
            **self.personal_document_data_missing_rg
        }

        self.invalid_payload = {
            "full_name": "",
            "birth_date": "",
            "identification_number": ""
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

    def test_create_drawee_sucess_no_spouse(self):
        """
        Ensure we can create a new drawee with valid data.
        """

        response = self.client.post(
            self.list_url, self.valid_payload_no_spouse, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEquals(Person.objects.count(), 1)
        self.assertEqual(Person.objects.get().full_name, 'John Doe')

    def test_create_drawee_sucess_with_null_spouse(self):
        """
        Ensure we can create a new drawee with valid data.
        """

        response = self.client.post(
            self.list_url, self.valid_payload_null_spouse, format='json')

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
            "nationality": self.valid_payload["spouse"]["nationality"],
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

    def test_create_drawee_missing_cpf(self):
        """
        Ensure that a drawee cannot be created if the CPF is missing.
        """
        response = self.client.post(
            self.list_url, self.payload_missing_cpf, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("At least one valid CPF is required.",
                      response.data['personal_documents'])

    def test_create_drawee_missing_rg(self):
        """
        Ensure that a drawee cannot be created if the RG is missing.
        """
        response = self.client.post(
            self.list_url, self.payload_missing_rg, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("At least one valid RG is required.",
                      response.data['personal_documents'])
