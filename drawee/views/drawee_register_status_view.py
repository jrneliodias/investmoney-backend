from rest_framework import generics, permissions, serializers, filters, status
from rest_framework.views import APIView
from rest_framework.response import Response
from drawee.models import Person, Drawee, PreRegister, PersonalDocument
from file_manager.models import S3File
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from drawee.schemas import drawee_register_status_schema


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
            person = Person.objects.get(id=person.id)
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
            upload_document = S3File.objects.filter(drawee=drawee_id)
            return {
                "is_front_rg_uploaded": upload_document.filter(
                    type='front_rg_document'
                ).exists(),
                "is_back_rg_uploaded": upload_document.filter(
                    type='back_rg_document'
                ).exists(),
                "is_front_cnh_uploaded": upload_document.filter(
                    type='front_cnh_document'
                ).exists(),
                "is_back_cnh_uploaded": upload_document.filter(
                    type='back_cnh_document'
                ).exists(),
                "is_front_selfie_uploaded": upload_document.filter(
                    type='front_selfie_document'
                ).exists(),
                "is_document_selfie_uploaded": upload_document.filter(
                    type='document_selfie_document'
                ).exists(),
                "is_income_proof_uploaded": upload_document.filter(
                    type='income_proof_document'
                ).exists(),
                "is_residence_proof_uploaded": upload_document.filter(
                    type='residence_proof_document'
                ).exists(),

            }
        except S3File.DoesNotExist:
            return {
                "is_front_rg_uploaded": False,
                "is_back_rg_uploaded": False,
                "is_front_cnh_uploaded": False,
                "is_back_cnh_uploaded": False,
                "is_front_selfie_uploaded": False,
                "is_document_selfie_uploaded": False,
                "is_income_proof_uploaded": False,
                "is_residence_proof_uploaded": False
            }
