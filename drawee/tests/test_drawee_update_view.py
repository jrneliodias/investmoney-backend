from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from drawee.models import Enterprise, Person, Address, Business, PersonalDocument, Spouse, Drawee
from django.contrib.auth.models import User
import json
from utils.helpers import generate_cpf
from django.forms.models import model_to_dict
from authentication.tests import BaseUserSetup


class DraweeUpdateViewTest(BaseUserSetup):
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

        self.url = reverse('drawee-update', kwargs={'id': self.drawee.id})

        # Data for update tests

    def test_admin_update_drawee_user_success(self):
        self.authenticate(self.admin_user)
        # Test updating the full_name field
        response = self.client.patch(
            self.url, data={"user": self.drawee_user.id}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['user'], self.drawee_user.id)

    def test_admin_update_drawee_person_success(self):
        self.authenticate(self.admin_user)
        # Test updating the full_name field
        response = self.client.patch(
            self.url, data={"person": self.person2.id}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['person'], self.person2.id)

    def test_admin_update_drawee_assignor_success(self):
        self.authenticate(self.admin_user)
        # Test updating the full_name field
        response = self.client.patch(
            self.url, data={"assignor": self.assignor_2.id}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['assignor'], self.assignor_2.id)

    def test_assignor_update_drawee_user_success(self):
        self.authenticate(self.assignor_user)
        # Test updating the full_name field
        response = self.client.patch(
            self.url, data={"user": self.drawee_user.id}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['user'], self.drawee_user.id)

    def test_assignor_update_drawee_person_success(self):
        self.authenticate(self.assignor_user)
        # Test updating the full_name field
        response = self.client.patch(
            self.url, data={"person": self.person2.id}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['person'], self.person2.id)

    def test_assignor_update_drawee_assignor_fails(self):
        self.authenticate(self.assignor_user)
        # Test updating the full_name field
        response = self.client.patch(
            self.url, data={"assignor": self.assignor_2.id}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_drawee_update_drawee_user_fails(self):
        self.authenticate(self.drawee_user)
        # Test updating the full_name field
        response = self.client.patch(
            self.url, data={"user": self.drawee_user.id}, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_drawee_update_drawee_person_fails(self):
        self.authenticate(self.drawee_user)
        # Test updating the full_name field
        response = self.client.patch(
            self.url, data={"person": self.person2.id}, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_drawee_update_drawee_assignor_fails(self):
        self.authenticate(self.drawee_user)
        # Test updating the full_name field
        response = self.client.patch(
            self.url, data={"assignor": self.assignor_2.id}, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
