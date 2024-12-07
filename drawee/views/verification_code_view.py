from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from drawee.serializers.verification_code_serializer import PhoneVerificationCodeSerializer
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema


class VerifyPhoneCodeView(APIView):
    """
    Endpoint to verify the phone confirmation code and update confirmation status.
    """
    @swagger_auto_schema(
        operation_description="Verify phone confirmation code and update the is_phone_confirmed status",
        request_body=PhoneVerificationCodeSerializer,
        responses={
            200: openapi.Response(
                description="Successful verification",
                examples={"application/json": {"is_phone_confirmed": True}},
            ),
            400: openapi.Response(
                description="Validation error",
                examples={
                    "application/json": {"is_phone_confirmed": False, "detail": {"phone": ["Invalid phone number or confirmation code."]}}},
            ),
        }
    )
    def post(self, request):
        serializer = PhoneVerificationCodeSerializer(data=request.data)
        if serializer.is_valid():
            person = serializer.save()
            return Response(
                {"is_phone_confirmed": person.is_phone_confirmed},
                status=status.HTTP_200_OK
            )
        return Response({"is_phone_confirmed": False, "detail": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
