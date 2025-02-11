from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from assignor.models import Assignor
from file_manager.models import AssignorS3File
from utils.enums.document_types import AssignorDocumentType, AssignorDocumentCategory, AssignorDocumentStatus
from authentication.permissions import IsAdmin, IsAssignor


class AssignorUploadedDocumentStatusView(APIView):
    permission_classes = (
        permissions.IsAuthenticated, (IsAdmin | IsAssignor)
    )

    def get(self, request, cnpj):
        if not cnpj:
            return Response({"detail": "Assignor CNPJ is required."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            files = (
                AssignorS3File.objects.filter(
                    assignor__cnpj=cnpj,
                    is_deleted=False
                )
                .values('type', 'status', 'category')
                .order_by('-updated_at')
            )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        if not files:
            response = {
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
                "is_photo_documents_approved": False,
                "is_bank_details_uploaded": False,
                "is_bank_details_approved": False
            }
            return Response(response, status=status.HTTP_200_OK)

        revenue = self.get_revenue_type(
            files, AssignorDocumentCategory.REVENUE)
        operating_license = self.get_operating_license_status(
            files, AssignorDocumentCategory.OPERATING_LICENSE)
        address_proof = self.get_address_proof_status(
            files, AssignorDocumentCategory.ADDRESS_PROOF)
        council_card = self.get_council_card_status(
            files, AssignorDocumentCategory.COUNCIL_CARD)
        photo_documents = self.get_photo_documents_status(
            files, AssignorDocumentCategory.PHOTO_DOCUMENTS)
        bank_details = self.get_bank_details_status(
            files, AssignorDocumentCategory.BANK_DETAILS
        )

        is_approved = all([
            revenue.get('is_revenue_approved'),
            operating_license.get('is_operating_license_approved'),
            address_proof.get('is_address_proof_approved'),
            council_card.get('is_council_card_approved'),
            photo_documents.get('is_photo_documents_approved'),
            bank_details.get('is_bank_details_approved')
        ])

        category_document_status = {
            "is_all_documents_approved": is_approved,
            **revenue,
            **operating_license,
            **address_proof,
            **council_card,
            **photo_documents,
            **bank_details
        }

        return Response(category_document_status, status=status.HTTP_200_OK)

    def get_revenue_type(self, files, category_type):
        revenue_types = [
            AssignorDocumentType.NATIONAL_SIMPLE_EXTRACT,
            AssignorDocumentType.ANNUAL_REVENUE
        ]

        for file in files:
            if file["type"] in revenue_types:
                return {
                    "is_revenue_uploaded": file['status'] != AssignorDocumentStatus.REPROVED and file['status'] != AssignorDocumentStatus.REVIEW,
                    "is_revenue_approved": self.get_file_by_category_approved(files, category_type)
                }
        return {
            "is_revenue_uploaded": False,
            "is_revenue_approved": False
        }

    def get_operating_license_status(self, files, category_type):
        revenue_types = [
            AssignorDocumentType.OPERATING_LICENSE
        ]
        for file in files:
            if file["type"] in revenue_types:
                return {
                    "is_operating_license_uploaded": file['status'] != AssignorDocumentStatus.REPROVED and file['status'] != AssignorDocumentStatus.REVIEW,
                    "is_operating_license_approved": self.get_file_by_category_approved(files, category_type)
                }
        return {
            "is_operating_license_uploaded": False,
            "is_operating_license_approved": False
        }

    def get_address_proof_status(self, files, category_type):
        partner_address = list(filter(
            lambda x: x["type"] == AssignorDocumentType.PARTNER_ADDRESS_PROOF,
            files
        ))

        if not partner_address:
            return {
                "is_address_proof_uploaded": False,
                "is_address_proof_approved": False
            }

        business_address = list(filter(
            lambda x: x["type"] == AssignorDocumentType.BUSINESS_ADDRESS_PROOF,
            files
        ))

        if business_address:
            is_uploaded = (business_address[0]['status'] != AssignorDocumentStatus.REPROVED and business_address[0]['status'] != AssignorDocumentStatus.REVIEW) and (
                partner_address[0]['status'] != AssignorDocumentStatus.REPROVED and partner_address[0]['status'] != AssignorDocumentStatus.REVIEW)

            return {
                "is_address_proof_uploaded": is_uploaded,
                "is_address_proof_approved": self.get_is_file_approved(business_address) and self.get_is_file_approved(partner_address)
            }
        return {
            "is_address_proof_uploaded": False,
            "is_address_proof_approved": False
        }

    def get_council_card_status(self, files, category_type):

        revenue_types = [
            AssignorDocumentType.CRO,
            AssignorDocumentType.CRM,
            AssignorDocumentType.AESTHETIC_CERTIFICATION
        ]

        for file in files:
            if file["type"] in revenue_types:
                return {
                    "is_council_card_uploaded": file['status'] != AssignorDocumentStatus.REPROVED and file['status'] != AssignorDocumentStatus.REVIEW,
                    "is_council_card_approved": self.get_file_by_category_approved(files, category_type)
                }
        return {
            "is_council_card_uploaded": False,
            "is_council_card_approved": False
        }

    def get_photo_documents_status(self, files, category_type):
        partner_passport = list(filter(
            lambda x: x["type"] == AssignorDocumentType.PARTNER_PASSPORT_DOCUMENT,
            files
        ))

        if partner_passport:
            return {
                "is_photo_documents_uploaded": partner_passport[0]["status"] != AssignorDocumentStatus.REPROVED and partner_passport[0]["status"] != AssignorDocumentStatus.REVIEW,
                "is_photo_documents_approved": self.get_file_by_category_approved(files, category_type)
            }

        partner_cnh = list(filter(
            lambda x: x["type"] == AssignorDocumentType.PARTNER_FRONT_CNH_DOCUMENT,
            files
        ))

        if partner_cnh:
            return {
                "is_photo_documents_uploaded": partner_cnh[0]["status"] != AssignorDocumentStatus.REPROVED and partner_cnh[0]["status"] != AssignorDocumentStatus.REVIEW,
                "is_photo_documents_approved": self.get_file_by_category_approved(files, category_type)
            }

        partner_front_rg = list(filter(
            lambda x: x["type"] == AssignorDocumentType.PARTNER_FRONT_RG_DOCUMENT,
            files
        ))

        if not partner_front_rg:
            return {
                "is_photo_documents_uploaded": False,
                "is_photo_documents_approved": False
            }

        partner_back_rg = list(filter(
            lambda x: x["type"] == AssignorDocumentType.PARTNER_BACK_RG_DOCUMENT,
            files
        ))

        if partner_back_rg:

            is_uploaded = (partner_front_rg[0]['status'] != AssignorDocumentStatus.REPROVED and partner_front_rg[0]['status'] != AssignorDocumentStatus.REVIEW) and (
                partner_back_rg[0]['status'] != AssignorDocumentStatus.REPROVED and partner_back_rg[0]['status'] != AssignorDocumentStatus.REVIEW)

            return {
                "is_photo_documents_uploaded": is_uploaded,
                "is_photo_documents_approved": self.get_is_file_approved(partner_back_rg) and self.get_is_file_approved(partner_front_rg)
            }
        return {
            "is_photo_documents_uploaded": False,
            "is_photo_documents_approved": False
        }

    def get_bank_details_status(self, files, category_type):
        revenue_types = [
            AssignorDocumentType.DEPOSIT_RECEIPT,
            AssignorDocumentType.BANK_STATEMENT
        ]

        for file in files:
            if file["type"] in revenue_types:
                return {
                    "is_bank_details_uploaded": file['status'] != AssignorDocumentStatus.REPROVED and file['status'] != AssignorDocumentStatus.REVIEW,
                    "is_bank_details_approved": self.get_file_by_category_approved(files, category_type)
                }
        return {
            "is_bank_details_uploaded": False,
            "is_bank_details_approved": False
        }

    def get_is_all_approved(self, files):
        if not files:
            return False
        for file in files:
            if file["status"] != AssignorDocumentStatus.APPROVED:
                return False
        return True

    def get_is_file_approved(self, files):
        filtered_items = list(filter(
            lambda x: x["status"] == AssignorDocumentStatus.APPROVED,
            files
        ))
        return bool(filtered_items)

    def get_file_by_category_approved(self, files, category_type):
        filtered_items = list(filter(
            lambda x: x["status"] == AssignorDocumentStatus.APPROVED and x["category"] == category_type,
            files
        ))
        return bool(filtered_items)
