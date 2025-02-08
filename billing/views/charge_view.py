from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from authentication.permissions import IsAdmin, IsAssignor
from drawee.models import Drawee
from billing.serializers import CobexpressChargeSerializer
from billing.services import CobexpressService


class CreateChargeView(APIView):
    permission_classes = (IsAuthenticated, IsAdmin | IsAssignor)

    def post(self, request):
        try:
            assignor = request.user.assignor
            drawee_id = request.data.get('drawee_id')
            drawee = Drawee.objects.get(id=drawee_id)

            cobexpress_service = CobexpressService()
            charge = cobexpress_service.create_charge(
                request.data,
                assignor=assignor,
                drawee=drawee
            )

            serializer = CobexpressChargeSerializer(charge)
            return Response(serializer.data, status=status.HTTP_200_OK)

        except Drawee.DoesNotExist:
            return Response(
                {'detail': 'Drawee not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {'detail': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
