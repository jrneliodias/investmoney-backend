from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from authentication.permissions import IsAdmin, IsAssignor
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from ..services.cobexpress_service import CobexpressService


class GenerateCobexpressTokenView(APIView):
    permission_classes = (IsAuthenticated, IsAdmin | IsAssignor)

    @swagger_auto_schema(
        operation_description="Generate JWT token for Cobexpress integration",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['account_access_key', 'general_access_key'],
            properties={
                'account_access_key': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="Account access key provided during homologation"
                ),
                'general_access_key': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description="General access key provided during homologation"
                )
            }
        ),
        responses={
            200: openapi.Response(
                description="Token generated successfully",
                examples={
                    "application/json": {
                        "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
                    }
                }
            ),
            400: "Bad Request"
        }
    )
    def post(self, request):
        try:
            account_key = request.data.get('account_access_key')
            general_key = request.data.get('general_access_key')

            if not account_key or not general_key:
                return Response(
                    {'detail': 'Both account_access_key and general_access_key are required'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            cobexpress_service = CobexpressService()
            token = cobexpress_service.generate_token(account_key, general_key)

            return Response({'token': token}, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
