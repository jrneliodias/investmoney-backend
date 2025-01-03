from django.urls import reverse
from rest_framework import status
from drawee.models import Enterprise, Person, Spouse, PersonalDocument, Address, Drawee, Business
from authentication.tests import BaseUserSetup
from django.contrib.auth.models import User, Group
import json


class DraweeFilterTest(BaseUserSetup):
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
        self.spouse_document = PersonalDocument.objects.create(
            spouse=self.spouse,
            type_doc="RG",
            identification_number="123456789",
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

        # URL for updating the person
        self.list_url = reverse('drawee-create-list')

        self.authenticate(self.admin_user)

    def test_admin_get_drawees_success(self):
        """Test filtering drawees by name."""
        response = self.client.get(f"{self.list_url}")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_admin_filter_by_name_success(self):
        """Test filtering drawees by name."""
        response = self.client.get(f"{self.list_url}?q=John")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['person']['full_name'], 'John Doe')

    def test_admin_filter_by_full_identification_number_success(self):
        """Test filtering drawees by CPF number."""
        response = self.client.get(
            f"{self.list_url}?q={self.document1.identification_number}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['person']['full_name'], 'John Doe')

    def test_admin_filter_by_partial_identification_number_success(self):
        """Test filtering drawees by CPF number."""
        response = self.client.get(
            f"{self.list_url}?q={self.document1.identification_number[0:3]}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['person']['full_name'], 'John Doe')

    def test_admin_filter_second_drawee_by_partial_name_success(self):
        """Test filtering drawees by partial name."""
        response = self.client.get(
            f"{self.list_url}?q={self.person2.full_name[0:3]}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]['person']['full_name'], self.person2.full_name)

    def test_admin_filter_second_drawee_by_partial_identification_number_success(self):
        """Test filtering drawees by partial identification number."""
        response = self.client.get(
            f"{self.list_url}?q={self.document3.identification_number[0:5]}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['person']
                         ['full_name'], self.person2.full_name)
        self.assertEqual(
            response.data[0]['person']['personal_documents'][0]['identification_number'], self.document3.identification_number
        )

    def test_admin_filter_by_q_with_combined_fields_success(self):
        """Test filtering drawees using combined fields (name and identification number)."""
        response = self.client.get(f"{self.list_url}?q=Doe")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Both John and Jane should match
        self.assertEqual(len(response.data), 2)

    def test_admin_filter_non_existent_name_success(self):
        """Test filtering with no matching results."""
        response = self.client.get(f"{self.list_url}?q=NonExistentName")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_admin_no_results_with_identification_number_success(self):
        """Test filtering with no matching results."""
        response = self.client.get(f"{self.list_url}?q=999999999")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_assignor_get_drawees_success(self):
        """Test filtering drawees by name."""
        self.authenticate(self.assignor_user)
        response = self.client.get(f"{self.list_url}")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_assignor_filter_by_name_success(self):
        """Test filtering drawees by name."""
        self.authenticate(self.assignor_user)
        response = self.client.get(f"{self.list_url}?q=John")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['person']['full_name'], 'John Doe')

    def test_assignor_filter_by_full_identification_number_success(self):
        """Test filtering drawees by CPF number."""
        self.authenticate(self.assignor_user)
        response = self.client.get(
            f"{self.list_url}?q={self.document1.identification_number}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['person']['full_name'], 'John Doe')

    def test_assignor_filter_by_partial_identification_number_success(self):
        """Test filtering drawees by CPF number."""
        self.authenticate(self.assignor_user)
        response = self.client.get(
            f"{self.list_url}?q={self.document1.identification_number[0:3]}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['person']['full_name'], 'John Doe')

    def test_assignor_filter_second_drawee_by_partial_name_success(self):
        """Test filtering drawees by partial name."""
        self.authenticate(self.assignor_user)
        response = self.client.get(
            f"{self.list_url}?q={self.person2.full_name[0:3]}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]['person']['full_name'], self.person2.full_name)

    def test_assignor_filter_second_drawee_by_partial_identification_number_success(self):
        """Test filtering drawees by partial identification number."""
        self.authenticate(self.assignor_user)
        response = self.client.get(
            f"{self.list_url}?q={self.document3.identification_number[0:5]}")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['person']
                         ['full_name'], self.person2.full_name)
        self.assertEqual(
            response.data[0]['person']['personal_documents'][0]['identification_number'], self.document3.identification_number
        )

    def test_assignor_filter_by_q_with_combined_fields_success(self):
        """Test filtering drawees using combined fields (name and identification number)."""
        self.authenticate(self.assignor_user)
        response = self.client.get(f"{self.list_url}?q=Doe")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Both John and Jane should match
        self.assertEqual(len(response.data), 2)

    def test_assignor_filter_non_existent_name_success(self):
        """Test filtering with no matching results."""
        self.authenticate(self.assignor_user)
        response = self.client.get(f"{self.list_url}?q=NonExistentName")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_assignor_no_results_with_identification_number_success(self):
        """Test filtering with no matching results."""
        self.authenticate(self.assignor_user)
        response = self.client.get(f"{self.list_url}?q=999999999")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_assignor_2_get_drawees_empty_list_success(self):
        """Test filtering drawees by name."""
        self.authenticate(self.assignor_user_2)
        response = self.client.get(f"{self.list_url}")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_drawee_get_own_drawee_data_success(self):
        """Test filtering drawees by name."""
        self.authenticate(self.new_drawee_user)
        response = self.client.get(f"{self.list_url}")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_drawee_2_get_own_drawee_data_success(self):
        """Test filtering drawees by name."""
        self.authenticate(self.new_drawee_user_2)
        response = self.client.get(f"{self.list_url}")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_drawee_no_registered_get_empty_data_success(self):
        """Test filtering drawees by name."""
        self.authenticate(self.drawee_user)
        response = self.client.get(f"{self.list_url}")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)
