from rest_framework import generics, permissions, status
from rest_framework.response import Response
from assignor.permissions import AssignorPermission
from assignor.models import ProcedureCategory, Procedure
from assignor.serializers.procedure_category_serializer import ProcedureCategorySerializer
from utils.pagination import CustomPagination
from drf_yasg.utils import swagger_auto_schema
from utils.inspector import LimitOffsetPaginatorInspectorClass
from django_filters.rest_framework import DjangoFilterBackend
from assignor.filters.procedure_category_filter import ProcedureCategoryFilter
from rest_framework.views import APIView
from assignor.schemas import procedures_category_summary_response
from django.db.models import Sum, Count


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


class ProcedureCategorySummaryView(APIView):
    permission_classes = (
        permissions.IsAuthenticated,
        AssignorPermission
    )

    @swagger_auto_schema(responses=procedures_category_summary_response)
    def get(self, request, *args, **kwargs):

        total_procedures = Procedure.objects.all().count()

        total_active_procedures = (
            Procedure.objects
            .filter(isActive=True)
            .count()
        )

        total_inactive_procedures = total_procedures - total_active_procedures

        categories_with_procedure_count = (
            ProcedureCategory.objects
            .annotate(procedure_count=Count('procedures'))
            .order_by('-procedure_count')
        )

        summary = [
            {
                'id': category.id,
                'category': category.name,
                'procedure_count': category.procedure_count
            }
            for category in categories_with_procedure_count
        ]

        response_data = {
            "summary": summary,
            "total_procedures": total_procedures,
            "total_active_procedures": total_active_procedures,
            "total_inactive_procedures": total_inactive_procedures
        }

        return Response(response_data, status=status.HTTP_200_OK)
