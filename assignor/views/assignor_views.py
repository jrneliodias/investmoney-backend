from rest_framework import generics, permissions
from assignor.models import Assignor
from assignor.serializers import AssignorSerializer
from utils.pagination import CustomPagination
from drf_yasg.utils import swagger_auto_schema

from utils.inspector import LimitOffsetPaginatorInspectorClass
from authentication.permissions import IsAdminOrAssignorOrDrawee


class AssignorCreateListView(generics.ListCreateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        IsAdminOrAssignorOrDrawee
    )
    queryset = Assignor.objects.all()
    serializer_class = AssignorSerializer
    pagination_class = CustomPagination

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='assignor').exists():
            return Assignor.objects.filter(user=user)
        return super().get_queryset()

    @swagger_auto_schema(pagination_class=CustomPagination, paginator_inspectors=[LimitOffsetPaginatorInspectorClass])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class AssignorUpdateView(generics.RetrieveUpdateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        IsAdminOrAssignorOrDrawee
    )
    queryset = Assignor.objects.all()
    serializer_class = AssignorSerializer
    lookup_field = 'id'

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='assignor').exists():
            return Assignor.objects.filter(user=user)
        return super().get_queryset()
