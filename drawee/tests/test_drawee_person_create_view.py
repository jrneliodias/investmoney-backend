from rest_framework import status
from django.urls import reverse
from drawee.models import Person
from django.contrib.auth.models import User
from authentication.tests import BaseUserSetup
import json
from unittest.mock import patch


class DraweeCreateListViewTest(BaseUserSetup):
    def setUp(self):
        super().setUp()

        self.list_url = reverse('drawee-person-create-list')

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
            "phone": "91989079292"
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
            "address":
                {
                    "street": "123 Main St",
                    "city": "São Paulo",
                    "state": "SP",
                    "country": "BR",
                    "postal_code": "66093802",
                    "number": "123"
                }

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

    def test_admin_create_person_sucess(self):
        """
        Ensure we can create a new drawee with valid data.
        """
        self.authenticate(self.admin_user)

        response = self.client.post(
            self.list_url, self.valid_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEquals(Person.objects.count(), 1)
        self.assertEqual(Person.objects.get().full_name, 'John Doe')

    def test_admin_create_person_sucess_no_spouse(self):
        """
        Ensure we can create a new drawee with valid data.
        """
        self.authenticate(self.admin_user)
        with patch('messages.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            response = self.client.post(
                self.list_url, self.valid_payload_no_spouse, format='json')

            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            self.assertEquals(Person.objects.count(), 1)
            self.assertEqual(Person.objects.get().full_name, 'John Doe')

    def test_admin_create_person_sucess_with_null_spouse(self):
        """
        Ensure we can create a new drawee with valid data.
        """
        self.authenticate(self.admin_user)
        with patch('messages.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
            response = self.client.post(
                self.list_url, self.valid_payload_null_spouse, format='json')

            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            self.assertEquals(Person.objects.count(), 1)
            self.assertEqual(Person.objects.get().full_name, 'John Doe')

    def test_admin_create_person_fail(self):
        """
        Ensure we can't create a new drawee with invalid data.
        """
        self.authenticate(self.admin_user)

        with patch('messages.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            response = self.client.post(
                self.list_url, self.invalid_payload, format='json')
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            self.assertEquals(Person.objects.count(), 0)

    def test_create_person_unauthorized_fails(self):
        """
        Ensure we can't create a new drawee without authentication.
        """

        with patch('messages.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
            self.client.force_authenticate(user=None)
            response = self.client.post(
                self.list_url, self.valid_payload, format='json')
            self.assertEqual(response.status_code,
                             status.HTTP_401_UNAUTHORIZED)
            self.assertEquals(Person.objects.count(), 0)

    def test_admin_create_person_missing_cpf_fails(self):
        """
        Ensure that a drawee cannot be created if the CPF is missing.
        """
        self.authenticate(self.admin_user)

        with patch('messages.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            response = self.client.post(
                self.list_url, self.payload_missing_cpf, format='json')
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            self.assertIn("At least one valid CPF is required.",
                          response.data['personal_documents'])

    def test_admin_create_person_missing_rg_fails(self):
        """
        Ensure that a drawee cannot be created if the RG is missing.
        """
        self.authenticate(self.admin_user)
        with patch('messages.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            response = self.client.post(
                self.list_url, self.payload_missing_rg, format='json')
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            self.assertIn("At least one valid RG is required.",
                          response.data['personal_documents'])

    def test_admin_create_person_with_existing_user_sucess(self):
        """
        Ensure we can create a new drawee with valid data.
        """
        self.authenticate(self.admin_user)
        self.existing_person_user = User.objects.create_user(
            username="00913404209", password='00913')
        self.existing_person_user.groups.add(self.drawee_group)

        with patch('messages.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            response = self.client.post(
                self.list_url, self.valid_payload, format='json')
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            self.assertEquals(Person.objects.count(), 1)
            self.assertEqual(Person.objects.get().full_name, 'John Doe')

    def test_admin_create_person_with_creating_new_user_success(self):
        self.authenticate(self.admin_user)
        self.drawee_data = {
            **self.valid_payload,
            "user": None
        }
        with patch('messages.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            response = self.client.post(
                self.list_url, self.drawee_data, format='json')
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            self.assertEquals(Person.objects.count(), 1)

    def test_admin_create_person_failure_on_sms_error(self):
        self.authenticate(self.admin_user)

        with patch('messages.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.side_effect = Exception("Failed to send SMS")

            response = self.client.post(
                self.list_url, self.valid_payload, format='json')
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            mock_send_sms.assert_called_once()
            self.assertFalse(
                Person.objects.filter(
                    full_name=self.valid_payload['full_name'],
                    email=self.valid_payload['email'],
                    birth_date=self.valid_payload['birth_date'],
                    birthplace=self.valid_payload['birthplace'],
                    nationality=self.valid_payload['nationality'],
                    profession=self.valid_payload['profession'],
                    income=self.valid_payload['income'],
                    marital_status=self.valid_payload['marital_status'],
                    email_confirmation_code=self.valid_payload['email_confirmation_code'],
                    phone_confirmation_code=self.valid_payload['phone_confirmation_code'],
                    mother_name=self.valid_payload['mother_name'],
                    father_name=self.valid_payload['father_name'],
                    additional_phone=self.valid_payload['additional_phone'],
                    phone=self.valid_payload['phone'],
                ).exists()
            )

    def test_assignor_create_person_sucess(self):
        """
        Ensure we can create a new drawee with valid data.
        """
        self.authenticate(self.assignor_user)
        with patch('messages.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            response = self.client.post(
                self.list_url, self.valid_payload, format='json')
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            self.assertEquals(Person.objects.count(), 1)
            self.assertEqual(Person.objects.get().full_name, 'John Doe')

    def test_assignor_create_person_sucess_no_spouse(self):
        """
        Ensure we can create a new drawee with valid data.
        """
        self.authenticate(self.assignor_user)
        with patch('messages.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            response = self.client.post(
                self.list_url, self.valid_payload_no_spouse, format='json')

            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            self.assertEquals(Person.objects.count(), 1)
            self.assertEqual(Person.objects.get().full_name, 'John Doe')

    def test_assignor_create_person_sucess_with_null_spouse(self):
        """
        Ensure we can create a new drawee with valid data.
        """
        self.authenticate(self.assignor_user)
        with patch('messages.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
        response = self.client.post(
            self.list_url, self.valid_payload_null_spouse, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEquals(Person.objects.count(), 1)
        self.assertEqual(Person.objects.get().full_name, 'John Doe')

    def test_assignor_create_person_fail(self):
        """
        Ensure we can't create a new drawee with invalid data.
        """
        self.authenticate(self.assignor_user)
        with patch('messages.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

        response = self.client.post(
            self.list_url, self.invalid_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEquals(Person.objects.count(), 0)

    def test_create_person_unauthorized_fails(self):
        """
        Ensure we can't create a new drawee without authentication.
        """

        self.client.force_authenticate(user=None)
        response = self.client.post(
            self.list_url, self.valid_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEquals(Person.objects.count(), 0)

    def test_assignor_create_person_missing_cpf_fails(self):
        """
        Ensure that a drawee cannot be created if the CPF is missing.
        """
        self.authenticate(self.assignor_user)
        with patch('messages.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            response = self.client.post(
                self.list_url, self.payload_missing_cpf, format='json')
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            self.assertIn("At least one valid CPF is required.",
                          response.data['personal_documents'])

    def test_assignor_create_person_missing_rg_fails(self):
        """
        Ensure that a drawee cannot be created if the RG is missing.
        """
        self.authenticate(self.assignor_user)
        with patch('messages.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            response = self.client.post(
                self.list_url, self.payload_missing_rg, format='json')
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            self.assertIn("At least one valid RG is required.",
                          response.data['personal_documents'])

    def test_assignor_create_person_with_existing_user_sucess(self):
        """
        Ensure we can create a new drawee with valid data.
        """
        self.authenticate(self.assignor_user)
        with patch('messages.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
            self.existing_person_user = User.objects.create_user(
                username="00913404209", password='00913')
            self.existing_person_user.groups.add(self.drawee_group)

            response = self.client.post(
                self.list_url, self.valid_payload, format='json')
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            self.assertEquals(Person.objects.count(), 1)
            self.assertEqual(Person.objects.get().full_name, 'John Doe')

    def test_drawee_create_assignor_person_success(self):
        """
        Ensure we can create a new drawee with valid data.
        """
        self.authenticate(self.drawee_user)
        with patch('messages.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            response = self.client.post(
                self.list_url, self.valid_payload, format='json')
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
