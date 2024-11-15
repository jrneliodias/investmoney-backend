from rest_framework import generics, permissions, status
from rest_framework.response import Response
from assignor.permissions import AssignorPermission
from assignor.models import ProcedureCategory, Procedure, Assignor
from assignor.serializers.procedure_category_serializer import ProcedureCategorySerializer
from utils.pagination import CustomPagination
from drf_yasg.utils import swagger_auto_schema
from utils.inspector import LimitOffsetPaginatorInspectorClass
from django_filters.rest_framework import DjangoFilterBackend
from assignor.filters.procedure_category_filter import ProcedureCategoryFilter
from rest_framework.views import APIView
from assignor.schemas import procedures_category_summary_response
from django.db.models import Count, F
from django.db import IntegrityError
from authentication.permissions import IsAdmin, IsAssignor


class ProcedureCategoryCreateListView(generics.ListCreateAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        (IsAdmin | IsAssignor)
    )

    queryset = ProcedureCategory.objects.all()
    serializer_class = ProcedureCategorySerializer
    pagination_class = CustomPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = ProcedureCategoryFilter

    @swagger_auto_schema(pagination_class=CustomPagination, paginator_inspectors=[LimitOffsetPaginatorInspectorClass])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        serializer = ProcedureCategorySerializer(data=request.data)
        if serializer.is_valid():
            try:
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            except IntegrityError as e:
                return Response(
                    {"error": f"Procedure category with name '{request.data.get('name').strip()}' already exists."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            except Exception as e:
                return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProcedureCategoryUpdateView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = (
        permissions.IsAuthenticated,
        (IsAdmin | IsAssignor)
    )

    queryset = ProcedureCategory.objects.all()
    serializer_class = ProcedureCategorySerializer
    lookup_field = 'id'

    def update(self, request, *args, **kwargs):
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
                    {"error": f"Procedure category with name '{request.data.get('name')}' already exists."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            except Exception as e:
                return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(searializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProcedureCategorySummaryView(APIView):
    permission_classes = (
        permissions.IsAuthenticated,
        (IsAdmin | IsAssignor)
    )

    @swagger_auto_schema(responses=procedures_category_summary_response)
    def get(self, request, *args, **kwargs):
        user = request.user

        # If the user is an admin, get data for all procedures
        if user.is_superuser or user.groups.filter(name='admin').exists():
            procedures_queryset = Procedure.objects.all()
        # If the user is an assignor, get data for procedures only related to their assignor
        elif user.groups.filter(name='assignor').exists():
            try:
                assignor = Assignor.objects.get(user=user)
                procedures_queryset = Procedure.objects.filter(
                    assignor=assignor)
            except Assignor.DoesNotExist:
                return Response({"detail": "Assignor not found for the current user."}, status=status.HTTP_404_NOT_FOUND)
        else:
            return Response({"detail": "You do not have permission to access this resource."}, status=status.HTTP_403_FORBIDDEN)

        # Calculate the total number of procedures
        total_procedures = procedures_queryset.count()

        # Calculate the total number of active procedures
        total_active_procedures = procedures_queryset.filter(
            isActive=True).count()

        # Calculate the total number of inactive procedures
        total_inactive_procedures = total_procedures - total_active_procedures

        # Get categories and annotate them with the count of related procedures
        categories_with_procedure_count = (
            ProcedureCategory.objects
            .filter(procedures__in=procedures_queryset)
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
