from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .twilio_service import TwilioService
from authentication.permissions import IsAdmin, IsDrawee, IsAssignor
from rest_framework.permissions import IsAuthenticated


class SendSmsMessageView(APIView):
    permission_classes = (IsAuthenticated, IsAdmin | IsAssignor | IsDrawee)

    def post(self, request):
        try:
            to = self._get_request_data(request, 'to')
            body = self._get_request_data(request, 'body')
            from_ = self._get_request_data(request, 'from', required=False)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        try:
            twilio_service = TwilioService()
            message_response = twilio_service.send_sms_message(body, from_, to)

            return Response(message_response, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        twilio_service = TwilioService()

    def _get_request_data(self, request, param, required=True):
        _params = request.data.get(param)
        if not _params and required:
            raise ValueError(f'"{param}" is required')
        return _params
