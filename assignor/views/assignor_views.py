from django.shortcuts import render
from rest_framework import generics, permissions, status, serializers
from assignor.permissions import AssignorPermission
from assignor.models import Assignor
from assignor.serializers import AssignorSerializer
from utils.pagination import CustomPagination
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from utils.inspector import LimitOffsetPaginatorInspectorClass
# Create your views here.


class AssignorCreateListView(generics.ListCreateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        AssignorPermission
    )
    queryset = Assignor.objects.all()
    serializer_class = AssignorSerializer
    pagination_class = CustomPagination

    @swagger_auto_schema(pagination_class=CustomPagination, paginator_inspectors=[LimitOffsetPaginatorInspectorClass])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class AssignorUpdateView(generics.RetrieveUpdateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        AssignorPermission
    )
    queryset = Assignor.objects.all()
    serializer_class = AssignorSerializer
    lookup_field = 'id'
