from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from inquiries.services.LG_Main import advanced_risk_analysis_service


class AdvancedRiskAnalysisView(APIView):
    def post(self, request):
        try:
            advanced_risk_analysis_service()

            return Response(
                status=status.HTTP_200_OK
            )
        except Exception as e:
            return Response(
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                data={"error": str(e)}
            )
