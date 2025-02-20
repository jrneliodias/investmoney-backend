from rest_framework import generics, permissions, status
from rest_framework.response import Response
from contracts.serializers.drawee_simulation_serializer import DraweeSimulationSerializer
from authentication.permissions import IsAdmin, IsAssignor, IsDrawee
from contracts.serializers.drawee_installments_serializer import DraweeInstallmentsSerializer
from decimal import Decimal
from babel.numbers import format_currency
from contracts.services.contract_service import InquiryService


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
            serializer_data = serializer.validated_data
            total_amount = self.get_value(serializer_data)
            installments = self.get_installments(total_amount)
            response_data = {
                "installments": installments,
                "total_installment_amount":  str(Decimal(total_amount).quantize(Decimal('0.01'))),
                "original_amount": str(Decimal(serializer_data['total_amount']).quantize(Decimal('0.01'))),
            }
            return Response(response_data, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def get_value(self, data):
        total_amount = Decimal(data['total_amount'])
        if data.get('downpayment'):
            downpayment = Decimal(data['downpayment'])
        else:
            downpayment = Decimal(0)
        if downpayment > total_amount:
            raise Exception('Downpayment cannot be greater than total amount')
        return total_amount - downpayment

    def get_installments(self, total_amount, installment_number=12):
        if total_amount <= 0:
            raise ValueError("total_amount cannot be less than zero")
        if installment_number <= 0:
            raise ValueError("installment number cannot be less than zero")

        if installment_number > 12:
            raise ValueError("installment number cannot be greater than 12")
        if installment_number == 0:
            raise ValueError("installment number cannot be zero")

        installments = []

        for i in range(1, installment_number + 1):
            #total_installment = total_amount / i
            inquiry_service = InquiryService()
            total_installment = inquiry_service.calcular_parcelas(total_amount, 0.01, i, 0)
            if total_installment <= 0:
                raise ValueError("Installment value cannot be less than zero")
            installment_value = Decimal(
                total_installment).quantize(Decimal('0.01'))
            installments.append({'label': f"{i}x de {self.format_brl(installment_value)}",
                                'installment_number': i, 'amount': str(installment_value)})
        return installments

    @staticmethod
    def format_brl(value):
        return format_currency(value, 'BRL', locale='pt_BR')
