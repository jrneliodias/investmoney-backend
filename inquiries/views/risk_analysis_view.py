from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from inquiries.services.risk_analysis_service import AdvancedRiskAnalysisService


class AdvancedRiskAnalysisView(APIView):
    def post(self, request):
        try:
            advanced_risk_analysis_service = AdvancedRiskAnalysisService()
            response = advanced_risk_analysis_service.analysis_process(
                request.data)

            return Response(
                status=status.HTTP_200_OK,
                data=response
            )
        except Exception as e:
            return Response(
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                data={"error": {
                    "detail": str(e),
                    "status": status.HTTP_500_INTERNAL_SERVER_ERROR
                }}
            )
