from rest_framework import generics, permissions, status
from rest_framework.response import Response
from drawee.models import PreRegister
from assignor.models import Assignor
from drawee.serializers.pre_register_serializer import PreRegisterDetailsSerializer, PreRegisterWriteSerializer
from rest_framework.views import APIView
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from django.db.models import Count
from messages.services import message_service
from utils.pagination import CustomPagination
from utils.inspector import LimitOffsetPaginatorInspectorClass
from django_filters.rest_framework import DjangoFilterBackend
from drawee.filters.pre_register_filter import PreRegisterFilter
from authentication.permissions import IsAdmin, IsAssignor, IsDrawee
from django.contrib.auth.models import User, Group
from authentication.serializers import UserSerializer
from assignor.models import Assignor
from django.shortcuts import get_object_or_404
from rest_framework import serializers
from messages.services.message_service import MessageService


class PreRegisterView(generics.ListCreateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        (IsAdmin | IsAssignor | IsDrawee)
    )
    queryset = PreRegister.objects.all()
    ordering_fields = ['created_at', 'updated_at']
    ordering = '-updated_at'

    def get_queryset(self):
        queryset = PreRegister.objects.none()
        user = self.request.user

        if user.groups.filter(name='admin').exists() or user.is_superuser:
            queryset = PreRegister.objects.all()
        if user.groups.filter(name='assignor').exists():
            queryset = PreRegister.objects.filter(assignor__user=user)
        if user.groups.filter(name='drawee').exists():
            queryset = PreRegister.objects.filter(cpf=user.username)
        ordering = self.request.query_params.get('order', self.ordering)
        return queryset.order_by(ordering)

    pagination_class = CustomPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = PreRegisterFilter

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return PreRegisterDetailsSerializer

        return PreRegisterWriteSerializer

    @swagger_auto_schema(pagination_class=CustomPagination, paginator_inspectors=[LimitOffsetPaginatorInspectorClass])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def post(self, request):
        try:
            assignor_id = self._get_assignor_id(request)
            if not assignor_id:
                return Response({"detail": "Assignor id is required."}, status=status.HTTP_400_BAD_REQUEST)

            request.data['assignor'] = assignor_id
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            self.perform_create(serializer)
            user = self._create_user(request)

            response_data = self.prepare_response_data(serializer, user)
            user_phone = response_data.get('phone')

            message_response = self._send_drawee_login_to_user(
                user, user_phone)

            headers = self.get_success_headers(serializer.data)

            # return the user in the response
            serializer.data['user'] = user
            return Response(response_data, status=status.HTTP_201_CREATED, headers=headers)

        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        except serializers.ValidationError as e:
            return Response({"detail": e.detail}, status=status.HTTP_400_BAD_REQUEST)

    def prepare_response_data(self, serializer, user):
        user_data = UserSerializer(user).data
        response_data = serializer.data
        response_data['user'] = user_data
        return response_data

    def _get_assignor_id(self, request):
        if (self._is_assinor_user()):
            return get_object_or_404(Assignor, user=request.user).id

        return request.data.get('assignor', None)

    def _is_assinor_user(self):
        return self.request.user.groups.filter(name='assignor').exists()

    def _create_user(self, request):

        cpf = request.data.get('cpf', None)
        try:
            user = User.objects.get(username=cpf)
        except User.DoesNotExist:
            # Create a new user if no match is found
            user = User.objects.create_user(
                username=cpf,
                password=cpf[:5],
                first_name=request.data.get('name', None),
                email=request.data.get('email', None)
            )
            drawee_group = Group.objects.get(name='drawee')
            user.groups.add(drawee_group)

        return user

    def _send_drawee_login_to_user(self, user, user_phone):
        message_service = MessageService(self.request)

        message_response = message_service.send_credentials_to_user(
            user, user_phone)
        return message_response


class PreRegisterUpdateView(generics.RetrieveUpdateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        (IsAdmin | IsAssignor | IsDrawee)
    )
    queryset = PreRegister.objects.all()

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='admin').exists() or user.is_superuser:
            return PreRegister.objects.all()
        if user.groups.filter(name='assignor').exists():
            assignor = Assignor.objects.get(user=user)
            return PreRegister.objects.filter(assignor=assignor)
        if user.groups.filter(name='drawee').exists():
            return PreRegister.objects.filter(cpf=user.username)
        return PreRegister.objects.none()

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return PreRegisterDetailsSerializer

        return PreRegisterWriteSerializer

    lookup_field = 'id'


class PreRegisterStatusSummaryView(APIView):
    """
    API view to return the status summary of pre-register.
    """
    permission_classes = (
        permissions.IsAuthenticated,
        (IsAdmin | IsAssignor)
    )

    @swagger_auto_schema(
        responses={200: openapi.Response(
            description="The status summary of pre-register.",
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    'pending': openapi.Schema(type=openapi.TYPE_INTEGER),
                    'registered': openapi.Schema(type=openapi.TYPE_INTEGER),
                    'rejected': openapi.Schema(type=openapi.TYPE_INTEGER),
                }
            ),
            examples={
                'application/json': {
                    'pending': 1,
                    'registered': 1,
                    'rejected': 1,
                    'total': 3
                }
            }
        )}
    )
    def get(self, request, *args, **kwargs):
        user = request.user

        if user.is_superuser or user.groups.filter(name='admin').exists():
            pre_register_queryset = PreRegister.objects.all()

        elif user.groups.filter(name='assignor').exists():
            try:
                assignor = Assignor.objects.get(user=user)
                pre_register_queryset = PreRegister.objects.filter(
                    assignor=assignor)
            except Assignor.DoesNotExist:
                return Response({"detail": "Assignor not found for the current user."}, status=status.HTTP_404_NOT_FOUND)

        else:
            return Response({"detail": "You do not have permission to access this resource."}, status=status.HTTP_403_FORBIDDEN)

        all_statuses = ['pending', 'registered', 'rejected']

        pre_register_count = pre_register_queryset.count()

        pre_register_summary = pre_register_queryset.values(
            'status').annotate(count=Count('status'))

        status_summary = {status: 0 for status in all_statuses}

        for item in pre_register_summary:
            status_summary[item['status']] = item['count']

        status_summary['total'] = pre_register_count

        return Response(status_summary, status=status.HTTP_200_OK)
