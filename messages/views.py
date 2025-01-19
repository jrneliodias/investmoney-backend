from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from messages.services.message_service import MessageService
from .services.twilio_service import TwilioService
from authentication.permissions import IsAdmin, IsAssignor, IsDrawee
from rest_framework.permissions import IsAuthenticated
from rest_framework import serializers
from drawee.models import Person, PreRegister
from drf_yasg.utils import swagger_auto_schema
from .schemas import *
from .services.sendgrid_service import SendGridService


class ApiBaseView(APIView):
    def _get_request_data(self, request, param, required=True, default=None):
        _params = request.data.get(param, default)
        if not _params and required:
            raise ValueError(f'"{param}" is required')
        return _params


class SendSmsMessageView(ApiBaseView):
    permission_classes = (IsAuthenticated, IsAdmin | IsAssignor)

    @swagger_auto_schema(**SEND_SMS_MESSAGE_DOC)
    def post(self, request):
        twilio_service = TwilioService()
        try:
            to = self._get_request_data(request, 'to')
            body = self._get_request_data(request, 'body')
            from_ = self._get_request_data(
                request,
                param='from',
                required=False,
                default=twilio_service.twilio_sms_number
            )

            message_response = twilio_service.send_sms_message(
                body=body,
                from_=from_,
                to=to
            )

            return Response(message_response, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class ResendSmsVerificationCodeMessageView(ApiBaseView):

    @swagger_auto_schema(**RESEND_SMS_VERIFICATION_CODE_DOC)
    def post(self, request):

        try:
            person_id = self._get_request_data(request, 'person_id')

            person = self._get_person_by_id(person_id)
            message_response = self._send_verification_code_sms_to_drawee_person_phone(
                person)

            return Response(message_response, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def _send_verification_code_sms_to_drawee_person_phone(self, person):
        phone_confirmation_code = person.phone_confirmation_code
        drawee_phone = person.phone
        twilio_service = TwilioService()
        message_body = f"INVEST MONEY APP: Seu código de confirmação é {phone_confirmation_code}"
        try:
            return twilio_service.send_sms_message(
                body=message_body,
                to=drawee_phone
            )
        except Exception as e:
            raise serializers.ValidationError(
                {"sms_error": f"Failed to send SMS: {str(e)}"})

    def _get_person_by_id(self, person_id):
        try:
            return Person.objects.get(id=person_id)
        except Person.DoesNotExist:
            raise serializers.ValidationError({'error': "Person not found."})


class SendWhatsappVerificationCodeMessageView(ApiBaseView):
    permission_classes = (IsAuthenticated, IsAdmin | IsAssignor)

    @swagger_auto_schema(**SEND_WHATSAPP_VERIFICATION_CODE_DOC)
    def post(self, request):
        twilio_service = TwilioService()
        try:
            to = self._get_request_data(request, 'to')
            verification_code = self._get_request_data(
                request,
                'verification_code'
            )
            from_ = self._get_request_data(
                request,
                param='from',
                required=False,
                default=twilio_service.twilio_whatsapp_number
            )

            message_response = twilio_service.send_whatsapp_verification_code_message(
                verification_code=verification_code,
                to=to,
                from_=from_
            )

            return Response(message_response, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class SendWhatsappDraweeLoginView(ApiBaseView):
    permission_classes = (IsAuthenticated, IsAdmin | IsAssignor)

    @swagger_auto_schema(**SEND_WHATSAPP_DRAWEE_LOGIN_DOC)
    def post(self, request):
        twilio_service = TwilioService()
        try:
            to = self._get_request_data(request, 'to')
            username = self._get_request_data(request, 'username')
            password = self._get_request_data(request, 'password')

            message_response = twilio_service.send_whatsapp_drawee_login(
                to=to,
                username=username,
                password=password
            )

            return Response(message_response, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class ResendWhatsappDraweeLoginView(ApiBaseView):
    permission_classes = (IsAuthenticated, IsAdmin | IsAssignor)

    @swagger_auto_schema(**RESEND_WHATSAPP_DRAWEE_LOGIN_DOC)
    def post(self, request):

        try:
            pre_register_id = self._get_request_data(
                request, 'pre_register_id')

            pre_register = self._get_pre_register_by_id(pre_register_id)
            message_response = self._send_drawee_login_whatsapp(pre_register)

            return Response(message_response, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def _send_drawee_login_whatsapp(self, pre_register):
        phone = pre_register.phone
        username = pre_register.cpf
        password = username[:5]
        twilio_service = TwilioService()
        try:
            return twilio_service.send_whatsapp_drawee_login(
                to=phone,
                username=username,
                password=password
            )
        except Exception as e:
            raise serializers.ValidationError(
                {"message_error": f"Failed to send whatsapp message: {str(e)}"})

    def _get_pre_register_by_id(self, pre_register_id):
        try:
            return PreRegister.objects.get(id=pre_register_id)
        except PreRegister.DoesNotExist:
            raise serializers.ValidationError("PreRegister not found.")


class RegisterCallerIdView(ApiBaseView):
    permission_classes = (IsAuthenticated, IsAdmin)

    @swagger_auto_schema(**REGISTER_CALLER_ID_DOC)
    def post(self, request):

        twilio_service = TwilioService()
        phone_number = self._get_request_data(request, 'phone_number')
        friendly_name = self._get_request_data(request, 'friendly_name')

        try:
            validation_request = twilio_service.validation_phone_number(
                phone_number=phone_number,
                friendly_name=friendly_name
            )

            return Response(validation_request, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class SendEmailView(ApiBaseView):
    permission_classes = (IsAuthenticated, IsAdmin | IsAssignor)

    @swagger_auto_schema(**SEND_EMAIL_DOC)
    def post(self, request):
        sendgrid_service = SendGridService()
        try:
            from_email = self._get_request_data(request, 'from_email')
            to_email = self._get_request_data(request, 'to_email')
            subject = self._get_request_data(request, 'subject')
            html_content = self._get_request_data(request, 'html_content')

            if not all([from_email, to_email, subject, html_content]):
                return Response({'error': 'Missing parameters'}, status=status.HTTP_400_BAD_REQUEST)

            sendgrid_service.send_email(
                from_email, to_email, subject, html_content)
            return Response({'message': 'Email sent successfully'}, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class ResendEmailDraweeLoginView(ApiBaseView):
    permission_classes = (IsAuthenticated, IsAdmin | IsAssignor)

    @swagger_auto_schema(**RESEND_WHATSAPP_DRAWEE_LOGIN_DOC)
    def post(self, request):

        try:
            pre_register_id = self._get_request_data(
                request, 'pre_register_id')

            pre_register = self._get_pre_register_by_id(pre_register_id)
            message_response = self._send_drawee_login_email(pre_register)

            return Response(message_response, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def _send_drawee_login_email(self, pre_register):

        message_service = MessageService(self.request)
        try:
            return message_service.send_credentials_email_to_user(
                username=pre_register.cpf,
                email=pre_register.email,
                subject='Reenvio das suas credenciais de acesso'
            )
        except Exception as e:
            raise serializers.ValidationError(
                {"message_error": f"Failed to send credentials email message: {str(e)}"})

    def _get_pre_register_by_id(self, pre_register_id):
        try:
            return PreRegister.objects.get(id=pre_register_id)
        except PreRegister.DoesNotExist:
            raise serializers.ValidationError("PreRegister not found.")
