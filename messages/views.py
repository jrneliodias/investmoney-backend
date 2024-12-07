from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .twilio_service import TwilioService
from authentication.permissions import IsAdmin, IsAssignor
from rest_framework.permissions import IsAuthenticated


class SendSmsMessageView(APIView):
    permission_classes = (IsAuthenticated, IsAdmin | IsAssignor)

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
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        try:
            twilio_service = TwilioService()
            message_response = twilio_service.send_sms_message(
                body=body,
                from_=from_,
                to=to
            )

            return Response(message_response, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def _get_request_data(self, request, param, required=True, default=None):
        _params = request.data.get(param, default)
        if not _params and required:
            raise ValueError(f'"{param}" is required')
        return _params


class SendWhatsappVerificationCodeMessageView(APIView):
    permission_classes = (IsAuthenticated, IsAdmin | IsAssignor)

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
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        try:

            message_response = twilio_service.send_whatsapp_verification_code_message(
                verification_code=verification_code,
                to=to,
                from_=from_
            )

            return Response(message_response, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def _get_request_data(self, request, param, required=True, default=None):
        _params = request.data.get(param, default)
        if not _params and required:
            raise ValueError(f'"{param}" is required')
        return _params


class SendWhatsappDraweeLoginView(APIView):
    permission_classes = (IsAuthenticated, IsAdmin | IsAssignor)

    def post(self, request):
        twilio_service = TwilioService()
        try:
            to = self._get_request_data(request, 'to')
            username = self._get_request_data(request, 'username')
            password = self._get_request_data(request, 'password')
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        try:

            message_response = twilio_service.send_whatsapp_drawee_login(
                to=to,
                username=username,
                password=password
            )

            return Response(message_response, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def _get_request_data(self, request, param, required=True, default=None):
        _params = request.data.get(param, default)
        if not _params and required:
            raise ValueError(f'"{param}" is required')
        return _params


class RegisterCallerIdView(APIView):
    permission_classes = (IsAuthenticated, IsAdmin)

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

    def _get_request_data(self, request, param, required=True, default=None):
        _params = request.data.get(param, default)
        if not _params and required:
            raise ValueError(f'"{param}" is required')
        return _params
