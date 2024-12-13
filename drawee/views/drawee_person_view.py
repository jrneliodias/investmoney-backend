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


class PersonCreateListView(generics.ListCreateAPIView):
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

    pagination_class = CustomPagination

    def get_serializer_class(self):
        return PersonSerializer

    def perform_create(self, serializer):
        person_data = serializer.save()
        self._send_verification_code_sms_to_drawee_person_phone(person_data)

    def _send_verification_code_sms_to_drawee_person_phone(self, person):
        phone_confirmation_code = person.phone_confirmation_code
        drawee_phone = person.phone
        twilio_service = TwilioService()
        message_body = f"INVEST MONEY APP: Seu código de confirmação é {phone_confirmation_code}"
        try:
            twilio_service.send_sms_message(
                body=message_body,
                to=drawee_phone
            )
        except Exception as e:
            person.delete()
            raise serializers.ValidationError(
                {"sms_error": f"Failed to send SMS: {str(e)}"})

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
