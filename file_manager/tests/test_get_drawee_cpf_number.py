from authentication.tests import BaseUserSetup
from django.core.exceptions import ObjectDoesNotExist
from drawee.models import Drawee, Person, PersonalDocument, Spouse, Address
from django.contrib.auth.models import User
from file_manager.views import FileUploadView


class GetDraweeCpfNumberTests(BaseUserSetup):

    def setUp(self):
        super().setUp()

        self.new_drawee_user = User.objects.create_user(
            username='new_drawee',
            password='00913404209'
        )
        self.new_drawee_user.groups.add(self.drawee_group)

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

        self.drawee = Drawee.objects.create(
            user=self.new_drawee_user,
            person=self.person2,
            assignor=self.assignor
        )

    def test_no_user_and_no_drawee_id(self):
        # Expect a ValueError when neither 'user' nor 'drawee_id' is provided
        with self.assertRaises(ValueError) as context:
            FileUploadView()._get_drawee_cpf_number(file_name='testfile.jpg')

        self.assertEqual(
            str(context.exception),
            "Either 'id' or 'user' must be provided to fetch the Drawee."
        )

    def test_both_user_and_drawee_id_provided(self):
        # Expect a ValueError when both 'user' and 'drawee_id' are provided
        with self.assertRaises(ValueError) as context:
            FileUploadView()._get_drawee_cpf_number(
                file_name='testfile.jpg',
                drawee_id=self.drawee.id,
                user=self.new_drawee_user
            )

        self.assertEqual(
            str(context.exception),
            "Only one of 'id' or 'user' can be provided to fetch the Drawee."
        )

    def test_drawee_id_provided(self):
        # Test when only drawee_id is provided
        expected_file_path = f"user_uploads/{self.document3.identification_number}/testfile.jpg"
        result = FileUploadView()._get_drawee_cpf_number(
            file_name='testfile.jpg',
            drawee_id=self.drawee.id
        )
        self.assertEqual(result, expected_file_path)

    def test_user_provided(self):
        # Test when only user is provided
        expected_file_path = f"user_uploads/{self.document3.identification_number}/testfile.jpg"
        result = FileUploadView()._get_drawee_cpf_number(
            file_name='testfile.jpg',
            user=self.new_drawee_user
        )
        self.assertEqual(result, expected_file_path)

    def test_no_cpf_document(self):
        # Remove all personal documents
        self.person2.personal_documents.all().delete()

        # Test that None is returned when no CPF document is found
        result = FileUploadView()._get_drawee_cpf_number(
            file_name='testfile.jpg',
            user=self.new_drawee_user
        )
        self.assertIsNone(result)
