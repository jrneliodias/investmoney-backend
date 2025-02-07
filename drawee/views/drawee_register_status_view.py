from rest_framework import generics, permissions, serializers, filters, status
from rest_framework.views import APIView
from rest_framework.response import Response
from drawee.models import Person, Drawee, PreRegister, PersonalDocument
from file_manager.models import S3File
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from drawee.schemas import drawee_register_status_schema
from utils.enums.drawee_document_types import DraweeDocumentUploadType


class DraweeRegisterStatusView(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    """
    Endpoint that retrieves the registration status for a user based on their CPF.
    """
    permission_classes = (permissions.IsAuthenticated,)

    @swagger_auto_schema(**drawee_register_status_schema)
    def get(self, request, user_cpf):

        pre_register_status = self.get_user_pre_register(user_cpf)
        person_status, person = self.get_user_person(user_cpf)
        drawee_status, drawee = self.get_user_drawee_data(person)
        drawee_upload_document_status = (
            self.get_user_drawee_upload_document_data(drawee)
        )


        response_data = {
            **pre_register_status,
            **person_status,
            **drawee_status,
            "is_all_documents_approved": self.get_is_all_documents_approved(drawee_upload_document_status),
            **drawee_upload_document_status
        }

        return Response(response_data, status=status.HTTP_200_OK)

    def get_user_pre_register(self, user_cpf):
        try:
            pre_register = PreRegister.objects.get(cpf=user_cpf)
            return {
                "is_pre_register_created": True,
                "is_pre_registered": pre_register.status == 'registered'
            }
        except PreRegister.DoesNotExist:
            return {"is_pre_register_created": False, "is_pre_registered": False}

    def get_user_person(self, user_cpf):
        try:
            person = (
                PersonalDocument.objects
                .get(identification_number=user_cpf)
                .user
            )

            return {
                "is_personal_document_number_registered": True,
                "is_person_created": True,
                "is_phone_confirmed": person.is_phone_confirmed,
                "is_email_confirmed": person.is_email_confirmed
            }, person
        except PersonalDocument.DoesNotExist:
            return {
                "is_personal_document_number_registered": False,
                "is_person_created": False,
                "is_phone_confirmed": False,
                "is_email_confirmed": False
            }, None

        except Person.DoesNotExist:
            return {"is_personal_document_number_registered": True, "is_person_created": False}, None

    def get_user_drawee_data(self, person):
        if not person:
            return {"is_drawee_created": False, "drawee_status": False}, None
        try:
            drawee = Drawee.objects.get(person=person)
            return {
                "is_drawee_created": True,
                "drawee_status": drawee.status
            }, drawee
        except Drawee.DoesNotExist:
            return {"is_drawee_created": False, "drawee_status": None}, None

    def get_user_drawee_upload_document_data(self, drawee_id):
        if not drawee_id:
            return {"is_documents_uploaded": False}
        try:
            upload_document = S3File.objects.filter(drawee=drawee_id, is_deleted=False).values('type', 'status')

            front_rg = self.get_front_rg_status(upload_document, DraweeDocumentUploadType.FRONT_RG_DOCUMENT.value)
            back_rg = self.get_back_rg_status(upload_document, DraweeDocumentUploadType.BACK_RG_DOCUMENT.value)
            front_cnh = self.get_front_cnh_status(upload_document, DraweeDocumentUploadType.FRONT_CNH.value)
            back_cnh = self.get_back_cnh_status(upload_document, DraweeDocumentUploadType.BACK_CNH.value)
            front_selfie = self.get_front_selfie_status(upload_document, DraweeDocumentUploadType.FRONT_SELFIE.value)
            document_selfie = self.get_document_selfie_status(upload_document, DraweeDocumentUploadType.DOCUMENT_SELFIE.value)
            income_proof = self.get_income_proof_status(upload_document, DraweeDocumentUploadType.INCOME_PROOF.value)
            residence_proof = self.get_residence_proof_status(upload_document, DraweeDocumentUploadType.RESIDENCE_PROOF.value)

            return {
                **front_rg,
                **back_rg,
                **front_cnh,
                **back_cnh,
                **front_selfie,
                **document_selfie,
                **income_proof,
                **residence_proof
            }
        except S3File.DoesNotExist:
            return {
                "is_front_rg_uploaded": False,
                "is_front_rg_approved": False,
                "is_back_rg_uploaded": False,
                "is_back_rg_approved": False,
                "is_front_cnh_uploaded": False,
                "is_front_cnh_approved": False,
                "is_back_cnh_uploaded": False,
                "is_back_cnh_approved": False,
                "is_front_selfie_uploaded": False,
                "is_front_selfie_approved": False,
                "is_document_selfie_uploaded": False,
                "is_document_selfie_approved": False,
                "is_income_proof_uploaded": False,
                "is_income_proof_approved": False,
                "is_residence_proof_uploaded": False,
                "is_residence_proof_approved": False
            }
    
    def get_front_rg_status(self, files, type):

        for file in files:
            if file["type"] in type:
                return {
                    "is_front_rg_uploaded": True,
                    "is_front_rg_approved": file["status"] == "approved"
                }
        return {
            "is_front_rg_uploaded": False,
            "is_front_rg_approved": False
        }
    
    def get_back_rg_status(self, files, type):
        for file in files:
            if file["type"] in type:
                return {
                    "is_back_rg_uploaded": True,
                    "is_back_rg_approved": file["status"] == "approved"
                }
        return {
            "is_back_rg_uploaded": False,
            "is_back_rg_approved": False
        }
    
    def get_front_cnh_status(self, files, type):
        for file in files:
            if file["type"] in type:
                return {
                    "is_front_cnh_uploaded": True,
                    "is_front_cnh_approved": file["status"] == "approved"
                }
        return {
            "is_front_cnh_uploaded": False,
            "is_front_cnh_approved": False
        }
    
    def get_back_cnh_status(self, files, type):
        for file in files:
            if file["type"] in type:
                return {
                    "is_back_cnh_uploaded": True,
                    "is_back_cnh_approved": file["status"] == "approved"
                }
        return {
            "is_back_cnh_uploaded": False,
            "is_back_cnh_approved": False
        }
    
    def get_front_selfie_status(self, files, type):
        for file in files:
            if file["type"] in type:
                return {
                    "is_front_selfie_uploaded": True,
                    "is_front_selfie_approved": file["status"] == "approved"
                }
        return {
            "is_front_selfie_uploaded": False,
            "is_front_selfie_approved": False
        }
    
    def get_document_selfie_status(self, files, type):
        for file in files:
            if file["type"] in type:
                return {
                    "is_document_selfie_uploaded": True,
                    "is_document_selfie_approved": file["status"] == "approved"
                }
        return {
            "is_document_selfie_uploaded": False,
            "is_document_selfie_approved": False
        }
    
    def get_income_proof_status(self, files, type):
        for file in files:
            if file["type"] in type:
                return {
                    "is_income_proof_uploaded": True,
                    "is_income_proof_approved": file["status"] == "approved"
                }
        return {
            "is_income_proof_uploaded": False,
            "is_income_proof_approved": False
        }
    
    def get_residence_proof_status(self, files, type):
        for file in files:
            if file["type"] in type:
                return {
                    "is_residence_proof_uploaded": True,
                    "is_residence_proof_approved": file["status"] == "approved"
                }
        return {
            "is_residence_proof_uploaded": False,
            "is_residence_proof_approved": False
        }
    
    def get_is_all_documents_approved(self, drawee_upload_document_status):
        status_list = [value for key, value in drawee_upload_document_status.items()]
        return all(isinstance(value, bool) and value for value in status_list)
