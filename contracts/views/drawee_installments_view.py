from rest_framework import generics, permissions, status
from rest_framework.response import Response
from contracts.serializers.drawee_simulation_serializer import DraweeSimulationSerializer
from authentication.permissions import IsAdmin, IsAssignor, IsDrawee
from contracts.serializers.drawee_installments_serializer import DraweeInstallmentsSerializer
from decimal import Decimal

class DraweeSimulationInstallmentView(generics.ListCreateAPIView):
    permission_classes = (
        permissions.IsAuthenticated, (IsAdmin | IsAssignor | IsDrawee)
    )
    serializer_class = DraweeSimulationSerializer

    def post(self, request):
        serializer = DraweeInstallmentsSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        try:
            total_amount = self.get_value(serializer.data)
            installments = self.get_installments(total_amount)
            response_data = {
                "installments": installments,
                "total_amount": total_amount
            }
            return Response(response_data, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        
    def get_value(self, data):
        total_amount = Decimal(data['total_amount'])
        downpayment = Decimal(data['downpayment'])
        if downpayment > total_amount:
            raise Exception('Downpayment cannot be greater than total amount')
        return total_amount - downpayment
    
    def get_installments(self, total_amount, installment_number=10):
        if total_amount <= 0:
            raise ValueError("total_amount cannot be less than zero")
        if installment_number <= 0:
            raise ValueError("installment number cannot be less than zero")
        amount_per_installment = total_amount / installment_number
        installments = [
            {'installment': i, 'amount': amount_per_installment}
            for i in range(1, installment_number + 1)
        ]
        return installments