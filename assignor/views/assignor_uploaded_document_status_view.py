from rest_framework import generics, permissions, serializers, filters, status
from rest_framework.views import APIView
from rest_framework.response import Response
from assignor.models import Assignor
from file_manager.models import AssignorS3File
from file_manager.serializers import AssignorS3FileSerializer
from assignor.serializers.assignor_serializer import AssignorDetailSerializer
from utils.enums.document_types import AssignorDocumentType


class AssignorUploadedDocumentStatusView(APIView):
  def get(self, request, cnpj):
    try:
      assignor = Assignor.objects.get(cnpj=cnpj)
    except Assignor.DoesNotExist:
      Response({"details": "Assignal not found"}, status=status.HTTP_404_NOT_FOUND)

    s3File = AssignorS3File.objects.filter(assignor=assignor)
    revenue = self.get_revenue_type(s3File)
    operating_license = self.get_operating_license_status(s3File)
    address_proof = self.get_address_proof_status(s3File)
    council_card = self.get_council_card_status(s3File)

    is_approved = self.get_is_approved_all(s3File)

    category_document_status = {
        "is_all_documents_approved": is_approved,
        **revenue,
        **operating_license,
        **address_proof,
        **council_card,
    }

    return Response(category_document_status ,status=status.HTTP_200_OK)
  
  def get_revenue_type(self, s3File):
    if s3File.filter(type=AssignorDocumentType.NATIONAL_SIMPLE_EXTRACT).exists() or s3File.filter(type=AssignorDocumentType.ANNUAL_REVENUE).exists():
      return {
        "is_revenue_uploaded": True,
        "is_revenue_Approved": self.get_is_approved(s3File, "REVENUE")
      }
    return {
      "is_revenue_uploaded": False,
      "is_revenue_Approved": False
    }
  
  def get_operating_license_status(self, s3File):
    if s3File.filter(type=AssignorDocumentType.OPERATING_LICENSE).exists():
      return {
        "is_operating_license_uploaded": True,
        "is_operating_license_Approved": self.get_is_approved(s3File, "OPERATING_LICENSE")
      }
    return {
        "is_operating_license_uploaded": False,
        "is_operating_license_Approved": False
    }
  
  def get_address_proof_status(self, s3File):
    if s3File.filter(type=AssignorDocumentType.PARTNER_ADDRESS_PROOF).exists() or s3File.filter(type=AssignorDocumentType.BUSINESS_ADDRESS_PROOF).exists():
      return {
        "is_address_proof_uploaded": True,
        "is_address_proof_approved": self.get_is_approved(s3File, "ADDRESS_PROOF")
      }
    return {
        "is_address_proof_uploaded": False,
        "is_address_proof_Approved": False
    }
  
  def get_council_card_status(self, s3File):
    if s3File.filter(type=AssignorDocumentType.CRO).exists() or s3File.filter(type=AssignorDocumentType.CRM).exists() or s3File.filter(type=AssignorDocumentType.AESTHETIC_CERTIFICATION).exists():
      return {
        "is_council_card_uploaded": True,
        "is_council_card_approved": self.get_is_approved(s3File, "COUNCIL_CARD")
      }
    return {
        "is_council_card_uploaded": False,
        "is_council_card_Approved": False
    }
  
  def get_is_approved_all(self, s3File):
    for file in s3File:
      if file.status != "APPROVED":
        return False
    return True
  
  def get_is_approved(self, s3File, category):
    filtered = s3File.filter(category=category)
    return filtered.filter(status="APPROVED").exists()
