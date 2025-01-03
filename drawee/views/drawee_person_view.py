from django.forms import ValidationError
from rest_framework import generics, permissions
from drawee.models import Person, PersonalDocument
from drawee.serializers import PersonSerializer
from drf_yasg.utils import swagger_auto_schema
from messages.services.message_service import MessageService
from utils.pagination import CustomPagination
from utils.inspector import LimitOffsetPaginatorInspectorClass
from authentication.permissions import IsAdmin, IsAssignor, IsDrawee
from django.shortcuts import get_object_or_404
from rest_framework import serializers


class PersonCreateListView(generics.ListCreateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        (IsAdmin | IsAssignor | IsDrawee)
    )
    ordering_fields = ['created_at', 'updated_at']
    ordering = '-updated_at'
    pagination_class = CustomPagination

    def get_queryset(self):
        queryset = Person.objects.none()
        user = self.request.user

        if user.groups.filter(name='admin').exists() or user.is_superuser:
            queryset = Person.objects.all()

        if user.groups.filter(name='assignor').exists():
            queryset = Person.objects.filter(drawee__assignor__user=user)

        if user.groups.filter(name='drawee').exists():
            queryset = Person.objects.filter(drawee__user=user)

        ordering = self.request.query_params.get('order', self.ordering)

        return queryset.order_by(ordering)

    def get_serializer_class(self):
        return PersonSerializer

    def perform_create(self, serializer):
        message_service = MessageService(self.request)
        person_data = serializer.save()
        try:
            message_service.send_verification_code_sms_to_drawee_person_phone(
                person_data
            )
        except ValidationError as e:
            person_data.delete()
            raise e

    @swagger_auto_schema(pagination_class=CustomPagination, paginator_inspectors=[LimitOffsetPaginatorInspectorClass])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class PersonUpdateView(generics.RetrieveUpdateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        (IsAdmin | IsAssignor | IsDrawee)
    )
    lookup_field = 'id'

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='admin').exists() or user.is_superuser:
            return Person.objects.all()
        if user.groups.filter(name='assignor').exists():
            return Person.objects.filter(drawee__assignor__user=user)

        if user.groups.filter(name='drawee').exists():
            return Person.objects.filter(drawee__user=user)

        return Person.objects.none()

    def get_serializer_class(self):
        return PersonSerializer


class PersonByIdentificationNumberView(generics.RetrieveAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        (IsAdmin | IsAssignor | IsDrawee)
    )

    serializer_class = PersonSerializer

    def get_object(self):
        identification_number = self.kwargs.get('identification_number')

        personal_document = get_object_or_404(
            PersonalDocument.objects.select_related(
                'user__address').prefetch_related('user__personal_documents'),
            identification_number=identification_number
        )

        # Return the associated Person instance
        return personal_document.user
