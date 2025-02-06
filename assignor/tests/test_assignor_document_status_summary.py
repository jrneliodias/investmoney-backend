from rest_framework import status
from django.urls import reverse
from file_manager.models import AssignorS3File
from authentication.tests import BaseUserSetup
from utils.enums.document_types import AssignorDocumentType, AssignorDocumentCategory
import json


class AssignorDocumentStatusSummaryTest(BaseUserSetup):
    def setUp(self):
        super().setUp()

        self.partner_2_front_rg = AssignorS3File.objects.create(
            assignor=self.assignor_2,
            file_name="RG.jpg",
            file_url="https://www.google.com",
            type=AssignorDocumentType.PARTNER_FRONT_RG_DOCUMENT,
            category=AssignorDocumentCategory.PHOTO_DOCUMENTS,
            status="SENT",
        )

        self.partner_2_back_rg = AssignorS3File.objects.create(
            assignor=self.assignor_2,
            file_name="RG.jpg",
            file_url="https://www.google.com",
            type=AssignorDocumentType.PARTNER_BACK_RG_DOCUMENT,
            category=AssignorDocumentCategory.PHOTO_DOCUMENTS,
            status="SENT",
        )

        self.partner_3_front_cnh = AssignorS3File.objects.create(
            assignor=self.assignor_3,
            file_name="CNH.jpg",
            file_url="https://www.google.com",
            type=AssignorDocumentType.PARTNER_FRONT_CNH_DOCUMENT,
            category=AssignorDocumentCategory.PHOTO_DOCUMENTS,
            status="SENT",
        )

        self.partner_4_front_rg = AssignorS3File.objects.create(
            assignor=self.assignor_4,
            file_name="RG.jpg",
            file_url="https://www.google.com",
            type=AssignorDocumentType.PARTNER_FRONT_RG_DOCUMENT,
            category=AssignorDocumentCategory.PHOTO_DOCUMENTS,
        )

        self.partner_4_back_rg = AssignorS3File.objects.create(
            assignor=self.assignor_4,
            file_name="RG.jpg",
            file_url="https://www.google.com",
            type=AssignorDocumentType.PARTNER_BACK_RG_DOCUMENT,
            category=AssignorDocumentCategory.PHOTO_DOCUMENTS,
        )

        self.partner_4_operating_license = AssignorS3File.objects.create(
            assignor=self.assignor_4,
            file_name="RG.jpg",
            file_url="https://www.google.com",
            type=AssignorDocumentType.OPERATING_LICENSE,
            category=AssignorDocumentCategory.OPERATING_LICENSE,
        )

        self.partner_4_partner_address_proof = AssignorS3File.objects.create(
            assignor=self.assignor_4,
            file_name="RG.jpg",
            file_url="https://www.google.com",
            type=AssignorDocumentType.PARTNER_ADDRESS_PROOF,
            category=AssignorDocumentCategory.ADDRESS_PROOF,
        )

        self.partner_4_business_address_proof = AssignorS3File.objects.create(
            assignor=self.assignor_4,
            file_name="RG.jpg",
            file_url="https://www.google.com",
            type=AssignorDocumentType.BUSINESS_ADDRESS_PROOF,
            category=AssignorDocumentCategory.ADDRESS_PROOF,
        )

        self.partner_4_cro = AssignorS3File.objects.create(
            assignor=self.assignor_4,
            file_name="RG.jpg",
            file_url="https://www.google.com",
            type=AssignorDocumentType.CRO,
            category=AssignorDocumentCategory.COUNCIL_CARD,
        )

        self.partner_4_crm = AssignorS3File.objects.create(
            assignor=self.assignor_4,
            file_name="RG.jpg",
            file_url="https://www.google.com",
            type=AssignorDocumentType.CRM,
            category=AssignorDocumentCategory.COUNCIL_CARD,
        )

        self.partner_4_aesthetic_certification = AssignorS3File.objects.create(
            assignor=self.assignor_4,
            file_name="RG.jpg",
            file_url="https://www.google.com",
            type=AssignorDocumentType.AESTHETIC_CERTIFICATION,
            category=AssignorDocumentCategory.COUNCIL_CARD,
        )

        self.partner_4_revenue = AssignorS3File.objects.create(
            assignor=self.assignor_4,
            file_name="RG.jpg",
            file_url="https://www.google.com",
            type=AssignorDocumentType.ANNUAL_REVENUE,
            category=AssignorDocumentCategory.REVENUE,
        )

        self.base_response = {
            "is_all_documents_approved": False,
            "is_revenue_uploaded": False,
            "is_revenue_approved": False,
            "is_operating_license_uploaded": False,
            "is_operating_license_approved": False,
            "is_address_proof_uploaded": False,
            "is_address_proof_approved": False,
            "is_council_card_uploaded": False,
            "is_council_card_approved": False,
            "is_photo_documents_uploaded": False,
            "is_photo_documents_approved": False
        }

    def test_no_assignor_uploaded_documents_will_return_false_for_all_fields(self):
        self.authenticate(self.assignor_user)
        url = reverse(
            'assignor-uploaded-documents-status',
            args=[self.assignor.cnpj]
        )
        response = self.client.get(url, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, self.base_response)

    def test_photo_documents_return_true_for_assignor_2(self):
        self.authenticate(self.assignor_user)
        url = reverse(
            'assignor-uploaded-documents-status',
            args=[self.assignor_2.cnpj]
        )

        response = self.client.get(url, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["is_photo_documents_uploaded"], True)

    def test_photo_documents_return_true_for_assignor_3(self):
        self.authenticate(self.assignor_user)
        url = reverse(
            'assignor-uploaded-documents-status',
            args=[self.assignor_3.cnpj]
        )

        self.expected_response = {
            **self.base_response,
            "is_photo_documents_uploaded": True,
        }

        response = self.client.get(url, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, self.expected_response)

    def test_partner_4_documents_return_true_for_all_fields(self):
        self.authenticate(self.assignor_user)
        url = reverse(
            'assignor-uploaded-documents-status',
            args=[self.assignor_4.cnpj]
        )

        response = self.client.get(url, format='json')

        print(json.dumps(response.data, indent=4))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["is_all_documents_approved"], False)
        self.assertEqual(response.data["is_revenue_uploaded"], True)
        self.assertEqual(response.data["is_revenue_approved"], False)
        self.assertEqual(response.data["is_operating_license_uploaded"], True)
        self.assertEqual(response.data["is_operating_license_approved"], False)
        self.assertEqual(response.data["is_address_proof_uploaded"], True)
        self.assertEqual(response.data["is_address_proof_approved"], False)
        self.assertEqual(response.data["is_council_card_uploaded"], True)
        self.assertEqual(response.data["is_council_card_approved"], False)
        self.assertEqual(response.data["is_photo_documents_uploaded"], True)
        self.assertEqual(response.data["is_photo_documents_approved"], False)

    def test_partner_4_documents_return_true_for_all_fields(self):
        self.authenticate(self.assignor_user)
        url = reverse(
            'assignor-uploaded-documents-status',
            args=[self.assignor_4.cnpj]
        )

        AssignorS3File.objects.filter(
            assignor=self.assignor_4
        ).update(status='APPROVED')

        response = self.client.get(url, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["is_all_documents_approved"], True)

    def test_partner_4_with_only_cro_document_concil_card_will_return_true(self):
        self.authenticate(self.assignor_user)
        url = reverse(
            'assignor-uploaded-documents-status',
            args=[self.assignor_4.cnpj]

        )

        self.partner_4_aesthetic_certification.delete()
        self.partner_4_cro.delete()

        response = self.client.get(url, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["is_council_card_uploaded"], True)
        self.assertEqual(response.data["is_council_card_approved"], False)
