from rest_framework.test import APITestCase
from django.urls import reverse
from drawee.models import PreRegister
from assignor.models import Procedure, ProcedureCategory, PreRegisterProcedure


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
        self.pre_register = PreRegister.objects.create(
            name="John Doe",
            email="john@example.com",
            cpf="00913404209",
            phone="1234567890",
            status="pending",

        )
        self.pre_register_procedure = PreRegisterProcedure.objects.create(
            pre_register=self.pre_register,
            procedure=self.procedure,
            quantity=1
        )
        self.pre_register_2 = PreRegister.objects.create(
            name="Jane Doe",
            email="jane@example.com",
            cpf="13404209009",
            phone="0987654321",
            status="registred",

        )
        self.pre_register_procedure_2 = PreRegisterProcedure.objects.create(
            pre_register=self.pre_register_2,
            procedure=self.procedure,
            quantity=3
        )

        self.pre_register_3 = PreRegister.objects.create(
            name="Mike Smith",
            email="mike@example.com",
            cpf="34567890123",
            status="rejected",

        )

        self.pre_register_procedure_3 = PreRegisterProcedure.objects.create(
            pre_register=self.pre_register_3,
            procedure=self.procedure,
            quantity=3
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
