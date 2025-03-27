from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from django.contrib.auth.models import Group
from drawee.models import Address
from assignor.models import Assignor


class PublicAssignorCreateViewTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        Group.objects.create(name='assignor')

        # Create an existing address first

        self.valid_payload = {
            "fantasy_name": "Test Company",
            "social_reason": "Test Company LTDA",
            "cnpj": "66417020000170",
            "phone": "11999999999",
            "email": "company@test.com",
            "username": "testcompany",
            "password": "testpass123",
            "responsible_name": "John Doe",
            "responsible_email": "john@test.com",
            "responsible_phone": "11988888888",
            "address": {
                "street": "Tv Curuzu 1810",
                "number": "345",
                "city": "Belem",
                "state": "PA",
                "country": "BR",
                "postal_code": "66050000"
            }
        }

    def test_create_assignor_success(self):
        response = self.client.post(
            reverse('public-assignor-create'),
            self.valid_payload,
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('id', response.data)
        self.assertEqual(
            response.data['fantasy_name'], self.valid_payload['fantasy_name'])

    def test_create_assignor_invalid_data(self):
        invalid_payload = self.valid_payload.copy()
        invalid_payload.pop('cnpj')

        response = self.client.post(
            reverse('public-assignor-create'),
            invalid_payload,
            format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_assignor_reuses_existing_address(self):
        # Get initial address count
        self.existing_address = Address.objects.create(
            street="Tv Curuzu 1810",
            number="345",
            city="Belem",
            state="PA",
            country="BR",
            postal_code="66050000"
        )
        initial_address_count = Address.objects.count()

        # Create assignor with same address data
        response = self.client.post(
            reverse('public-assignor-create'),
            self.valid_payload,
            format='json'
        )

        # Verify response
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        # Verify address wasn't duplicated
        self.assertEqual(Address.objects.count(), initial_address_count)

        # Verify assignor uses existing address
        assignor = Assignor.objects.get(
            fantasy_name=self.valid_payload['fantasy_name'])
        self.assertEqual(assignor.address.id, self.existing_address.id)

    def test_create_assignor_with_different_address(self):
        self.existing_address = Address.objects.create(
            street="Tv Curuzu 1810",
            number="345",
            city="Belem",
            state="PA",
            country="BR",
            postal_code="66050000"
        )
        # Get initial address count
        initial_address_count = Address.objects.count()

        # Modify address data
        modified_payload = self.valid_payload.copy()
        modified_payload['address']['number'] = "346"  # Different number

        # Create assignor with different address
        response = self.client.post(
            reverse('public-assignor-create'),
            modified_payload,
            format='json'
        )

        # Verify response
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        # Verify new address was created
        self.assertEqual(Address.objects.count(), initial_address_count + 1)

        # Verify assignor uses new address
        assignor = Assignor.objects.get(
            fantasy_name=self.valid_payload['fantasy_name'])
        self.assertNotEqual(assignor.address.id, self.existing_address.id)
