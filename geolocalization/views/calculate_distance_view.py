from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status
from assignor.models import Assignor
from django.shortcuts import get_object_or_404
from geolocalization.models import Geolocalization, DraweeAssignorDistance
from authentication.permissions import IsAdmin, IsAssignor, IsDrawee
from geolocalization.serializers.drawee_assignor_distance_serializer import DraweeAssignorDistanceSerializer
from rest_framework.exceptions import ValidationError
from django.db import IntegrityError
from drawee.models import PreRegister
from geolocalization.services.geolocalization_service import GeolocationService

class CalculateDistanceView(APIView):
    permission_classes = (
        permissions.IsAuthenticated,
        (IsAdmin | IsAssignor | IsDrawee))

    def post(self, request, *args, **kwargs):
        try:
            user_lat = float(request.data.get('latitude'))
            user_lon = float(request.data.get('longitude'))

            user = request.user

            pre_register = PreRegister.objects.filter(cpf=user.username).first()
            assignor = get_object_or_404(Assignor, pre_register=pre_register)

            geolocalization = get_object_or_404(Geolocalization, assignor=assignor)
            assignor_lat = float(geolocalization.latitude)
            assignor_lon = float(geolocalization.longitude)

            geo_service = GeolocationService()
            distance = geo_service.calculate_distance(user_lat, user_lon, assignor_lat, assignor_lon)

            drawee_assignor_distance = DraweeAssignorDistance.objects.create(
                pre_register=pre_register,
                assignor=assignor,
                assignor_latitude=geolocalization.latitude,
                assignor_longitude=geolocalization.longitude,
                drawee_latitude=user_lat,
                drawee_longitude=user_lon,
                distance=distance
            )

            serializer = DraweeAssignorDistanceSerializer(drawee_assignor_distance)

            response_data = {
                **serializer.data,
                'distance_approved': drawee_assignor_distance.distance <= 25
            }

            return Response(response_data, status=status.HTTP_201_CREATED)
        except ValidationError as e:
            return Response({'detail': e.detail}, status=e.status_code)
        except IntegrityError as e:
            return Response(
                {"detail": f"Drawee with user '{pre_register.user}' already exists."},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
