from rest_framework import generics, permissions, serializers, filters, status
from rest_framework.views import APIView
from rest_framework.response import Response
from drawee.models import Person, Drawee, PreRegister, PersonalDocument
from file_manager.models import S3File
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi


class DraweeRegisterStatusView(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    """
    Endpoint that retrieves the registration status for a user based on their CPF.
    """
    permission_classes = (permissions.IsAuthenticated,)

    @swagger_auto_schema(
        operation_description="Retrieve the registration status of a user by their CPF.",
        manual_parameters=[
            openapi.Parameter(
                name='user_cpf',
                in_=openapi.IN_PATH,
                type=openapi.TYPE_STRING,
                description="CPF (Brazilian Individual Taxpayer Registry Number) of the user",
                required=True
            )
        ],
        responses={
            200: openapi.Response(
                description="OK",
                examples={
                    "application/json": {
                        "is_pre_register_created": True,
                        "is_pre_registred": True,
                        "is_personal_document_number_registered": True,
                        "is_person_created": True,
                        "is_phone_confirmed": False,
                        "is_email_confirmed": True,
                        "is_drawee_created": True,
                        "drawee_status": "active",
                        "is_documents_uploaded": True
                    }
                },
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        "is_pre_register_created": openapi.Schema(
                            type=openapi.TYPE_BOOLEAN,
                            description="Indicates if a pre-registration record exists for the given CPF."
                        ),
                        "is_pre_registred": openapi.Schema(
                            type=openapi.TYPE_BOOLEAN,
                            description="Indicates if the user is pre-registered (status == 'registred')."
                        ),
                        "is_personal_document_number_registered": openapi.Schema(
                            type=openapi.TYPE_BOOLEAN,
                            description="Indicates if a PersonalDocument record exists with this CPF."
                        ),
                        "is_person_created": openapi.Schema(
                            type=openapi.TYPE_BOOLEAN,
                            description="Indicates if a Person record is linked to this CPF."
                        ),
                        "is_phone_confirmed": openapi.Schema(
                            type=openapi.TYPE_BOOLEAN,
                            description="Indicates if the user's phone number is confirmed."
                        ),
                        "is_email_confirmed": openapi.Schema(
                            type=openapi.TYPE_BOOLEAN,
                            description="Indicates if the user's email address is confirmed."
                        ),
                        "is_drawee_created": openapi.Schema(
                            type=openapi.TYPE_BOOLEAN,
                            description="Indicates if a Drawee record is associated with this person."
                        ),
                        "drawee_status": openapi.Schema(
                            type=openapi.TYPE_STRING,
                            description="The status of the drawee (e.g., 'active', 'inactive', or None if no drawee)."
                        ),
                        "is_documents_uploaded": openapi.Schema(
                            type=openapi.TYPE_BOOLEAN,
                            description="Indicates if the user has uploaded the required documents (S3File records)."
                        ),
                    }
                )
            ),
            401: "Unauthorized",
            403: "Forbidden",
            404: "Not Found"
        }
    )
    def get(self, request, user_cpf):
        """
        Retrieves various status indicators related to the user's registration process based on CPF.

        - **is_pre_register_created:** True if a PreRegister record exists for the CPF.
        - **is_pre_registred:** True if the PreRegister is in 'registred' status.
        - **is_personal_document_number_registered:** True if PersonalDocument for this CPF exists.
        - **is_person_created:** True if a Person record associated with the CPF exists.
        - **is_phone_confirmed:** Indicates if the user's phone number is verified.
        - **is_email_confirmed:** Indicates if the user's email is verified.
        - **is_drawee_created:** True if a Drawee record exists for the associated Person.
        - **drawee_status:** The status of the Drawee (string or None).
        - **is_documents_uploaded:** True if there's at least one S3File associated with the Drawee.

        *Requires authentication.*
        """

        pre_register_status = self.get_user_pre_register(user_cpf)
        person_status, person = self.get_user_person_id(user_cpf)
        drawee_status, drawee = self.get_user_drawee_data(person.id)
        drawee_upload_document_status = self.get_user_drawee_upload_document_data(
            drawee)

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
                "is_pre_registred": pre_register.status == 'registred'
            }
        except PreRegister.DoesNotExist:
            return {"is_pre_register_created": False, "is_pre_registred": False}

    def get_user_person_id(self, user_cpf):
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
            return {"is_personal_document_number_registered": False, "is_person_created": False}, None

        except Person.DoesNotExist:
            return {"is_personal_document_number_registered": True, "is_person_created": False}, None

    def get_user_drawee_data(self, person_id):
        if not person_id:
            return {"is_drawee_created": False, "drawee_status": False}, None
        try:
            drawee = Drawee.objects.get(person=person_id)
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
            upload_document = S3File.objects.filter(drawee=drawee_id).exists()
            return {
                "is_documents_uploaded": upload_document
            }
        except S3File.DoesNotExist:
            return {"is_documents_uploaded": False}
