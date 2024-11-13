from rest_framework import status
from django.urls import reverse
from assignor.models import Assignor
from authentication.tests import BaseUserSetup
import json


class AssignorListViewTest(BaseUserSetup):
    def setUp(self):
        super().setUp()
        self.assignor_list_url = reverse('assignor-create-list')

    def test_list_assignors_as_admin(self):
        """
        Ensure an Assignor can be created successfully with valid data.
        """

        self.authenticate(self.admin_user)
        response = self.client.get(
            # Replace with your actual route name
            self.assignor_list_url, format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_list_assignors_as_assignor(self):

        self.authenticate(self.assignor_user)
        response = self.client.get(
            # Replace with your actual route name
            self.assignor_list_url, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

        assignor = Assignor.objects.get(id=response.data[0]['id'])
        assignor_user_id = Assignor.objects.get(
            id=response.data[0]['id']).user_id
        self.assertEqual(assignor.id, self.assignor.id)
        self.assertEqual(assignor_user_id, self.assignor_user.id)

    def test_list_assignors_as_assignor_2(self):

        self.authenticate(self.assignor_user_2)
        response = self.client.get(
            # Replace with your actual route name
            self.assignor_list_url, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

        assignor = Assignor.objects.get(id=response.data[0]['id'])
        assignor_user_id = Assignor.objects.get(
            id=response.data[0]['id']).user_id
        self.assertEqual(assignor.id, self.assignor_2.id)
        self.assertEqual(assignor_user_id, self.assignor_user_2.id)

    def test_list_assignors_as_drawee(self):

        self.authenticate(self.drawee_user)
        response = self.client.get(
            # Replace with your actual route name
            self.assignor_list_url, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
