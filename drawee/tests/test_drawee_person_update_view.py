from rest_framework import status
from django.urls import reverse
from drawee.models import Person, Address, Business, PersonalDocument, Spouse, Drawee
from django.contrib.auth.models import User
from authentication.tests import BaseUserSetup
from utils.helpers import generate_cpf


class DraweePersonUpdateViewTest(BaseUserSetup):
    def setUp(self):
        # Create user and authenticate
        super().setUp()

        # Create initial Person, Address, Business, and PersonalDocument objects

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

        # Create a PersonalDocument object for the spouse
        self.spouse_document = PersonalDocument.objects.create(
            spouse=self.spouse,
            type_doc="CPF",
            identification_number="12345678900"
        )
        self.business = Business.objects.create(
            person=self.person,
            employer_name="ABC Company",
            cnpj="12345678000195",
            phone="55567895551",
            housing_type="Owned",
            admission_date="2022-01-01"
        )
        self.new_drawee_user = User.objects.create_user(
            username='new_drawee',
            password=self.document1.identification_number
        )
        self.new_drawee_user.groups.add(self.drawee_group)

        self.drawee = Drawee.objects.create(
            user=self.new_drawee_user,
            person=self.person,
            assignor=self.assignor
        )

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

        self.new_drawee_user_2 = User.objects.create_user(
            username='new_drawee_2',
            password=self.document3.identification_number
        )
        self.new_drawee_user_2.groups.add(self.drawee_group)

        self.drawee_2 = Drawee.objects.create(
            user=self.new_drawee_user_2,
            person=self.person2,
            assignor=self.assignor
        )
        self.url = reverse('drawee-person-update',
                           kwargs={'id': self.person.id})

        # Data for update tests

    def test_admin_update_full_name_success(self):
        self.authenticate(self.admin_user)
        # Test updating the full_name field
        response = self.client.patch(
            self.url, data={"full_name": "New Name John Doe"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data
                         ['full_name'], "New Name John Doe")

    def test_admin_update_email_success(self):
        self.authenticate(self.admin_user)
        # Test updating the email field
        response = self.client.patch(
            self.url, data={"email": "a@gmail.com"}, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data
                         ['email'], "a@gmail.com")

    def test_admin_update_birth_date_success(self):
        self.authenticate(self.admin_user)
        # Test updating the birth_date field
        response = self.client.patch(
            self.url, data={"birth_date": "2004-10-16"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.person.refresh_from_db()
        self.assertEqual(str(self.person.birth_date), "2004-10-16")

    def test_admin_update_address_success(self):
        self.authenticate(self.admin_user)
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

    def test_admin_update_business_success(self):
        self.authenticate(self.admin_user)
        # Test updating the business field
        new_business = [
            {
                "employer_name": "Tech Corp",
                "cnpj": "28042102000199",
                "phone": "12312312312",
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

    def test_admin_update_personal_documents_success(self):
        self.authenticate(self.admin_user)
        # Test updating personal_documents
        new_documents = [
            {
                "id": self.document1.id,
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

        # Assert the RG document's identification number

    def test_admin_update_RG_success(self):
        self.authenticate(self.admin_user)
        # Test updating personal_documents
        new_documents = [
            {
                "id": self.document2.id,
                "identification_number": "123123123",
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
        self.assertEqual(rg_document.identification_number, "123123123")

    def test_admin_update_spouse_name_success(self):
        self.authenticate(self.admin_user)
        # Test updating the spouse_name field
        response = self.client.patch(
            self.url, data={"spouse": {"name": "New Name"}}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.spouse.refresh_from_db()
        self.assertEqual(self.spouse.name, "New Name")

    def test_admin_update_spouse_nationality_success(self):
        self.authenticate(self.admin_user)
        # Test updating the spouse_nationality field
        response = self.client.patch(
            self.url, data={"spouse": {"nationality":  "DE"}}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.spouse.refresh_from_db()
        self.assertEqual(self.spouse.nationality, "DE")

    def test_admin_update_spouse_birthplace_success(self):
        self.authenticate(self.admin_user)
        # Test updating the spouse_birthplace field
        response = self.client.patch(
            self.url, data={"spouse": {"birthplace": "New Birthplace"}}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.spouse.refresh_from_db()
        self.assertEqual(self.spouse.birthplace, "New Birthplace")

    def test_admin_update_spouse_cpf_identification_document_success(self):
        self.authenticate(self.admin_user)
        new_identification_number = generate_cpf()
        new_documents = [
            {
                "id": self.spouse_document.id,
                "type_doc": "CPF",
                "identification_number": new_identification_number,
                "issuer_date": None,
                "issuer_state": None,
                "issuing_institution": None
            }
        ]
        # Test updating the spouse_cpf_identification_document field
        response = self.client.patch(
            self.url, data={"spouse": {"spouse_documents": new_documents}}, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.spouse_document.refresh_from_db()
        self.assertEqual(
            self.spouse_document.identification_number, new_identification_number)

    def test_admin_update_add_new_spouse_document_success(self):
        self.authenticate(self.admin_user)
        new_documents = [
            {
                "type_doc": "RG",
                "identification_number": "123123123",
                "issuer_date": "2022-01-01",
                "issuer_state": "SP",
                "issuing_institution": "SSP"
            }
        ]
        # Test updating the add_new_spouse_document field
        response = self.client.patch(
            self.url, data={"spouse": {"spouse_documents": new_documents}}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.spouse.refresh_from_db()

    def test_admin_update_spouse_RG_identification_number_success(self):
        self.authenticate(self.admin_user)
        self.spouse_rg_document = PersonalDocument.objects.create(
            spouse=self.spouse,
            type_doc="RG",
            identification_number="123123123",
            issuer_date="2022-01-01",
            issuer_state="SP",
            issuing_institution="SSP"
        )

        new_documents = [
            {
                "id": self.spouse_rg_document.id,
                "identification_number": "24242424",
            }
        ]
        # Test updating the add_new_spouse_document field
        response = self.client.patch(
            self.url, data={"spouse": {"spouse_documents": new_documents}}, format='json')
        self.spouse_rg_document.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            self.spouse_rg_document.identification_number, "24242424")
        self.assertEqual(self.spouse_rg_document.type_doc, "RG")
        self.assertEqual(self.spouse_rg_document.issuer_date.strftime(
            "%Y-%m-%d"), "2022-01-01")
        self.assertEqual(self.spouse_rg_document.issuer_state, "SP")
        self.assertEqual(self.spouse_rg_document.issuing_institution, "SSP")

    def test_admin_update_spouse_CPF_with_duplicate_identification_number_fail(self):
        self.authenticate(self.admin_user)
        new_documents = [
            {
                "type_doc": "CPF",
                "identification_number": "12345678900",
            }
        ]
        # Test updating the add_new_spouse_document field
        response = self.client.patch(
            self.url, data={"spouse": {"spouse_documents": new_documents}}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_assignor_update_full_name_success(self):

        self.authenticate(self.assignor_user)
        # Test updating the full_name field
        response = self.client.patch(
            self.url, data={"full_name": "New Name John Doe"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data
                         ['full_name'], "New Name John Doe")

    def test_assignor_update_email_success(self):

        self.authenticate(self.assignor_user)
        # Test updating the email field
        response = self.client.patch(
            self.url, data={"email": "a@gmail.com"}, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data
                         ['email'], "a@gmail.com")

    def test_assignor_update_birth_date_success(self):

        self.authenticate(self.assignor_user)
        # Test updating the birth_date field
        response = self.client.patch(
            self.url, data={"birth_date": "2004-10-16"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.person.refresh_from_db()
        self.assertEqual(str(self.person.birth_date), "2004-10-16")

    def test_assignor_update_address_success(self):

        self.authenticate(self.assignor_user)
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

    def test_assignor_update_business_success(self):

        self.authenticate(self.assignor_user)
        # Test updating the business field
        new_business = [
            {
                "employer_name": "Tech Corp",
                "cnpj": "28042102000199",
                "phone": "12312312312",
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

    def test_assignor_update_personal_documents_success(self):

        self.authenticate(self.assignor_user)
        # Test updating personal_documents
        new_documents = [
            {
                "id": self.document1.id,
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

        # Assert the RG document's identification number

    def test_assignor_update_RG_success(self):

        self.authenticate(self.assignor_user)
        # Test updating personal_documents
        new_documents = [
            {
                "id": self.document2.id,
                "identification_number": "123123123",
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
        self.assertEqual(rg_document.identification_number, "123123123")

    def test_assignor_update_spouse_name_success(self):

        self.authenticate(self.assignor_user)
        # Test updating the spouse_name field
        response = self.client.patch(
            self.url, data={"spouse": {"name": "New Name"}}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.spouse.refresh_from_db()
        self.assertEqual(self.spouse.name, "New Name")

    def test_assignor_update_spouse_nationality_success(self):

        self.authenticate(self.assignor_user)
        # Test updating the spouse_nationality field
        response = self.client.patch(
            self.url, data={"spouse": {"nationality":  "DE"}}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.spouse.refresh_from_db()
        self.assertEqual(self.spouse.nationality, "DE")

    def test_assignor_update_spouse_birthplace_success(self):

        self.authenticate(self.assignor_user)
        # Test updating the spouse_birthplace field
        response = self.client.patch(
            self.url, data={"spouse": {"birthplace": "New Birthplace"}}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.spouse.refresh_from_db()
        self.assertEqual(self.spouse.birthplace, "New Birthplace")

    def test_update_assignor_spouse_cpf_identification_document_success(self):

        self.authenticate(self.assignor_user)
        new_identification_number = generate_cpf()
        new_documents = [
            {
                "id": self.spouse_document.id,
                "type_doc": "CPF",
                "identification_number": new_identification_number,
                "issuer_date": None,
                "issuer_state": None,
                "issuing_institution": None
            }
        ]
        # Test updating the spouse_cpf_identification_document field
        response = self.client.patch(
            self.url, data={"spouse": {"spouse_documents": new_documents}}, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.spouse_document.refresh_from_db()
        self.assertEqual(
            self.spouse_document.identification_number, new_identification_number)

    def test_assignor_update_add_new_spouse_document_success(self):

        self.authenticate(self.assignor_user)
        new_documents = [
            {
                "type_doc": "RG",
                "identification_number": "123123123",
                "issuer_date": "2022-01-01",
                "issuer_state": "SP",
                "issuing_institution": "SSP"
            }
        ]
        # Test updating the add_new_spouse_document field
        response = self.client.patch(
            self.url, data={"spouse": {"spouse_documents": new_documents}}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.spouse.refresh_from_db()

    def test_assignor_update_spouse_RG_identification_number_success(self):

        self.authenticate(self.assignor_user)
        self.spouse_rg_document = PersonalDocument.objects.create(
            spouse=self.spouse,
            type_doc="RG",
            identification_number="123123123",
            issuer_date="2022-01-01",
            issuer_state="SP",
            issuing_institution="SSP"
        )

        new_documents = [
            {
                "id": self.spouse_rg_document.id,
                "identification_number": "24242424",
            }
        ]
        # Test updating the add_new_spouse_document field
        response = self.client.patch(
            self.url, data={"spouse": {"spouse_documents": new_documents}}, format='json')
        self.spouse_rg_document.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            self.spouse_rg_document.identification_number, "24242424")
        self.assertEqual(self.spouse_rg_document.type_doc, "RG")
        self.assertEqual(self.spouse_rg_document.issuer_date.strftime(
            "%Y-%m-%d"), "2022-01-01")
        self.assertEqual(self.spouse_rg_document.issuer_state, "SP")
        self.assertEqual(self.spouse_rg_document.issuing_institution, "SSP")

    def test_assignor_update_spouse_CPF_with_duplicate_identification_number_fail(self):

        self.authenticate(self.assignor_user)
        new_documents = [
            {
                "type_doc": "CPF",
                "identification_number": "12345678900",
            }
        ]
        # Test updating the add_new_spouse_document field
        response = self.client.patch(
            self.url, data={"spouse": {"spouse_documents": new_documents}}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_assignor_2_update_assignor_1_drawee_person_full_name_fails(self):

        self.authenticate(self.assignor_user_2)
        # Test updating the full_name field
        response = self.client.patch(
            self.url, data={"full_name": "New Name John Doe"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_drawee_update_own_full_name_success(self):

        self.authenticate(self.new_drawee_user)
        # Test updating the full_name field
        response = self.client.patch(
            self.url, data={"full_name": "New Name John Doe"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data
                         ['full_name'], "New Name John Doe")

    def test_drawee_update_own_email_success(self):
        self.authenticate(self.new_drawee_user)
        # Test updating the email field
        response = self.client.patch(
            self.url, data={"email": "a@gmail.com"}, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data
                         ['email'], "a@gmail.com")

    def test_drawee_update_own_birth_date_success(self):
        self.authenticate(self.new_drawee_user)
        # Test updating the birth_date field
        response = self.client.patch(
            self.url, data={"birth_date": "2004-10-16"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.person.refresh_from_db()
        self.assertEqual(str(self.person.birth_date), "2004-10-16")

    def test_drawee_update_own_address_success(self):
        self.authenticate(self.new_drawee_user)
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

    def test_drawee_update_own_business_success(self):
        self.authenticate(self.new_drawee_user)
        # Test updating the business field
        new_business = [
            {
                "employer_name": "Tech Corp",
                "cnpj": "28042102000199",
                "phone": "12312312312",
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

    def test_drawee_update_own_personal_documents_success(self):
        self.authenticate(self.new_drawee_user)
        # Test updating personal_documents
        new_documents = [
            {
                "id": self.document1.id,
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

        # Assert the RG document's identification number

    def test_drawee_update_own_RG_success(self):
        self.authenticate(self.new_drawee_user)
        # Test updating personal_documents
        new_documents = [
            {
                "id": self.document2.id,
                "identification_number": "123123123",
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
        self.assertEqual(rg_document.identification_number, "123123123")

    def test_drawee_update_own_spouse_name_success(self):
        self.authenticate(self.new_drawee_user)
        # Test updating the spouse_name field
        response = self.client.patch(
            self.url, data={"spouse": {"name": "New Name"}}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.spouse.refresh_from_db()
        self.assertEqual(self.spouse.name, "New Name")

    def test_drawee_update_own_spouse_nationality_success(self):
        self.authenticate(self.new_drawee_user)
        # Test updating the spouse_nationality field
        response = self.client.patch(
            self.url, data={"spouse": {"nationality":  "DE"}}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.spouse.refresh_from_db()
        self.assertEqual(self.spouse.nationality, "DE")

    def test_drawee_update_own_spouse_birthplace_success(self):
        self.authenticate(self.new_drawee_user)
        # Test updating the spouse_birthplace field
        response = self.client.patch(
            self.url, data={"spouse": {"birthplace": "New Birthplace"}}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.spouse.refresh_from_db()
        self.assertEqual(self.spouse.birthplace, "New Birthplace")

    def test_drawee_update_own_spouse_cpf_identification_document_success(self):
        self.authenticate(self.new_drawee_user)
        new_identification_number = generate_cpf()
        new_documents = [
            {
                "id": self.spouse_document.id,
                "type_doc": "CPF",
                "identification_number": new_identification_number,
                "issuer_date": None,
                "issuer_state": None,
                "issuing_institution": None
            }
        ]
        # Test updating the spouse_cpf_identification_document field
        response = self.client.patch(
            self.url, data={"spouse": {"spouse_documents": new_documents}}, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.spouse_document.refresh_from_db()
        self.assertEqual(
            self.spouse_document.identification_number, new_identification_number)

    def test_drawee_update_own_add_new_spouse_document_success(self):
        self.authenticate(self.new_drawee_user)
        new_documents = [
            {
                "type_doc": "RG",
                "identification_number": "123123123",
                "issuer_date": "2022-01-01",
                "issuer_state": "SP",
                "issuing_institution": "SSP"
            }
        ]
        # Test updating the add_new_spouse_document field
        response = self.client.patch(
            self.url, data={"spouse": {"spouse_documents": new_documents}}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.spouse.refresh_from_db()

    def test_drawee_update_own_spouse_RG_identification_number_success(self):
        self.authenticate(self.new_drawee_user)
        self.spouse_rg_document = PersonalDocument.objects.create(
            spouse=self.spouse,
            type_doc="RG",
            identification_number="123123123",
            issuer_date="2022-01-01",
            issuer_state="SP",
            issuing_institution="SSP"
        )

        new_documents = [
            {
                "id": self.spouse_rg_document.id,
                "identification_number": "24242424",
            }
        ]
        # Test updating the add_new_spouse_document field
        response = self.client.patch(
            self.url, data={"spouse": {"spouse_documents": new_documents}}, format='json')
        self.spouse_rg_document.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            self.spouse_rg_document.identification_number, "24242424")
        self.assertEqual(self.spouse_rg_document.type_doc, "RG")
        self.assertEqual(self.spouse_rg_document.issuer_date.strftime(
            "%Y-%m-%d"), "2022-01-01")
        self.assertEqual(self.spouse_rg_document.issuer_state, "SP")
        self.assertEqual(self.spouse_rg_document.issuing_institution, "SSP")

    def test_drawee_update_own_spouse_CPF_with_duplicate_identification_number_fail(self):
        self.authenticate(self.new_drawee_user)
        new_documents = [
            {
                "type_doc": "CPF",
                "identification_number": "12345678900",
            }
        ]
        # Test updating the add_new_spouse_document field
        response = self.client.patch(
            self.url, data={"spouse": {"spouse_documents": new_documents}}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_drawee_update_other_full_name_fails(self):

        self.authenticate(self.drawee_user)
        # Test updating the full_name field
        response = self.client.patch(
            self.url, data={"full_name": "New Name John Doe"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_drawee_update_other_email_fails(self):
        self.authenticate(self.drawee_user)
        # Test updating the email field
        response = self.client.patch(
            self.url, data={"email": "a@gmail.com"}, format='json')

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_drawee_update_other_birth_date_fails(self):
        self.authenticate(self.drawee_user)
        # Test updating the birth_date field
        response = self.client.patch(
            self.url, data={"birth_date": "2004-10-16"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_drawee_update_other_address_fails(self):
        self.authenticate(self.drawee_user)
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
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_drawee_update_other_business_fails(self):
        self.authenticate(self.drawee_user)
        # Test updating the business field
        new_business = [
            {
                "employer_name": "Tech Corp",
                "cnpj": "28042102000199",
                "phone": "12312312312",
                "admission_date": "2010-02-15",
                "housing_type": "Owned"
            }
        ]
        response = self.client.patch(
            self.url, data={"business": new_business}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_drawee_update_other_personal_documents_fails(self):
        self.authenticate(self.drawee_user)
        # Test updating personal_documents
        new_documents = [
            {
                "id": self.document1.id,
                "type_doc": "CPF",
                "identification_number": "87640130654",
                "issuer_date": None,
                "issuer_state": None,
                "issuing_institution": None
            }

        ]
        response = self.client.patch(
            self.url, data={"personal_documents": new_documents}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        # Assert the CPF document's identification number
        cpf_document = self.person.personal_documents.filter(
            type_doc="CPF").first()
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        # Assert the RG document's identification number

    def test_drawee_update_other_RG_fails(self):
        self.authenticate(self.drawee_user)
        # Test updating personal_documents
        new_documents = [
            {
                "id": self.document2.id,
                "identification_number": "123123123",
            }
        ]
        response = self.client.patch(
            self.url, data={"personal_documents": new_documents}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        # Assert the CPF document's identification number
        rg_document = self.person.personal_documents.filter(
            type_doc="RG").first()
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_drawee_update_other_spouse_name_fails(self):
        self.authenticate(self.drawee_user)
        # Test updating the spouse_name field
        response = self.client.patch(
            self.url, data={"spouse": {"name": "New Name"}}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_drawee_update_other_spouse_nationality_fails(self):
        self.authenticate(self.drawee_user)
        # Test updating the spouse_nationality field
        response = self.client.patch(
            self.url, data={"spouse": {"nationality":  "DE"}}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_drawee_update_other_spouse_birthplace_fails(self):
        self.authenticate(self.drawee_user)
        # Test updating the spouse_birthplace field
        response = self.client.patch(
            self.url, data={"spouse": {"birthplace": "New Birthplace"}}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_drawee_update_other_spouse_cpf_identification_document_fails(self):
        self.authenticate(self.drawee_user)
        new_identification_number = generate_cpf()
        new_documents = [
            {
                "id": self.spouse_document.id,
                "type_doc": "CPF",
                "identification_number": new_identification_number,
                "issuer_date": None,
                "issuer_state": None,
                "issuing_institution": None
            }
        ]
        # Test updating the spouse_cpf_identification_document field
        response = self.client.patch(
            self.url, data={"spouse": {"spouse_documents": new_documents}}, format='json')

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_drawee_update_other_add_new_spouse_document_fails(self):
        self.authenticate(self.drawee_user)
        new_documents = [
            {
                "type_doc": "RG",
                "identification_number": "123123123",
                "issuer_date": "2022-01-01",
                "issuer_state": "SP",
                "issuing_institution": "SSP"
            }
        ]
        # Test updating the add_new_spouse_document field
        response = self.client.patch(
            self.url, data={"spouse": {"spouse_documents": new_documents}}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_drawee_update_other_spouse_RG_identification_number_fails(self):
        self.authenticate(self.drawee_user)
        self.spouse_rg_document = PersonalDocument.objects.create(
            spouse=self.spouse,
            type_doc="RG",
            identification_number="123123123",
            issuer_date="2022-01-01",
            issuer_state="SP",
            issuing_institution="SSP"
        )

        new_documents = [
            {
                "id": self.spouse_rg_document.id,
                "identification_number": "24242424",
            }
        ]
        # Test updating the add_new_spouse_document field
        response = self.client.patch(
            self.url, data={"spouse": {"spouse_documents": new_documents}}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_drawee_update_other_spouse_CPF_with_duplicate_identification_number_fail(self):
        self.authenticate(self.drawee_user)
        new_documents = [
            {
                "type_doc": "CPF",
                "identification_number": "12345678900",
            }
        ]
        # Test updating the add_new_spouse_document field
        response = self.client.patch(
            self.url, data={"spouse": {"spouse_documents": new_documents}}, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
