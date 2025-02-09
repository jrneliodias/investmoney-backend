from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from authentication.permissions import IsAdmin, IsAssignor, IsDrawee
from drawee.models import Drawee
from assignor.models import Assignor
from billing.serializers import CobexpressChargeSerializer
from billing.services import CobexpressService
from drf_yasg.utils import swagger_auto_schema
from billing.schemas.charge_schema import create_charge_schema
from django.core.exceptions import ValidationError
import json
from rest_framework import serializers


class CreateChargeView(APIView):
    permission_classes = (IsAuthenticated, IsAdmin | IsAssignor | IsDrawee)

    @swagger_auto_schema(**create_charge_schema)
    def post(self, request):
        try:
            # Validate request data
            drawee_id = self.validate_request_data(request)

            # Get assignor and drawee based on user group
            assignor, drawee = self.get_assignor_and_drawee(request, drawee_id)

            # Create charge
            cobexpress_service = CobexpressService()
            charge = cobexpress_service.create_charge(
                request.data,
                assignor=assignor,
                drawee=drawee
            )

            serializer = CobexpressChargeSerializer(charge)
            return Response(serializer.data, status=status.HTTP_200_OK)

        except Assignor.DoesNotExist:
            return Response(
                {'detail': 'Assignor not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Drawee.DoesNotExist:
            return Response(
                {'detail': 'Drawee not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except serializers.ValidationError as e:
            # Handle dictionary errors
            if hasattr(e, 'detail'):
                return Response(
                    {'detail': e.detail},
                    status=status.HTTP_400_BAD_REQUEST
                )
            # Handle string errors
            return Response(
                {'detail': e},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response(
                {'detail': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

    def get_assignor_and_drawee(self, request, drawee_id=None):
        """Get assignor and drawee based on user group"""
        user = request.user
        assignor = None
        drawee = None

        if user.groups.filter(name='admin').exists():
            assignor_id = request.data.get('assignor_id')
            if not assignor_id:
                raise ValidationError(
                    'Assignor ID is required for admin users')
            assignor = Assignor.objects.get(id=assignor_id)
            drawee = Drawee.objects.get(id=drawee_id)

        elif user.groups.filter(name='assignor').exists():
            assignor = Assignor.objects.get(user=user)
            drawee = Drawee.objects.get(id=drawee_id)

        elif user.groups.filter(name='drawee').exists():
            drawee = Drawee.objects.get(user=user)
            if drawee.id != drawee_id:
                raise ValidationError(
                    'You can only create charges for yourself')
            assignor = request.data.get('assignor_id')
            if not assignor:
                raise ValidationError(
                    'Assignor ID is required for drawee users')
            assignor = Assignor.objects.get(id=assignor)

        return assignor, drawee

    def validate_request_data(self, request):
        """Validate required data in request"""
        drawee_id = request.data.get('drawee_id')
        if not drawee_id:
            raise ValidationError('Drawee ID is required')
        return drawee_id
