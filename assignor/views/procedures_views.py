from rest_framework import generics, permissions, status
from assignor.models import Procedure, Assignor
from assignor.serializers.procedure_serializer import ProcedureSerializer, ProcedureDetailSerializer
from utils.pagination import CustomPagination
from drf_yasg.utils import swagger_auto_schema
from utils.inspector import LimitOffsetPaginatorInspectorClass
from django_filters.rest_framework import DjangoFilterBackend
from assignor.filters.procedure_filter import ProcedureFilter
from rest_framework.response import Response
from django.db import IntegrityError
from authentication.permissions import IsAdmin, IsAssignor
from rest_framework import serializers
from django.shortcuts import get_object_or_404


class ProcedureCreateListView(generics.ListCreateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        (IsAdmin | IsAssignor)
    )

    ordering_fields = ['created_at', 'updated_at']
    ordering = '-updated_at'

    def get_queryset(self):
        queryset = Procedure.objects.none()
        user = self.request.user
        if user.groups.filter(name='admin').exists() or user.is_superuser:
            queryset = Procedure.objects.all()
        if user.groups.filter(name='assignor').exists():
            queryset = Procedure.objects.filter(assignor__user=user)
        ordering = self.request.query_params.get('order', self.ordering)
        return queryset.order_by(ordering)

    pagination_class = CustomPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = ProcedureFilter

    def get_serializer_context(self):
        # Pass the request context to the serializer
        return {'request': self.request}

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return ProcedureDetailSerializer

        return ProcedureSerializer

    @swagger_auto_schema(pagination_class=CustomPagination, paginator_inspectors=[LimitOffsetPaginatorInspectorClass])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        assignor_id = self._get_assignor_id(request)
        request.data['assignor'] = assignor_id
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            try:
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            except IntegrityError as e:
                return Response(
                    {"error": f"Procedure with name '{request.data.get('name').strip()}' already exists."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            except Exception as e:
                return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def _get_assignor_id(self, request):
        assignor_id = request.data.get('assignor', None)
        if not assignor_id:
            if self._is_admin_user():
                raise serializers.ValidationError(
                    "Admin have to pass the assignor id."
                )
            if self._is_assignor_user():
                assignor_id = get_object_or_404(Assignor, user=request.user).id
        return assignor_id

    def _is_admin_user(self):
        return self.request.user.is_superuser or self.request.user.groups.filter(name='admin').exists()

    def _is_assignor_user(self):
        return self.request.user.groups.filter(name='assignor').exists()


class ProcedureUpdateView(generics.RetrieveUpdateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        (IsAdmin | IsAssignor)
    )
    queryset = Procedure.objects.all()
    lookup_field = 'id'

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='admin').exists() or user.is_superuser:
            return Procedure.objects.all()
        if user.groups.filter(name='assignor').exists():
            assignor = Assignor.objects.get(user=user)
            return Procedure.objects.filter(assignor=assignor)
        return Procedure.objects.none()

    def get_serializer_context(self):
        # Pass the request context to the serializer
        return {'request': self.request}

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return ProcedureDetailSerializer

        return ProcedureSerializer

    def update(self, request, *args, **kwargs):
        assignor_id = self._get_assignor_id(request)
        if assignor_id:
            request.data['assignor'] = assignor_id

        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        searializer = self.get_serializer(
            instance, data=request.data, partial=partial)

        if searializer.is_valid():
            try:
                searializer.save()
                return Response(searializer.data, status=status.HTTP_200_OK)
            except IntegrityError as e:
                return Response(
                    {"error": f"{e}"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            except Exception as e:
                return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(searializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def _get_assignor_id(self, request):
        assignor_id = request.data.get('assignor', None)
        if not assignor_id and self._is_assignor_user():
            assignor_id = get_object_or_404(Assignor, user=request.user).id
        return assignor_id

    def _is_admin_user(self):
        return self.request.user.is_superuser or self.request.user.groups.filter(name='admin').exists()

    def _is_assignor_user(self):
        return self.request.user.groups.filter(name='assignor').exists()
