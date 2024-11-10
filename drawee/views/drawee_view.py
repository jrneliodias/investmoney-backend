from rest_framework import generics, permissions, serializers, filters
from drawee.models import Person
from drawee.serializers.person_serializer import PersonSerializer
from drawee.permissions import DraweePermission
from django.db import IntegrityError
from drf_yasg.utils import swagger_auto_schema
from utils.pagination import CustomPagination
from drf_yasg.utils import swagger_auto_schema
from utils.inspector import LimitOffsetPaginatorInspectorClass
from django_filters.rest_framework import DjangoFilterBackend
from drawee.filters.drawee_filter import DraweeFilter
from django.db.models import Q


class DraweeCreateListView(generics.ListCreateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        DraweePermission
    )
    queryset = Person.objects.all()
    serializer_class = PersonSerializer
    pagination_class = CustomPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_class = DraweeFilter
    search_fields = ['name', 'personal_documents__identification_number']

    def get_queryset(self):
        queryset = super().get_queryset()
        q = self.request.query_params.get('q', None)
        if q:
            queryset = queryset.filter(
                Q(full_name__icontains=q) |
                Q(personal_documents__identification_number__icontains=q)
            ).distinct()  # Use distinct to prevent duplicates
        return queryset

    @swagger_auto_schema(pagination_class=CustomPagination, paginator_inspectors=[LimitOffsetPaginatorInspectorClass])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def perform_create(self, serializer):
        try:
            serializer.save()
        except IntegrityError as e:
            # Catch the duplicate key IntegrityError
            error_message = str(e)
            if 'duplicate key value violates unique constraint' in error_message:

                detail = (
                    error_message
                    .split('\nDETAIL: ')[-1]
                    if '\n' in error_message
                    else error_message
                )
                # Raise a custom response with a meaningful error message
                raise serializers.ValidationError(
                    {'error': detail})


class DraweeUpdateView(generics.RetrieveUpdateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        DraweePermission
    )
    queryset = Person.objects.all()
    serializer_class = PersonSerializer
    lookup_field = 'id'

    def update(self, request, *args, **kwargs):
        try:
            return super().update(request, *args, **kwargs)
        except IntegrityError as e:
            # Catch the duplicate key IntegrityError
            error_message = str(e)
            if 'duplicate key value violates unique constraint' in error_message:

                detail = (
                    error_message
                    .split('\nDETAIL: ')[-1]
                    if '\n' in error_message
                    else error_message
                )
                # Raise a custom response with a meaningful error message
                raise serializers.ValidationError(
                    {'error': detail})
            # Handle any other IntegrityError
            raise serializers.ValidationError(
                {'error': 'An integrity error occurred. Please check your data.'})
