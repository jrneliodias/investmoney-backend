from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from authentication.permissions import IsAdmin
from drf_yasg.utils import swagger_auto_schema
from decimal import Decimal


from billing.services.charge_creation_service import ChargeCreationService
from billing.services.downpayment_creation_service import DownPaymentCreationService
from billing.services.user_service import UserService
from billing.serializers import CobexpressChargeSerializer
from django.core.exceptions import ValidationError


class CreateInstallmentChargeView(APIView):
    permission_classes = (IsAuthenticated, IsAdmin)

    @swagger_auto_schema(
        request_body=CobexpressChargeSerializer,
        responses={
            200: CobexpressChargeSerializer(many=True),
            400: "Bad Request",
            404: "Not Found"
        }
    )
    def post(self, request):
        user_service = UserService()
        charge_creation_service = ChargeCreationService()
        downpayment_creation_service = DownPaymentCreationService()

        try:
            # Get assignor and drawee

            assignor, drawee, contract = user_service.get_assignor_and_drawee(
                request.user,
                request.data
            )

            if Decimal(self._get_valor_entrada(request)) > 0:
                downpayment_creation_service.create_downpayment(
                    request.data,
                    assignor,
                    drawee,
                    contract
                )

            # Create installment charges
            charges = charge_creation_service.create_installment_charges(
                request.data,
                assignor,
                drawee,
                contract
            )

            # Serialize and return response
            serializer = CobexpressChargeSerializer(charges, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

        except ValidationError as e:
            if hasattr(e, 'detail'):
                return Response(
                    {'detail': e.detail},
                    status=status.HTTP_400_BAD_REQUEST
                )
            return Response(
                {'detail': {'error': e.message}},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response(
                {'detail': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        
    def _get_valor_entrada(self, request):
        return request.data.get('valor_entrada') or '0'

