from rest_framework import status
from django.urls import reverse
from drawee.models import Address, Enterprise, Person, Business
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
            "mother_name": "Jane Doe",
            "father_name": "Robert Doe",
            "additional_phone": "91989079090",
            "phone": "91989079292"
        }
        self.person_data_2 = {
            "full_name": "Jane Smith",
            "email": "jane.smith@example.com",
            "birth_date": "1990-02-15",
            "birthplace": "Rio de Janeiro",
            "nationality": "BR",
            "profession": "Data Scientist",
            "income": "85000.00",
            "marital_status": "single",
            "mother_name": "Anna Smith",
            "father_name": "John Smith",
            "additional_phone": "91989079123",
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
            "business":
                {
                    "enterprise": {
                        "name": "Tech Corp",
                        "cnpj": "12345678000195",
                        "phone": "99995559876",
                        "email": "enterprise@business.com",
                    },
                    "admission_date": "2010-02-15",
                    "housing_type": "Owned"
                }

        }

        self.business_data_2 = {
            "business":
                {
                    "enterprise": {
                        "name": "My Company",
                        "cnpj": "16287067000199",
                        "phone": "99995559876",
                        "email": "enterprise@business.com",
                    },
                    "admission_date": "2010-02-15",
                    "housing_type": "Owned"
                }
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
        self.address_data_2 = {
            "address": {
                "street": "Av Paulista",
                "city": "São Paulo",
                "state": "SP",
                "country": "BR",
                "postal_code": "01311000",
                "number": "1578"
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
        self.valid_payload_no_business = {

            **self.person_data,
            **self.spouse_data,
            **self.address_data,
            **self.personal_document_data,
            "business": None
        }
        self.enterprise = Enterprise.objects.create(
            **self.business_data_2['business']['enterprise']
        )
        self.address = Address.objects.create(**self.address_data_2['address'])
        self.person = Person.objects.create(
            **self.person_data_2,
            address=self.address)

        self.business = Business.objects.create(
            enterprise=self.enterprise,
            person=self.person,
            admission_date="2010-02-15",
            housing_type="Owned"
        )

        self.valid_payload_with_enterprise_id = {

            **self.person_data,
            **self.spouse_data,
            **self.address_data,
            **self.personal_document_data,
            "business": {
                "enterprise": {
                    "id": self.enterprise.id
                },
                "admission_date": "2010-02-15",
                "housing_type": "Owned"
            }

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
        Ensure we can create a new person with valid data.
        """
        self.authenticate(self.admin_user)
        with patch('messages.services.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
            response = self.client.post(
                self.list_url, self.valid_payload, format='json')
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            self.assertIsNotNone(response.data["business"])
            self.assertEqual(response.data['full_name'], 'John Doe')

    def test_admin_create_person_sucess_no_spouse(self):
        """
        Ensure we can create a new person with valid data.
        """
        self.authenticate(self.admin_user)
        with patch('messages.services.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            response = self.client.post(
                self.list_url, self.valid_payload_no_spouse, format='json')

            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            self.assertEqual(response.data['full_name'], 'John Doe')
            self.assertIsNotNone(response.data["business"])

    def test_admin_create_person_sucess_with_null_spouse(self):
        """
        Ensure we can create a new person with valid data.
        """
        self.authenticate(self.admin_user)
        with patch('messages.services.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
            response = self.client.post(
                self.list_url, self.valid_payload_null_spouse, format='json')

            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            self.assertEqual(response.data['full_name'], 'John Doe')
            self.assertIsNotNone(response.data["business"])

    def test_admin_create_person_success_no_business(self):
        """
        Ensure we can create a new person passing no business data.
        """
        self.authenticate(self.admin_user)
        with patch('messages.services.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
            response = self.client.post(
                self.list_url, self.valid_payload_no_business, format='json')

            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            self.assertEqual(response.data['full_name'], 'John Doe')
            self.assertIsNone(response.data["business"])

    def test_admin_create_person_success_with_enterprise_id(self):
        """
        Ensure we can create a new person passing the enterprise id of an existing enterprise to vinculate the business and person.
        """
        self.authenticate(self.admin_user)
        with patch('messages.services.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
            response = self.client.post(
                self.list_url, self.valid_payload_with_enterprise_id, format='json')

            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            self.assertEqual(response.data['full_name'], 'John Doe')
            self.assertIsNotNone(response.data["business"])

    def test_admin_cant_create_person_with_enterprise_id_and_enterprise_data(self):
        """
        ensure we can't create a new person passing both the enterprise id and the enterprise cnpj, name, email and phone.
        """

        self.authenticate(self.admin_user)
        with patch('messages.services.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            self.valid_payload_with_enterprise_id['business']['enterprise']['cnpj'] = '12345678000195'
            self.valid_payload_with_enterprise_id['business']['enterprise']['phone'] = '99995559876'
            self.valid_payload_with_enterprise_id['business']['enterprise']['email'] = 'enterprise@business.com'

            response = self.client.post(
                self.list_url, self.valid_payload_with_enterprise_id, format='json')

            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_admin_create_person_fail(self):
        """
        Ensure we can't create a new person with invalid data.
        """
        self.authenticate(self.admin_user)

        with patch('messages.services.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            response = self.client.post(
                self.list_url, self.invalid_payload, format='json')
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_person_unauthorized_fails(self):
        """
        Ensure we can't create a new person without authentication.
        """

        with patch('messages.services.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
            self.client.force_authenticate(user=None)
            response = self.client.post(
                self.list_url, self.valid_payload, format='json')
            self.assertEqual(response.status_code,
                             status.HTTP_401_UNAUTHORIZED)

    def test_admin_create_person_missing_cpf_fails(self):
        """
        Ensure that a person cannot be created if the CPF is missing.
        """
        self.authenticate(self.admin_user)

        with patch('messages.services.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            response = self.client.post(
                self.list_url, self.payload_missing_cpf, format='json')
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            self.assertIn("At least one valid CPF is required.",
                          response.data['personal_documents'])

    def test_admin_create_person_missing_rg_fails(self):
        """
        Ensure that a person cannot be created if the RG is missing.
        """
        self.authenticate(self.admin_user)
        with patch('messages.services.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            response = self.client.post(
                self.list_url, self.payload_missing_rg, format='json')
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            self.assertIn("At least one valid RG is required.",
                          response.data['personal_documents'])

    def test_admin_create_person_with_creating_new_user_success(self):
        self.authenticate(self.admin_user)
        self.person_data = {
            **self.valid_payload,
            "user": None
        }
        with patch('messages.services.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            response = self.client.post(
                self.list_url, self.person_data, format='json')
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_admin_create_person_failure_on_sms_error(self):
        self.authenticate(self.admin_user)

        with patch('messages.services.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.side_effect = Exception("Failed to send SMS")

            response = self.client.post(
                self.list_url, self.valid_payload, format='json')
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            mock_send_sms.assert_called_once()

    def test_assignor_create_person_sucess(self):
        """
        Ensure we can create a new person with valid data.
        """
        self.authenticate(self.assignor_user)
        with patch('messages.services.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            response = self.client.post(
                self.list_url, self.valid_payload, format='json')
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            self.assertEqual(response.data['full_name'], 'John Doe')
            self.assertIsNotNone(response.data["business"])

    def test_assignor_create_person_sucess_no_spouse(self):
        """
        Ensure we can create a new person with valid data.
        """
        self.authenticate(self.assignor_user)
        with patch('messages.services.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            response = self.client.post(
                self.list_url, self.valid_payload_no_spouse, format='json')

            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            self.assertEqual(response.data['full_name'], 'John Doe')
            self.assertIsNotNone(response.data["business"])

    def test_assignor_create_person_sucess_with_null_spouse(self):
        """
        Ensure we can create a new person with null spouse.
        """
        self.authenticate(self.assignor_user)
        with patch('messages.services.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
            response = self.client.post(
                self.list_url, self.valid_payload_null_spouse, format='json')

            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            self.assertEqual(response.data['full_name'], 'John Doe')
            self.assertIsNotNone(response.data["business"])

    def test_assignor_create_person_success_no_business(self):
        """
        Ensure we can create a new person passing no business data.
        """
        self.authenticate(self.assignor_user)
        with patch('messages.services.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
            response = self.client.post(
                self.list_url, self.valid_payload_no_business, format='json')

            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            self.assertEqual(response.data['full_name'], 'John Doe')
            self.assertIsNone(response.data["business"])

    def test_assignor_create_person_success_with_enterprise_id(self):
        """
        Ensure we can create a new person passing the enterprise id of an existing enterprise to vinculate the business and person.
        """
        self.authenticate(self.assignor_user)
        with patch('messages.services.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
            response = self.client.post(
                self.list_url, self.valid_payload_with_enterprise_id, format='json')

            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            self.assertEqual(response.data['full_name'], 'John Doe')
            self.assertIsNotNone(response.data["business"])

    def test_assignor_cant_create_person_with_enterprise_id_and_enterprise_data(self):
        """
        ensure we can't create a new person passing both the enterprise id and the enterprise cnpj, name, email and phone.
        """

        self.authenticate(self.assignor_user)
        with patch('messages.services.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            self.valid_payload_with_enterprise_id['business']['enterprise']['cnpj'] = '12345678000195'
            self.valid_payload_with_enterprise_id['business']['enterprise']['phone'] = '99995559876'
            self.valid_payload_with_enterprise_id['business']['enterprise']['email'] = 'enterprise@business.com'

            response = self.client.post(
                self.list_url, self.valid_payload_with_enterprise_id, format='json')

            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_assignor_create_person_fail(self):
        """
        Ensure we can't create a new person with invalid data.
        """
        self.authenticate(self.assignor_user)
        with patch('messages.services.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            response = self.client.post(
                self.list_url, self.invalid_payload, format='json')
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_person_unauthorized_fails(self):
        """
        Ensure we can't create a new person without authentication.
        """

        self.client.force_authenticate(user=None)
        response = self.client.post(
            self.list_url, self.valid_payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_assignor_create_person_missing_cpf_fails(self):
        """
        Ensure that a person cannot be created if the CPF is missing.
        """
        self.authenticate(self.assignor_user)
        with patch('messages.services.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            response = self.client.post(
                self.list_url, self.payload_missing_cpf, format='json')
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            self.assertIn("At least one valid CPF is required.",
                          response.data['personal_documents'])

    def test_assignor_create_person_missing_rg_fails(self):
        """
        Ensure that a person cannot be created if the RG is missing.
        """
        self.authenticate(self.assignor_user)
        with patch('messages.services.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            response = self.client.post(
                self.list_url, self.payload_missing_rg, format='json')
            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            self.assertIn("At least one valid RG is required.",
                          response.data['personal_documents'])

    def test_drawee_create_assignor_person_success(self):
        """
        Ensure we can create a new person with valid data.
        """
        self.authenticate(self.drawee_user)
        with patch('messages.services.twilio_service.TwilioService.send_sms_message') as mock_send_sms:

            mock_send_sms.return_value = {
                "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

            response = self.client.post(
                self.list_url, self.valid_payload, format='json')
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
