from rest_framework import generics, permissions
from assignor.models import Assignor
from utils.pagination import CustomPagination
from drf_yasg.utils import swagger_auto_schema
from assignor.serializers.assignor_serializer import AssignorSerializer
from utils.inspector import LimitOffsetPaginatorInspectorClass
from authentication.permissions import IsAdminOrAssignorOrDrawee, IsAdmin, IsAssignor
from django_filters.rest_framework import DjangoFilterBackend
from assignor.filters.assignor_filter import AssignorFilter


class AssignorCreateListView(generics.ListCreateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        IsAdmin | IsAssignor
    )
    queryset = Assignor.objects.all()
    serializer_class = AssignorSerializer
    pagination_class = CustomPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = AssignorFilter

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='admin').exists() or user.is_superuser:
            return Assignor.objects.all()
        if user.groups.filter(name='assignor').exists():
            return Assignor.objects.filter(user=user)
        return Assignor.objects.none()

    @swagger_auto_schema(pagination_class=CustomPagination, paginator_inspectors=[LimitOffsetPaginatorInspectorClass])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class AssignorUpdateView(generics.RetrieveUpdateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        IsAdmin | IsAssignor
    )
    queryset = Assignor.objects.all()
    serializer_class = AssignorSerializer
    lookup_field = 'id'

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='admin').exists():
            return Assignor.objects.all()
        if user.groups.filter(name='assignor').exists():
            return Assignor.objects.filter(user=user)
        return Assignor.objects.none()
