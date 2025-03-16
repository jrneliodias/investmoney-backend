from rest_framework import generics, permissions
from drf_yasg.utils import swagger_auto_schema
from inquiries.models.analysis_risk import AnalysisRisk
from utils.pagination import CustomPagination
from utils.inspector import LimitOffsetPaginatorInspectorClass
from authentication.permissions import IsAdmin
from inquiries.serializers.analysis_risk_serializer import RiskAnalysisSerializer


class RiskAnalysisListCreateView(generics.ListCreateAPIView):
    permission_classes = (permissions.IsAuthenticated, IsAdmin)
    queryset = AnalysisRisk.objects.all().order_by('-updated_at')
    serializer_class = RiskAnalysisSerializer
    pagination_class = CustomPagination

    @swagger_auto_schema(pagination_class=CustomPagination, paginator_inspectors=[LimitOffsetPaginatorInspectorClass])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

# For retrieving, updating, and deleting a specific risk analysis record


class RiskAnalysisDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = (permissions.IsAuthenticated, IsAdmin)
    queryset = AnalysisRisk.objects.all()
    serializer_class = RiskAnalysisSerializer

    @swagger_auto_schema(
        operation_description="Retrieve, update or delete a risk analysis record",
        responses={
            200: "Success",
            404: "Not found"
        }
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
