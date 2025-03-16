from rest_framework import generics, permissions
from drf_yasg.utils import swagger_auto_schema
from inquiries.models.risk_analysis_config import RiskAnalysisConfig
from utils.pagination import CustomPagination
from utils.inspector import LimitOffsetPaginatorInspectorClass
from authentication.permissions import IsAdmin
from inquiries.serializers.risk_analysis_config_serializer import RiskAnalysisConfigSerializer


class RiskAnalysisConfigListCreateView(generics.ListCreateAPIView):
    permission_classes = (permissions.IsAuthenticated, IsAdmin)
    queryset = RiskAnalysisConfig.objects.all().order_by('-updated_at')
    serializer_class = RiskAnalysisConfigSerializer
    pagination_class = CustomPagination

    @swagger_auto_schema(pagination_class=CustomPagination, paginator_inspectors=[LimitOffsetPaginatorInspectorClass])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

# For retrieving, updating, and deleting a specific risk analysis record


class RiskAnalysisConfigDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = (permissions.IsAuthenticated, IsAdmin)
    queryset = RiskAnalysisConfig.objects.all()
    serializer_class = RiskAnalysisConfigSerializer

    @swagger_auto_schema(
        operation_description="Retrieve, update or delete a risk analysis record",
        responses={
            200: "Success",
            404: "Not found"
        }
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
