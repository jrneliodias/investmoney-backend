from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from drawee.models import Address
from assignor.models import Assignor, Procedure, ProcedureCategory
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from django.test import TestCase
from authentication.tests import BaseUserSetup


class ProcedureCategorySummaryTest(BaseUserSetup):
    def setUp(self):
        super().setUp()

        self.category_1 = ProcedureCategory.objects.create(
            name="Skincare")
        self.category_2 = ProcedureCategory.objects.create(
            name="Hair Care")

        self.category_3 = ProcedureCategory.objects.create(
            name="Body Care")

        self.procedure_1 = Procedure.objects.create(
            assignor=self.assignor,
            name="Facial Cleanse",
            description="Deep concentrate of the skin",
            isActive=True,
            category_id=self.category_1.id,
            price=50.00
        )

        self.procedure_2 = Procedure.objects.create(
            assignor=self.assignor,
            name="Facial Wash",
            description="Deep concentrate of the skin",
            isActive=True,
            category_id=self.category_1.id,
            price=50.00
        )

        self.procedure_3 = Procedure.objects.create(
            assignor=self.assignor_2,
            name="Facial Massage",
            description="Deep concentrate of the skin",
            isActive=True,
            category_id=self.category_2.id,
            price=50.00
        )

        self.procedure_4 = Procedure.objects.create(
            assignor=self.assignor_2,
            name="Facial Exfoliation",
            description="Deep concentrate of the skin",
            isActive=False,
            category_id=self.category_3.id,
            price=50.00
        )

        self.procedure_5 = Procedure.objects.create(
            assignor=self.assignor_2,
            name="Hair Wash",
            description="Deep concentrate of the hair",
            isActive=True,
            category_id=self.category_3.id,
            price=50.00
        )

    def test_admin_get_procedure_category_summary_success(self):
        self.authenticate(self.admin_user)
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

    def test_assignor_get_procedure_category_summary_success(self):
        self.authenticate(self.assignor_user)
        """
        Ensure an Assignor can be created successfully with valid data.
        """
        response = self.client.get(
            reverse('procedure-category-summary'),
        )

        response_data = response.data

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_drawee_get_procedure_category_summary_fails(self):
        self.authenticate(self.drawee_user)
        """
        Ensure an Assignor can be created successfully with valid data.
        """
        response = self.client.get(
            reverse('procedure-category-summary'),
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
