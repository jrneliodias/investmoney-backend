from rest_framework.test import APITestCase
from drawee.serializers import PersonalDocumentSerializer
from django.utils.translation import gettext as _


class PersonalDocumentSerializerTests(APITestCase):
    def setUp(self):
        self.valid_cpf_payload = {
            "type_doc": "CPF",
            "identification": "12345678909",  # A valid CPF
            "document_issuer": "Government",
            "issuer_date": "2021-01-01",
            "issuer_state": "SP",
            "issuing_institution": "SSP"
        }

        self.invalid_cpf_payload = {
            "type_doc": "CPF",
            "identification": "12345678900",  # Invalid CPF
            "document_issuer": "Government",
            "issuer_date": "2021-01-01",
            "issuer_state": "SP",
            "issuing_institution": "SSP"
        }

        self.valid_date_payload = {
            "type_doc": "CPF",
            "identification": "12345678909",
            "document_issuer": "Government",
            "issuer_date": "2020-01-01",  # Valid date in the past
            "issuer_state": "SP",
            "issuing_institution": "SSP"
        }

        self.future_date_payload = {
            "type_doc": "CPF",
            "identification": "12345678909",
            "document_issuer": "Government",
            "issuer_date": "2050-01-01",  # Invalid date in the future
            "issuer_state": "SP",
            "issuing_institution": "SSP"
        }
        self.valid_state_payload = {
            "type_doc": "CPF",
            "identification": "12345678909",
            "document_issuer": "Government",
            "issuer_date": "2020-01-01",
            "issuer_state": "SP",  # Valid state
            "issuing_institution": "SSP"
        }

        self.invalid_state_payload = {
            "type_doc": "CPF",
            "identification": "12345678909",
            "document_issuer": "Government",
            "issuer_date": "2020-01-01",
            "issuer_state": "XX",  # Invalid state
            "issuing_institution": "SSP"
        }

        self.valid_institution_payload = {
            "type_doc": "CPF",
            "identification": "12345678909",
            "document_issuer": "Government",
            "issuer_date": "2020-01-01",
            "issuer_state": "SP",
            "issuing_institution": "SSP",  # Valid issuing institution
        }

        self.invalid_institution_payload = {
            "type_doc": "CPF",
            "identification": "12345678909",
            "document_issuer": "Government",
            "issuer_date": "2020-01-01",
            "issuer_state": "SP",
            "issuing_institution": "INVALID",  # Invalid issuing institution
        }
        self.valid_payload = {
            "type_doc": "CPF",
            "identification": "12345678909",
            "document_issuer": "Government",
            "issuer_date": "2020-01-01",  # Valid past date
            "issuer_state": "SP",
            "issuing_institution": "SSP",
        }

        # Invalid payload with invalid type_doc and invalid issuer_date (in the future)
        self.invalid_type_doc_payload = {
            "type_doc": "INVALID_DOC_TYPE",  # Invalid document type
            "identification": "12345678909",
            "document_issuer": "Government",
            "issuer_date": "2020-01-01",
            "issuer_state": "SP",
            "issuing_institution": "SSP",
        }

        # Invalid payload with future date
        self.future_issuer_date_payload = {
            "type_doc": "CPF",
            "identification": "12345678909",
            "document_issuer": "Government",
            "issuer_date": "2050-01-01",  # Invalid future date
            "issuer_state": "SP",
            "issuing_institution": "SSP",
        }

    def test_valid_cpf(self):
        """
        Test that valid CPF passes validation.
        """
        serializer = PersonalDocumentSerializer(data=self.valid_cpf_payload)
        self.assertTrue(serializer.is_valid())

    def test_invalid_cpf(self):
        """
        Test that invalid CPF fails validation.
        """
        serializer = PersonalDocumentSerializer(data=self.invalid_cpf_payload)
        self.assertFalse(serializer.is_valid())
        self.assertIn("Invalid CPF: verification digits do not match.",
                      serializer.errors["identification"])

    def test_valid_issuer_date(self):
        """
        Test that a valid issuer_date passes validation.
        """
        serializer = PersonalDocumentSerializer(data=self.valid_date_payload)
        self.assertTrue(serializer.is_valid())

    def test_invalid_issuer_date(self):
        """
        Test that an issuer_date in the future fails validation.
        """
        serializer = PersonalDocumentSerializer(data=self.future_date_payload)
        self.assertFalse(serializer.is_valid())
        self.assertIn("2050-01-01 is not a valid date. Issuer date cannot be in the future.",
                      serializer.errors["issuer_date"])

    def test_valid_state(self):
        """
        Test that a valid issuer_state passes validation.
        """
        serializer = PersonalDocumentSerializer(data=self.valid_state_payload)
        self.assertTrue(serializer.is_valid(),
                        msg=f"Errors: {serializer.errors}")

    def test_invalid_state(self):
        """
        Test that an invalid issuer_state fails validation.
        """
        serializer = PersonalDocumentSerializer(
            data=self.invalid_state_payload)

        self.assertFalse(serializer.is_valid())

    def test_valid_issuing_institution(self):
        """
        Test that a valid issuing institution passes validation.
        """
        serializer = PersonalDocumentSerializer(
            data=self.valid_institution_payload)
        self.assertTrue(serializer.is_valid(),
                        msg=f"Errors: {serializer.errors}")

    def test_invalid_issuing_institution(self):
        """
        Test that an invalid issuing institution fails validation.
        """
        serializer = PersonalDocumentSerializer(
            data=self.invalid_institution_payload)
        self.assertFalse(serializer.is_valid())

    def test_valid_payload(self):
        """
        Test that valid payload passes validation for both type_doc and issuer_date.
        """
        serializer = PersonalDocumentSerializer(data=self.valid_payload)
        self.assertTrue(serializer.is_valid(),
                        msg=f"Errors: {serializer.errors}")

    def test_invalid_type_doc(self):
        """
        Test that invalid type_doc fails validation.
        """
        serializer = PersonalDocumentSerializer(
            data=self.invalid_type_doc_payload)
        self.assertFalse(serializer.is_valid())
