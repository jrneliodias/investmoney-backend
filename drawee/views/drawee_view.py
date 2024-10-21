from rest_framework import generics, permissions, serializers, filters
from drawee.models import Person
from drawee.serializers import PersonSerializer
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
