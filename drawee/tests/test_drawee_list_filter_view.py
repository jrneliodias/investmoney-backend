from django.urls import reverse
from rest_framework import status
from drawee.models import Enterprise, Person, Spouse, PersonalDocument, Address, Drawee, Business
from authentication.tests import BaseUserSetup
from django.contrib.auth.models import User, Group
import json


class DraweeFilterTest(BaseUserSetup):
    def setUp(self):
        super().setUp()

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
