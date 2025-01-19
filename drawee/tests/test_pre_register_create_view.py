from unittest.mock import patch
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from drawee.models import PreRegister
from assignor.models import Procedure, ProcedureCategory
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from utils.helpers import generate_cpf
from authentication.tests import BaseUserSetup


class PreRegisterCreateListViewTest(BaseUserSetup):
    def setUp(self):
        super().setUp()

        self.category = ProcedureCategory.objects.create(
            name="Test Category"
        )

        self.procedure = Procedure.objects.create(
            assignor=self.assignor,
            name="Test Procedure",
            description="Test Procedure Description",
            isActive=True,
            category_id=self.category.id,
            price=100.00
        )
        self.procedure2 = Procedure.objects.create(
            assignor=self.assignor,
            name="Test Procedure 2",
            description="Test Procedure 2 Description",
            isActive=True,
            category_id=self.category.id,
            price=90.00
        )

        self.valid_preregister_payload = {
            "assignor": self.assignor.id,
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
            "assignor": self.assignor.id,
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

        self.create_url = reverse('pre-register-create-list')

    def test_admin_create_preregister_success(self):
        self.authenticate(self.admin_user)
        with patch('messages.services.sendgrid_service.SendGridService.send_email') as mock_send_email:
            mock_send_email.return_value = {
                "message": "email send successfully"
            }
            with patch('messages.services.twilio_service.TwilioService.send_whatsapp_drawee_login') as mock_send_whatsapp:

                mock_send_whatsapp.return_value = {
                    "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
                """
            Ensure a PreRegister can be created successfully with valid data.
            """

                response = self.client.post(
                    self.create_url,
                    self.valid_preregister_payload, format='json')
                self.assertEqual(response.status_code, status.HTTP_201_CREATED)
                self.assertEqual(PreRegister.objects.count(), 1)

    def test_admin_create_preregister_multiples_procedures_success(self):
        self.authenticate(self.admin_user)
        with patch('messages.services.sendgrid_service.SendGridService.send_email') as mock_send_email:
            mock_send_email.return_value = {
                "message": "email send successfully"
            }
            with patch('messages.services.twilio_service.TwilioService.send_whatsapp_drawee_login') as mock_send_whatsapp:

                mock_send_whatsapp.return_value = {
                    "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
                """
            Ensure a PreRegister can be created successfully with valid data.
            """

                response = self.client.post(
                    self.create_url,
                    self.valid_preregister_multiple_procedures_payload, format='json')
                self.assertEqual(response.status_code, status.HTTP_201_CREATED)
                self.assertEqual(PreRegister.objects.count(), 1)

    def test_admin_create_preregister_invalid_cpf(self):
        self.authenticate(self.admin_user)

        with patch('messages.services.sendgrid_service.SendGridService.send_email') as mock_send_email:
            mock_send_email.return_value = {
                "message": "email send successfully"
            }
            with patch('messages.services.twilio_service.TwilioService.send_whatsapp_drawee_login') as mock_send_whatsapp:

                mock_send_whatsapp.return_value = {
                    "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

                """
            Ensure creating a PreRegister with invalid CPF fails.
            """

                response = self.client.post(
                    self.create_url,
                    self.invalid_cpf_payload, format='json')
                self.assertEqual(response.status_code,
                                 status.HTTP_400_BAD_REQUEST)
                self.assertIn('cpf', response.data)

    def test_admin_create_preregister_missing_email(self):
        self.authenticate(self.admin_user)
        with patch('messages.services.sendgrid_service.SendGridService.send_email') as mock_send_email:
            mock_send_email.return_value = {
                "message": "email send successfully"
            }
            with patch('messages.services.twilio_service.TwilioService.send_whatsapp_drawee_login') as mock_send_whatsapp:

                mock_send_whatsapp.return_value = {
                    "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
                """
            Ensure creating a PreRegister without an email fails.
            """

                response = self.client.post(
                    self.create_url,
                    self.missing_email_payload, format='json')
                self.assertEqual(response.status_code,
                                 status.HTTP_400_BAD_REQUEST)
                self.assertIn('email', response.data)

    def test_admin_create_preregister_invalid_phone(self):
        self.authenticate(self.admin_user)
        with patch('messages.services.sendgrid_service.SendGridService.send_email') as mock_send_email:
            mock_send_email.return_value = {
                "message": "email send successfully"
            }
            with patch('messages.services.twilio_service.TwilioService.send_whatsapp_drawee_login') as mock_send_whatsapp:

                mock_send_whatsapp.return_value = {
                    "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
                """
            Ensure creating a PreRegister with an invalid phone number fails.
            """

                response = self.client.post(
                    self.create_url,
                    self.invalid_phone_payload, format='json')
                self.assertEqual(response.status_code,
                                 status.HTTP_400_BAD_REQUEST)
                self.assertIn('phone', response.data)

    def test_admin_create_preregister_duplicate_cpf(self):
        self.authenticate(self.admin_user)
        with patch('messages.services.sendgrid_service.SendGridService.send_email') as mock_send_email:
            mock_send_email.return_value = {
                "message": "email send successfully"
            }
            with patch('messages.services.twilio_service.TwilioService.send_whatsapp_drawee_login') as mock_send_whatsapp:

                mock_send_whatsapp.return_value = {
                    "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
                """
            Ensure creating a PreRegister with a duplicate CPF fails.
            """
                # First, create a valid PreRegister
                self.client.post(self.create_url,

                                 self.valid_preregister_payload, format='json')

                # Try to create another PreRegister with the same CPF

                response = self.client.post(
                    self.create_url,
                    self.duplicate_cpf_payload, format='json')
                self.assertEqual(response.status_code,
                                 status.HTTP_400_BAD_REQUEST)
                self.assertIn('cpf', response.data)

    def test_admin_create_preregister_not_passing_assignor_id_in_payload_fails(self):
        self.authenticate(self.admin_user)
        with patch('messages.services.sendgrid_service.SendGridService.send_email') as mock_send_email:
            mock_send_email.return_value = {
                "message": "email send successfully"
            }
            with patch('messages.services.twilio_service.TwilioService.send_whatsapp_drawee_login') as mock_send_whatsapp:

                mock_send_whatsapp.return_value = {
                    "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
                """
            Ensure a PreRegister can be created successfully with valid data.
            """
                self.valid_preregister_payload['assignor'] = None

                response = self.client.post(
                    self.create_url,
                    self.valid_preregister_payload, format='json')

                self.assertEqual(response.status_code,
                                 status.HTTP_400_BAD_REQUEST)
                self.assertIn('Assignor id is required.',
                              response.data['detail'])

    def test_assignor_create_preregister_success(self):
        self.authenticate(self.assignor_user)
        with patch('messages.services.sendgrid_service.SendGridService.send_email') as mock_send_email:
            mock_send_email.return_value = {
                "message": "email send successfully"
            }
            with patch('messages.services.twilio_service.TwilioService.send_whatsapp_drawee_login') as mock_send_whatsapp:

                mock_send_whatsapp.return_value = {
                    "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
                """
            Ensure a PreRegister can be created successfully with valid data.
            """

                response = self.client.post(
                    self.create_url,
                    self.valid_preregister_payload, format='json')
                self.assertEqual(response.status_code, status.HTTP_201_CREATED)
                self.assertEqual(PreRegister.objects.count(), 1)

    def test_assignor_create_preregister_multiples_procedures_success(self):
        self.authenticate(self.assignor_user)
        with patch('messages.services.sendgrid_service.SendGridService.send_email') as mock_send_email:
            mock_send_email.return_value = {
                "message": "email send successfully"
            }
            with patch('messages.services.twilio_service.TwilioService.send_whatsapp_drawee_login') as mock_send_whatsapp:

                mock_send_whatsapp.return_value = {
                    "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
                """
            Ensure a PreRegister can be created successfully with valid data.
            """

                response = self.client.post(
                    self.create_url,
                    self.valid_preregister_multiple_procedures_payload, format='json')
                self.assertEqual(response.status_code, status.HTTP_201_CREATED)
                self.assertEqual(PreRegister.objects.count(), 1)

    def test_assignor_create_preregister_invalid_cpf_fails(self):
        self.authenticate(self.assignor_user)
        with patch('messages.services.sendgrid_service.SendGridService.send_email') as mock_send_email:
            mock_send_email.return_value = {
                "message": "email send successfully"
            }
            with patch('messages.services.twilio_service.TwilioService.send_whatsapp_drawee_login') as mock_send_whatsapp:

                mock_send_whatsapp.return_value = {
                    "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}

                """
            Ensure creating a PreRegister with invalid CPF fails.
            """

                response = self.client.post(
                    self.create_url,
                    self.invalid_cpf_payload, format='json')
                self.assertEqual(response.status_code,
                                 status.HTTP_400_BAD_REQUEST)
                self.assertIn('cpf', response.data)

    def test_assignor_create_preregister_missing_email_fails(self):
        self.authenticate(self.assignor_user)
        with patch('messages.services.sendgrid_service.SendGridService.send_email') as mock_send_email:
            mock_send_email.return_value = {
                "message": "email send successfully"
            }
            with patch('messages.services.twilio_service.TwilioService.send_whatsapp_drawee_login') as mock_send_whatsapp:

                mock_send_whatsapp.return_value = {
                    "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
                """
            Ensure creating a PreRegister without an email fails.
            """

                response = self.client.post(
                    self.create_url,
                    self.missing_email_payload, format='json')
                self.assertEqual(response.status_code,
                                 status.HTTP_400_BAD_REQUEST)
                self.assertIn('email', response.data)

    def test_assignor_create_preregister_invalid_phone_fails(self):
        self.authenticate(self.assignor_user)
        with patch('messages.services.sendgrid_service.SendGridService.send_email') as mock_send_email:
            mock_send_email.return_value = {
                "message": "email send successfully"
            }
            with patch('messages.services.twilio_service.TwilioService.send_whatsapp_drawee_login') as mock_send_whatsapp:

                mock_send_whatsapp.return_value = {
                    "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
                """
            Ensure creating a PreRegister with an invalid phone number fails.
            """

                response = self.client.post(
                    self.create_url,
                    self.invalid_phone_payload, format='json')
                self.assertEqual(response.status_code,
                                 status.HTTP_400_BAD_REQUEST)
                self.assertIn('phone', response.data)

    def test_assignor_create_preregister_duplicate_cpf_fails(self):
        self.authenticate(self.assignor_user)
        with patch('messages.services.sendgrid_service.SendGridService.send_email') as mock_send_email:
            mock_send_email.return_value = {
                "message": "email send successfully"
            }
            with patch('messages.services.twilio_service.TwilioService.send_whatsapp_drawee_login') as mock_send_whatsapp:

                mock_send_whatsapp.return_value = {
                    "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
                """
            Ensure creating a PreRegister with a duplicate CPF fails.
            """
                # First, create a valid PreRegister
                self.client.post(
                    self.create_url,
                    self.valid_preregister_payload,
                    format='json'
                )

                # Try to create another PreRegister with the same CPF

                response = self.client.post(
                    self.create_url,
                    self.duplicate_cpf_payload, format='json')
                self.assertEqual(response.status_code,
                                 status.HTTP_400_BAD_REQUEST)
                self.assertIn('cpf', response.data)

    def test_assignor_create_preregister_to_other_assignor_fails(self):
        self.authenticate(self.assignor_user_2)
        with patch('messages.services.sendgrid_service.SendGridService.send_email') as mock_send_email:
            mock_send_email.return_value = {
                "message": "email send successfully"
            }
            with patch('messages.services.twilio_service.TwilioService.send_whatsapp_drawee_login') as mock_send_whatsapp:

                mock_send_whatsapp.return_value = {
                    "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
                """
            Ensure a PreRegister can be created successfully with valid data.
            """

                response = self.client.post(
                    self.create_url,
                    self.valid_preregister_payload, format='json')
                self.assertEqual(response.status_code,
                                 status.HTTP_403_FORBIDDEN)

    def test_assignor_create_preregister_not_passing_assignor_id_in_payload_success(self):
        self.authenticate(self.assignor_user)
        with patch('messages.services.sendgrid_service.SendGridService.send_email') as mock_send_email:
            mock_send_email.return_value = {
                "message": "email send successfully"
            }
            with patch('messages.services.twilio_service.TwilioService.send_whatsapp_drawee_login') as mock_send_whatsapp:

                mock_send_whatsapp.return_value = {
                    "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
                """
            Ensure a PreRegister can be created successfully with valid data.
            """
                self.valid_preregister_payload['assignor'] = None

                response = self.client.post(
                    self.create_url,
                    self.valid_preregister_payload, format='json')

                self.assertEqual(response.status_code, status.HTTP_201_CREATED)
                self.assertEqual(response.data['assignor'], self.assignor.id)
                self.assertEqual(PreRegister.objects.count(), 1)

    def test_drawee_create_preregister_fails(self):
        self.authenticate(self.drawee_user)
        with patch('messages.services.sendgrid_service.SendGridService.send_email') as mock_send_email:
            mock_send_email.return_value = {
                "message": "email send successfully"
            }
            with patch('messages.services.twilio_service.TwilioService.send_whatsapp_drawee_login') as mock_send_whatsapp:

                mock_send_whatsapp.return_value = {
                    "sid": "SMXXXXXXXXXXXXXXXXXXXX", "status": "queued"}
                """
            Ensure a PreRegister can be created successfully with valid data.
            """

                response = self.client.post(
                    self.create_url,
                    self.valid_preregister_payload, format='json')
                self.assertEqual(response.status_code,
                                 status.HTTP_403_FORBIDDEN)
