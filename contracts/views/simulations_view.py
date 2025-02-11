from rest_framework import permissions, status
from rest_framework.response import Response
from assignor.models import PreRegisterProcedure
from assignor.serializers.assignor_bank_data_serializer import AssignorBankDataSerializer
from assignor.serializers.pre_register_procedure_serializer import PreRegisterProcedureDetailsSerializer
from authentication.permissions import IsAdmin, IsAssignor, IsDrawee
from rest_framework.views import APIView
from decimal import Decimal


class SimulationRetrieveView(APIView):
    permission_classes = (
        permissions.IsAuthenticated, (IsAdmin | IsAssignor | IsDrawee)
    )
    serializer_class = AssignorBankDataSerializer

    def get(self, request, cpf):
        try:
            if not cpf:
                return Response({"detail": "CPF is required"}, status=status.HTTP_400_BAD_REQUEST)
            pre_register_procedures = PreRegisterProcedure.objects.filter(
                pre_register__cpf=cpf)
            if not pre_register_procedures:
                return Response({"detail": "Pre-register procedures not found"}, status=status.HTTP_404_NOT_FOUND)
            serializers = PreRegisterProcedureDetailsSerializer(
                pre_register_procedures, many=True)

            procedure_data = serializers.data
            value = self.get_procedure_value(procedure_data)
            print(value)

            response_data = {
                "procedure_data": procedure_data,
                "total_amount": value
            }
            return Response(response_data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def get_procedure_value(self, procedure_data):
        total = Decimal('0.00')
        for procedure in procedure_data:
            price = Decimal(procedure['procedure']['price'])
            quantity = procedure['quantity']
            total += price * quantity
        return str(total.quantize(Decimal('0.01')))
