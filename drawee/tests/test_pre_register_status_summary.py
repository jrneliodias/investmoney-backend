from rest_framework.test import APITestCase
from django.urls import reverse
from drawee.models import PreRegister
from assignor.models import Procedure, ProcedureCategory


class PreRegisterStatusCountViewTest(APITestCase):

    def setUp(self):
        self.category = ProcedureCategory.objects.create(
            name="Test Category"
        )

        self.procedure = Procedure.objects.create(
            name="Test Procedure",
            description="Test Procedure Description",
            isActive=True,
            category_id=self.category.id,
            price=100.00
        )

        # Create some PreRegister instances with different statuses
        PreRegister.objects.create(
            name="John Doe",
            email="john@example.com",
            cpf="12345678901",
            status="pending",
            procedure=self.procedure,
        )
        PreRegister.objects.create(
            name="Jane Doe",
            email="jane@example.com",
            cpf="23456789012",
            status="registred",
            procedure=self.procedure,
        )
        PreRegister.objects.create(
            name="Mike Smith",
            email="mike@example.com",
            cpf="34567890123",
            status="rejected",
            procedure=self.procedure,
        )

    def test_get_pre_register_status_count(self):
        url = reverse('pre-register-status-summary')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        # Expected output: {'pending': 1, 'registred': 1, 'rejected': 1}
        self.assertEqual(response.json(), {
            'pending': 1,
            'registred': 1,
            'rejected': 1,
            'total': 3
        })
