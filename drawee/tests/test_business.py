from rest_framework.test import APITestCase, APIClient

from drawee.serializers import BusinessSerializer, PersonalDocumentSerializer


class BusinessSerializerTests(APITestCase):
    def setUp(self):
        self.valid_payload = {
            "employer_name": "Tech Corp",
            "cnpj": "12345678000195",  # Valid CNPJ (14 digits)
            "phone": "11999999999",  # Valid phone (11 digits)
            "admission_date": "2015-06-01",  # Valid past date
            "residence_time": 5,
            "housing_type": "Owned"
        }
        self.valid_cnpj_payload = {
            "employer_name": "Tech Corp",
            "cnpj": "12345678000195",  # Valid CNPJ (14 digits)
            "phone": "11999999999",  # Valid phone (11 digits)
            "admission_date": "2015-06-01",  # Valid past date
            "residence_time": 5,
            "housing_type": "Owned"
        }
        self.invalid_cnpj_payload = {
            "employer_name": "Tech Corp",
            "cnpj": "12345678",  # Invalid CNPJ (too short)
            "phone": "11999999999",
            "admission_date": "2015-06-01",
            "residence_time": 5,
            "housing_type": "Owned"
        }

        # Invalid payload with incorrect phone number (too short)
        self.invalid_phone_payload = {
            "employer_name": "Tech Corp",
            "cnpj": "12345678000195",
            "phone": "12345",  # Invalid phone (too short)
            "admission_date": "2015-06-01",
            "residence_time": 5,
            "housing_type": "Owned"
        }

        # Invalid payload with future admission date
        self.future_admission_date_payload = {
            "employer_name": "Tech Corp",
            "cnpj": "12345678000195",
            "phone": "11999999999",
            "admission_date": "2050-01-01",  # Invalid future date
            "residence_time": 5,
            "housing_type": "Owned"
        }

    def test_valid_business(self):
        """
        Test that a valid payload passes validation.
        """
        serializer = BusinessSerializer(data=self.valid_payload)
        self.assertTrue(serializer.is_valid(),
                        msg=f"Errors: {serializer.errors}")

    def test_invalid_cnpj(self):
        """
        Test that an invalid CNPJ fails validation.
        """
        serializer = BusinessSerializer(data=self.invalid_cnpj_payload)
        self.assertFalse(serializer.is_valid())

    def test_invalid_phone(self):
        """
        Test that an invalid phone number fails validation.
        """
        serializer = BusinessSerializer(data=self.invalid_phone_payload)
        self.assertFalse(serializer.is_valid())
        self.assertIn("The phone number must have exactly 11 characters.",
                      serializer.errors["phone"])

    def test_future_admission_date(self):
        """
        Test that a future admission date fails validation.
        """
        serializer = BusinessSerializer(
            data=self.future_admission_date_payload)
        self.assertFalse(serializer.is_valid())
        self.assertIn("Admission date cannot be in the future.",
                      serializer.errors["admission_date"])
