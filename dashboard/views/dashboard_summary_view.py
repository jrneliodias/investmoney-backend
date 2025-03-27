from rest_framework import permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from drawee.schemas import drawee_register_status_schema
from dashboard.services.dashboard_summary_service import DashboardSummaryService
from authentication.permissions import IsAdmin, IsAssignor


class DashboardSummaryView(APIView):
    permission_classes = (permissions.IsAuthenticated, IsAdmin | IsAssignor)
    """
    Endpoint that retrieves the registration status for a user based on their CPF.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.dashboard_summary_service = DashboardSummaryService()

    @swagger_auto_schema(**drawee_register_status_schema)
    def get(self, request):
        try:
            response_data = self.dashboard_summary_service.get_dashboard_summary(
                request.user)
            return Response(response_data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
