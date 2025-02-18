from django.db import IntegrityError
from rest_framework import serializers
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from assignor.models import Assignor, AssignorBankData
from assignor.services.user_service import UserService
from utils.pagination import CustomPagination
from drf_yasg.utils import swagger_auto_schema
from assignor.serializers.assignor_serializer import AssignorDetailSerializer
from utils.inspector import LimitOffsetPaginatorInspectorClass
from authentication.permissions import IsAdmin, IsAssignor
from django_filters.rest_framework import DjangoFilterBackend
from assignor.filters.assignor_filter import AssignorFilter
from rest_framework.permissions import AllowAny
from django.db.models import Prefetch
import re
from rest_framework.exceptions import ValidationError
from geolocalization.services.geolocalization_service import GeolocationService
from geolocalization.models import Geolocalization

class AssignorCreateListView(generics.ListCreateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        IsAdmin | IsAssignor
    )
    pagination_class = CustomPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = AssignorFilter
    ordering_fields = ['created_at', 'updated_at']
    ordering = '-updated_at'

    def get_serializer_class(self):
        return AssignorDetailSerializer

    def get_queryset(self):
        queryset = Assignor.objects.none()
        user = self.request.user
        if user.groups.filter(name='admin').exists() or user.is_superuser:
            queryset = Assignor.objects.all()
        if user.groups.filter(name='assignor').exists():
            queryset = Assignor.objects.filter(user=user)
        
        ordering = self.request.query_params.get('order', self.ordering)
        return queryset.order_by(ordering, self.ordering)

    @swagger_auto_schema(pagination_class=CustomPagination, paginator_inspectors=[LimitOffsetPaginatorInspectorClass])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            user = UserService.get_or_create_user(request.data)
            
            address_data = request.data.get("address", {})
            geo_service = GeolocationService()
            location_result = geo_service.get_lat_long(address_data)

            if "error" in location_result:
                return Response({"error": location_result["error"]}, status=status.HTTP_400_BAD_REQUEST)
            
            assignor = self.perform_create(serializer, user)

            Geolocalization.objects.create(
                assignor=assignor,
                latitude=str(location_result["latitude"]),
                longitude=str(location_result["longitude"])
            )

            headers = self.get_success_headers(serializer.data)
            return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)
        except ValidationError as e:
            return Response(e.detail, status=e.status_code)

    def perform_create(self, serializer, user):
        return serializer.save(user=user)


class AssignorUpdateView(generics.RetrieveUpdateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        IsAdmin | IsAssignor
    )
    queryset = Assignor.objects.all()
    lookup_field = 'id'

    def get_serializer_class(self):

        return AssignorDetailSerializer

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='admin').exists() or user.is_superuser:
            return Assignor.objects.all()
        if user.groups.filter(name='assignor').exists():
            return Assignor.objects.filter(user=user)
        return Assignor.objects.none()


class PublicAssignorCreateView(generics.CreateAPIView):
    permission_classes = [AllowAny]
    serializer_class = AssignorDetailSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            user = UserService.get_or_create_user(request.data)

            address_data = request.data.get("address", {})
            geo_service = GeolocationService()
            location_result = geo_service.get_lat_long(address_data)

            if "error" in location_result:
                return Response({"error": location_result["error"]}, status=status.HTTP_400_BAD_REQUEST)
            
            assignor = self.perform_create(serializer, user)

            Geolocalization.objects.create(
                assignor=assignor,
                latitude=str(location_result["latitude"]),
                longitude=str(location_result["longitude"])
            )

            headers = self.get_success_headers(serializer.data)
            return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)
        except ValidationError as e:
            return Response(e.detail, status=e.status_code)

    def perform_create(self, serializer, user):
        return serializer.save(user=user)

    def post(self, request, *args, **kwargs):
        try:
            return self.create(request, *args, **kwargs)
        except ValidationError as e:
            return Response({'detail': e.detail}, status=e.status_code)
        except IntegrityError as e:
            return Response(
                {"detail": f"Cedente com usuário '{request.data.get('username').strip()}' já existe."},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
