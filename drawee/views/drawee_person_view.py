from rest_framework import generics, permissions, serializers
from drawee.models import Person
from drawee.serializers import PersonSerializer
from drf_yasg.utils import swagger_auto_schema
from drf_yasg.utils import swagger_auto_schema
from utils.pagination import CustomPagination
from utils.inspector import LimitOffsetPaginatorInspectorClass
from authentication.permissions import IsAdmin, IsAssignor, IsDrawee
from messages.twilio_service import TwilioService
from django.shortcuts import get_object_or_404
from drawee.models import PersonalDocument
import re
from django.conf import settings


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
        person_data = serializer.save()
        self._send_verification_code_sms_to_drawee_person_phone(person_data)

    def _send_verification_code_sms_to_drawee_person_phone(self, person):
        phone_confirmation_code = person.phone_confirmation_code
        drawee_phone = person.phone
        twilio_service = TwilioService()

        message_body = self._create_sms_body(
            phone_confirmation_code, person_id=person.id)
        try:
            twilio_service.send_sms_message(
                body=message_body,
                to=drawee_phone
            )
        except Exception as e:
            person.delete()
            raise serializers.ValidationError(
                {"sms_error": f"Failed to send SMS: {str(e)}"})

    def _is_mobile(self):
        user_agent = self.request.META.get('HTTP_USER_AGENT', '')
        print(user_agent)
        mobile_regex = re.compile(
            r'android|webos|iphone|ipad|ipod|blackberry|iemobile|opera mini|opera mobi|opera mobile',
            re.IGNORECASE
        )
        return bool(mobile_regex.search(user_agent))

    def _create_sms_body(self, phone_confirmation_code, person_id):
        if self._is_mobile():
            return f"INVEST MONEY APP: Seu código de confirmação é {phone_confirmation_code}"

        frontend_prod_url = settings.FRONTEND_PROD_URL

        confirmation_url = f"{frontend_prod_url}/drawee/person/{person_id}/confirmation-code"

        return f"INVEST MONEY APP: Seu código de confirmação é {phone_confirmation_code}. Acesse {confirmation_url} para confirmar seu código."

    @swagger_auto_schema(pagination_class=CustomPagination, paginator_inspectors=[LimitOffsetPaginatorInspectorClass])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class PersonUpdateView(generics.RetrieveUpdateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        (IsAdmin | IsAssignor | IsDrawee)
    )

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

    lookup_field = 'id'


class PersonByIdentificationNumberView(generics.RetrieveAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        (IsAdmin | IsAssignor | IsDrawee)
    )

    serializer_class = PersonSerializer

    def get_object(self):
        identification_number = self.kwargs.get('identification_number')
        print("identification_number")
        print(identification_number)

        personal_document = get_object_or_404(
            PersonalDocument.objects.select_related(
                'user__address').prefetch_related('user__personal_documents'),
            identification_number=identification_number
        )

        # Return the associated Person instance
        return personal_document.user
