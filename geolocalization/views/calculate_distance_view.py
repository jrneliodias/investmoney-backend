from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import permissions, status
from assignor.models import Assignor
from django.shortcuts import get_object_or_404
from geolocalization.models import Geolocalization, DraweeAssignorDistance
from math import radians, sin, cos, sqrt, atan2
from authentication.permissions import IsAdmin, IsAssignor, IsDrawee
from drawee.models import Drawee
from geolocalization.serializers.drawee_assignor_distance_serializer import DraweeAssignorDistanceSerializer
from rest_framework.exceptions import ValidationError
from django.db import IntegrityError

class CalculateDistanceView(APIView):
    permission_classes = (
        permissions.IsAuthenticated,
        (IsAdmin | IsAssignor | IsDrawee))

    def post(self, request, *args, **kwargs):
        try:
            user_lat = float(request.data.get('latitude'))
            user_lon = float(request.data.get('longitude'))

            user = request.user

            drawee = get_object_or_404(Drawee, user=user)
            assignor = get_object_or_404(Assignor, drawee=drawee)

            geolocalization = get_object_or_404(Geolocalization, assignor=assignor)
            assignor_lat = float(geolocalization.latitude)
            assignor_lon = float(geolocalization.longitude)

            distance = self.calculate_distance(user_lat, user_lon, assignor_lat, assignor_lon)

            drawee_assignor_distance = DraweeAssignorDistance.objects.create(
                drawee=user.drawee_profile,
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
                {"detail": f"Drawee with user '{drawee.user}' already exists."},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    

    def calculate_distance(self, lat1, lon1, lat2, lon2):
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])

        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = sin(dlat / 2)**2 + cos(lat1) * cos(lat2) * sin(dlon / 2)**2
        c = 2 * atan2(sqrt(a), sqrt(1 - a))

        radius = 6371.0
        distance = radius * c
        return round(distance, 2)
