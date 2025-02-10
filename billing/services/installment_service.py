from decimal import Decimal
from dateutil.relativedelta import relativedelta
from django.utils import timezone
from django.core.exceptions import ValidationError
from typing import List, Dict, Any
from datetime import date


class InstallmentService:
    """Service responsible for installment calculations and data preparation"""

    @staticmethod
    def calculate_installment_value(total_value: Decimal, num_installments: int) -> Decimal:
        """Calculate the value for each installment"""
        if num_installments <= 0:
            raise ValidationError(
                "Number of installments must be greater than 0")

        total = Decimal(str(total_value))
        installment_value = total / Decimal(str(num_installments))
        return round(installment_value, 2)

    @staticmethod
    def generate_due_dates(start_date: date, num_installments: int) -> List[date]:
        """Generate due dates for each installment"""
        due_dates = []
        current_date = start_date

        for _ in range(num_installments):
            current_date = current_date + relativedelta(months=1)
            due_dates.append(current_date)

        return due_dates

    @staticmethod
    def prepare_charge_data(
        request_data: Dict[str, Any],
        installment_value: Decimal,
        due_date: date,
        installment_number: int
    ) -> Dict[str, Any]:
        """Prepare data for each installment charge"""
        charge_data = request_data.copy()

        charge_data['valor_documento'] = str(installment_value)
        charge_data['data_vencimento'] = due_date.strftime('%Y-%m-%d')
        charge_data['numero_documento'] = f"{charge_data.get('numero_documento', '')}-{installment_number+1}"

        return charge_data
