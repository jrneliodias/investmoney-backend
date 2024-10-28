from rest_framework import generics, permissions
from assignor.permissions import AssignorPermission
from assignor.models import ProcedureCategory
from assignor.serializers.procedure_category_serializer import ProcedureCategorySerializer
from utils.pagination import CustomPagination
from drf_yasg.utils import swagger_auto_schema
from utils.inspector import LimitOffsetPaginatorInspectorClass
from django_filters.rest_framework import DjangoFilterBackend
from assignor.filters.procedure_category_filter import ProcedureCategoryFilter


class ProcedureCategoryCreateListView(generics.ListCreateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        AssignorPermission
    )

    @swagger_auto_schema(pagination_class=CustomPagination, paginator_inspectors=[LimitOffsetPaginatorInspectorClass])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    queryset = ProcedureCategory.objects.all()
    serializer_class = ProcedureCategorySerializer
    pagination_class = CustomPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = ProcedureCategoryFilter


class ProcedureCategoryUpdateView(generics.RetrieveUpdateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        AssignorPermission
    )

    queryset = ProcedureCategory.objects.all()
    serializer_class = ProcedureCategorySerializer
    lookup_field = 'id'
