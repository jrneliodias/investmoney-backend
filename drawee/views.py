from rest_framework import generics, permissions, status, serializers
from rest_framework.response import Response
from .models import Person, PreRegister
from drawee.serializers import PersonSerializer, PreRegisterSerializer
from .permissions import DraweePermission
from django.db import IntegrityError
from utils.constants.list_of_states import STATES
from utils.constants.document_types import DOCUMENT_TYPES
from utils.constants.issuing_institutions import ISSUING_INSTITUTIONS
from utils.constants.list_of_countries import COUNTRIES
from rest_framework.views import APIView
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from .schemas import constants_response_schema, example_constants_response
from utils.pagination import CustomPagination
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from utils.inspector import LimitOffsetPaginatorInspectorClass
from django.db.models import Count


class DraweeCreateListView(generics.ListCreateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        DraweePermission
    )
    queryset = Person.objects.all()
    serializer_class = PersonSerializer
    pagination_class = CustomPagination

    @swagger_auto_schema(pagination_class=CustomPagination, paginator_inspectors=[LimitOffsetPaginatorInspectorClass])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def perform_create(self, serializer):
        try:
            serializer.save()
        except IntegrityError as e:
            # Catch the duplicate key IntegrityError
            if 'duplicate key value violates unique constraint' in str(e):
                # Raise a custom response with a meaningful error message
                raise serializers.ValidationError(
                    {'error': 'A person with this identification already exists.'})
            # Handle any other IntegrityError
            raise serializers.ValidationError(
                {'error': 'An integrity error occurred. Please check your data.'})


class DraweeUpdateView(generics.RetrieveUpdateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        DraweePermission
    )
    queryset = Person.objects.all()
    serializer_class = PersonSerializer
    lookup_field = 'id'

    def perform_update(self, serializer):
        try:
            serializer.save()
        except IntegrityError as e:
            if 'duplicate key value violates unique constraint' in str(e):
                raise serializers.ValidationError(
                    {'error': 'A person with this identification already exists.'})
            raise serializers.ValidationError(
                {'error': 'An integrity error occurred. Please check your data.'})


class ConstantsListView(APIView):
    """
    API view to return all constants (STATES, DOCUMENT_TYPES, ISSUING_INSTITUTIONS, COUNTRIES)
    as a list of objects with label and value.
    """

    @swagger_auto_schema(
        responses={200: openapi.Response(
            description="A list of constants including states, document types, issuing institutions, and countries.",
            schema=constants_response_schema,
            examples={
                'application/json': example_constants_response
            }
        )}
    )
    def get(self, request, *args, **kwargs):
        constants_data = {
            'states': self.format_constant(STATES),
            'document_types': self.format_constant(DOCUMENT_TYPES),
            'issuing_institutions': self.format_constant(ISSUING_INSTITUTIONS),
            'countries': self.format_constant(COUNTRIES),
        }

        return Response(constants_data, status=status.HTTP_200_OK)

    def format_constant(self, constant):
        """
        Helper method to format each constant as an object with label and value.
        """

        return [{'label': label, 'value': value} for label, value in constant]


class PreRegisterView(generics.ListCreateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        DraweePermission
    )
    queryset = PreRegister.objects.all()
    serializer_class = PreRegisterSerializer
    pagination_class = CustomPagination

    @swagger_auto_schema(pagination_class=CustomPagination, paginator_inspectors=[LimitOffsetPaginatorInspectorClass])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class PreRegisterUpdateView(generics.RetrieveUpdateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        DraweePermission
    )
    queryset = PreRegister.objects.all()
    serializer_class = PreRegisterSerializer
    lookup_field = 'id'


class PreRegisterStatusSummaryView(APIView):
    """
    API view to return the status summary of pre-register.
    """
    @swagger_auto_schema(
        responses={200: openapi.Response(
            description="The status summary of pre-register.",
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    'pending': openapi.Schema(type=openapi.TYPE_INTEGER),
                    'registred': openapi.Schema(type=openapi.TYPE_INTEGER),
                    'rejected': openapi.Schema(type=openapi.TYPE_INTEGER),
                }
            ),
            examples={
                'application/json': {
                    'pending': 1,
                    'registred': 1,
                    'rejected': 1,
                    'total': 3
                }
            }
        )}
    )
    def get(self, request, *args, **kwargs):

        all_statuses = ['pending', 'registred', 'rejected']

        pre_register_count = PreRegister.objects.count()

        pre_register_summary = PreRegister.objects.values(
            'status').annotate(count=Count('status'))

        status_summary = {status: 0 for status in all_statuses}

        for item in pre_register_summary:
            status_summary[item['status']] = item['count']

        status_summary['total'] = pre_register_count

        return Response(status_summary, status=status.HTTP_200_OK)
