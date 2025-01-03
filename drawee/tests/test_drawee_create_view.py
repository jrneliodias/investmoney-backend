from rest_framework import status
from django.urls import reverse
from drawee.models import Enterprise, Person, Address, Business, PersonalDocument, Spouse
from django.contrib.auth.models import User
from authentication.tests import BaseUserSetup
import json


class DraweeCreateListViewTest(BaseUserSetup):
    def setUp(self):
        super().setUp()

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
        self.enterprise_data = {
            "name": "My Company",
            "cnpj": "16287067000199",
            "phone": "99995559876",
            "email": "enterprise@business.com",
        }

        self.enterprise = Enterprise.objects.create(
            **self.enterprise_data
        )

        self.business = Business.objects.create(
            enterprise=self.enterprise,
            person=self.person,
            admission_date="2010-02-15",
            housing_type="Owned"
        )

        self.list_url = reverse('drawee-create-list')

        self.drawee_data = {
            "user": self.assignor_user.id,
            "assignor": self.assignor.id,
            "person": self.person.id,
            "history_summary": None,
            "status": "pending"
        }

        self.drawee_data_no_user = {
            **self.drawee_data,
            "user": None
        }

    def test_admin_create_drawee_sucess(self):
        """
        Ensure we can create a new drawee with valid data.
        """
        self.authenticate(self.admin_user)

        response = self.client.post(
            self.list_url, self.drawee_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_admin_create_drawee_no_user_sucess(self):
        """
        Ensure we can create a new drawee with valid data.
        """
        self.authenticate(self.admin_user)

        response = self.client.post(
            self.list_url, self.drawee_data_no_user, format='json')

        cpf = self.document1.identification_number
        user = User.objects.get(username=cpf)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['user'], user.id)

    def test_admin_create_drawee_missing_assignor_fails(self):
        self.authenticate(self.admin_user)
        self.drawee_data['assignor'] = None
        response = self.client.post(
            self.list_url, self.drawee_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_admin_create_drawee_missing_person_fails(self):
        self.authenticate(self.admin_user)
        self.drawee_data['person'] = None
        response = self.client.post(
            self.list_url, self.drawee_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_assignor_create_drawee_sucess(self):
        """
        Ensure we can create a new drawee with valid data.
        """
        self.authenticate(self.assignor_user)

        response = self.client.post(
            self.list_url, self.drawee_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_assignor_create_drawee_no_user_sucess(self):
        """
        Ensure we can create a new drawee with valid data.
        """
        self.authenticate(self.assignor_user)

        response = self.client.post(
            self.list_url, self.drawee_data_no_user, format='json')

        cpf = self.document1.identification_number
        user = User.objects.get(username=cpf)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['user'], user.id)

    def test_assignor_create_drawee_missing_assignor_fails(self):
        self.authenticate(self.assignor_user)
        self.drawee_data['assignor'] = None
        response = self.client.post(
            self.list_url, self.drawee_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_assignor_create_drawee_missing_person_fails(self):
        self.authenticate(self.assignor_user)
        self.drawee_data['person'] = None
        response = self.client.post(
            self.list_url, self.drawee_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_assignor_create_another_assignor_drawee_fails(self):
        self.authenticate(self.assignor_user_2)
        self.drawee_data['assignor'] = self.assignor.id
        response = self.client.post(
            self.list_url, self.drawee_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_drawee_create_own_drawee_success(self):
        self.authenticate(self.drawee_user)
        response = self.client.post(
            self.list_url, self.drawee_data, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
