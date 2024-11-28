from rest_framework import generics, permissions, serializers, filters, status
from rest_framework.response import Response
from drawee.models import Person, Drawee
from assignor.models import Assignor
from drawee.serializers import DraweeSerializer, PersonSerializer, DraweeDetailSerializer
from drawee.permissions import DraweePermission
from django.db import IntegrityError, transaction
from drf_yasg.utils import swagger_auto_schema
from utils.pagination import CustomPagination
from drf_yasg.utils import swagger_auto_schema
from utils.inspector import LimitOffsetPaginatorInspectorClass
from django_filters.rest_framework import DjangoFilterBackend
from drawee.filters.drawee_filter import DraweeFilter
from authentication.permissions import IsAdmin, IsAssignor, IsDrawee
from django.contrib.auth.models import User, Group


class DraweeCreateListView(generics.ListCreateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        (IsAdmin | IsAssignor | IsDrawee)
    )
    queryset = Drawee.objects.all()
    pagination_class = CustomPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_class = DraweeFilter
    search_fields = ['person__name',
                     'person__personal_documents__identification_number']

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return DraweeDetailSerializer

        return DraweeSerializer

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='admin').exists() or user.is_superuser:
            return Drawee.objects.distinct()
        if user.groups.filter(name='assignor').exists():
            assignor = Assignor.objects.get(user=user)
            return Drawee.objects.filter(assignor=assignor).distinct()
        if user.groups.filter(name='drawee').exists():
            return Drawee.objects.filter(user=user).distinct()
        return Drawee.objects.none()

    @swagger_auto_schema(pagination_class=CustomPagination, paginator_inspectors=[LimitOffsetPaginatorInspectorClass])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @transaction.atomic
    def perform_create(self, serializer):
        try:
            user_id = self.request.data.get('user')

            if user_id:
                user = self._get_user_by_id(user_id)
                if not user:
                    return Response({"detail": "User not found."}, status=status.HTTP_404_NOT_FOUND)
                return serializer.save(user=user)

            person = self._get_person(self.request)
            user = self._create_user(self.request, person)
            return serializer.save(user=user)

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

    def _get_user_by_id(self, user_id):
        try:
            return User.objects.get(id=user_id)
        except User.DoesNotExist:
            return None

    def _get_person(self, request):
        person_id = request.data.get('person')
        if not person_id:
            return Response({"detail": "Person id is required."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            return Person.objects.get(id=person_id)
        except Person.DoesNotExist:
            return Response({"detail": "Person not found."}, status=status.HTTP_404_NOT_FOUND)

    def _create_user(self, request, person):
        personal_documents = person.personal_documents.all()

        cpf = next(
            (doc.identification_number for doc in personal_documents if doc.type_doc == 'CPF'), None)

        if not cpf:
            # Return error response if CPF is not provided
            return None

        if User.objects.filter(username=cpf).exists():
            return User.objects.get(username=cpf)
        user = User.objects.create_user(
            username=cpf,
            password=cpf[0:5],
            first_name=person.full_name,
            email=person.email
        )
        drawee_group = Group.objects.get(name='drawee')
        user.groups.add(drawee_group)

        return user


class DraweeUpdateView(generics.RetrieveUpdateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        (IsAdmin | IsAssignor | IsDrawee)
    )
    lookup_field = 'id'

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return DraweeDetailSerializer

        return DraweeSerializer

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='admin').exists() or user.is_superuser:
            return Drawee.objects.distinct()
        if user.groups.filter(name='assignor').exists():
            assignor = Assignor.objects.get(user=user)
            return Drawee.objects.filter(assignor=assignor).distinct()
        if user.groups.filter(name='drawee').exists():
            return Drawee.objects.filter(user=user).distinct()
        return Drawee.objects.none()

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
