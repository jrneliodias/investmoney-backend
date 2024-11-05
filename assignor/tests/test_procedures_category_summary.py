from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from drawee.models import Address
from assignor.models import Assignor, Procedure, ProcedureCategory
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from django.test import TestCase


class ProcedureCategorySummaryTest(APITestCase):
    def setUp(self):
        self.client = APIClient()
        # Authenticate the client using force_authenticate

        self.user = User.objects.create_user(
            username='jrneliodias', password='admin@2024')
        refresh = RefreshToken.for_user(self.user)
        self.access_token = str(refresh.access_token)

        # Authenticate the client using the JWT token
        self.client.credentials(
            HTTP_AUTHORIZATION='Bearer ' + self.access_token)

        self.category_1 = ProcedureCategory.objects.create(
            name="Skincare")
        self.category_2 = ProcedureCategory.objects.create(
            name="Hair Care")

        self.category_3 = ProcedureCategory.objects.create(
            name="Body Care")

        self.procedure_1 = Procedure.objects.create(
            name="Facial Cleanse",
            description="Deep concentrate of the skin",
            isActive=True,
            category_id=self.category_1.id,
            price=50.00
        )

        self.procedure_2 = Procedure.objects.create(
            name="Facial Wash",
            description="Deep concentrate of the skin",
            isActive=True,
            category_id=self.category_1.id,
            price=50.00
        )

        self.procedure_3 = Procedure.objects.create(
            name="Facial Massage",
            description="Deep concentrate of the skin",
            isActive=True,
            category_id=self.category_2.id,
            price=50.00
        )

        self.procedure_4 = Procedure.objects.create(
            name="Facial Exfoliation",
            description="Deep concentrate of the skin",
            isActive=False,
            category_id=self.category_3.id,
            price=50.00
        )

        self.procedure_5 = Procedure.objects.create(
            name="Hair Wash",
            description="Deep concentrate of the hair",
            isActive=True,
            category_id=self.category_3.id,
            price=50.00
        )

    def test_get_procedure_category_summary_correct(self):
        """
        Ensure an Assignor can be created successfully with valid data.
        """
        response = self.client.get(
            reverse('procedure-category-summary'),
        )

        response_data = response.data
        total_categories = ProcedureCategory.objects.count()
        tota_procedures = Procedure.objects.count()
        total_active_procedures = Procedure.objects.filter(
            isActive=True).count()
        total_inactive_procedures = tota_procedures - total_active_procedures

        self.assertEqual(response_data['total_procedures'], tota_procedures)
        self.assertEqual(
            response_data['total_active_procedures'],
            total_active_procedures
        )
        self.assertEqual(
            response_data['total_inactive_procedures'],
            total_inactive_procedures
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.assertEqual(len(response_data['summary']), total_categories)
