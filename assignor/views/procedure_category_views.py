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

    def get(self, request, *args, **kwargs):
        all_procedure_categories = ProcedureCategory.objects.all()

        procedure_count = Procedure.objects.all().count()

        # Get the total number of procedures per category. Summarize the result
        categories_with_procedure_count = ProcedureCategory.objects.annotate(
            procedure_count=Count('procedures'))

        # Print the result for each category
        for category in categories_with_procedure_count:
            print(
                f"Category: {category.name}, Procedure Count: {category.procedure_count}")

        procedure_categories_summary = {
            category.name: 0 for category in all_procedure_categories}

        for category in categories_with_procedure_count:
            procedure_categories_summary[category.name] = category.procedure_count

        procedure_categories_summary['total_procedures'] = procedure_count

        return Response(procedure_categories_summary, status=status.HTTP_200_OK)
