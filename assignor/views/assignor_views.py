from rest_framework import generics, permissions, status
from rest_framework.response import Response
from assignor.models import Assignor
from utils.pagination import CustomPagination
from drf_yasg.utils import swagger_auto_schema
from assignor.serializers.assignor_serializer import AssignorSerializer, AssignorDetailSerializer
from utils.inspector import LimitOffsetPaginatorInspectorClass
from authentication.permissions import IsAdmin, IsAssignor
from django_filters.rest_framework import DjangoFilterBackend
from assignor.filters.assignor_filter import AssignorFilter
from django.contrib.auth.models import User, Group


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

    def perform_create(self, serializer):
        user_id = self.request.data.get('user')

        if user_id:
            try:
                user = User.objects.get(id=user_id)
            except User.DoesNotExist:
                return Response({"detail": "User not found."}, status=status.HTTP_404_NOT_FOUND)
        else:
            cnpj = self.request.data.get('cnpj')
            user = User.objects.create_user(
                username=cnpj,
                email=self.request.data.get('email'),
                first_name=self.request.data.get('fantasy_name'),
                password=cnpj[0:5]
            )
            assignor_group = Group.objects.get(name='assignor')
            user.groups.add(assignor_group)
        serializer.save(user=user)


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
        if user.groups.filter(name='admin').exists():
            return Assignor.objects.all()
        if user.groups.filter(name='assignor').exists():
            return Assignor.objects.filter(user=user)
        return Assignor.objects.none()
