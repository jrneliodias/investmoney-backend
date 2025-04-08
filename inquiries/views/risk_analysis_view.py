from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework import permissions
from contracts.services.contract_service import ContractService
from inquiries.services.risk_analysis_service import AdvancedRiskAnalysisService
from inquiries.serializers.analysis_risk_serializer import RiskAnalysisSerializer
from django.db import transaction
from authentication.permissions import IsAdmin


class AdvancedRiskAnalysisView(APIView):
    permission_classes = (
        permissions.IsAuthenticated,
        (IsAdmin)
    )

    def post(self, request):
        try:
            with transaction.atomic():
                contract_service = ContractService()
                advanced_risk_analysis_service = AdvancedRiskAnalysisService()

                serializer = RiskAnalysisSerializer(data=request.data)
                serializer.is_valid(raise_exception=True)

                contract = contract_service.get_contract_by_cpf(
                    serializer.validated_data['cpf'])

                response = advanced_risk_analysis_service.analysis_process(
                    serializer.validated_data)
                serializer.save()

                contract_service.approve_contract(
                    contract, response["external_prediction"][0]["score"])

                print(contract)

                return Response(
                    status=status.HTTP_200_OK,
                    data=response
                )
        except Exception as e:
            return Response(
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                data={"detail": str(e)}
            )
