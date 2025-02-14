from decimal import Decimal
from typing import List, Dict, Any
from django.core.exceptions import ValidationError
from django.utils import timezone
from assignor.models import Assignor
from drawee.models import Drawee
from contracts.models import DraweeContract
from billing.models import CobexpressCharge
from billing.services.cobexpress_service import CobexpressService
from billing.services.installment_service import InstallmentService
from datetime import date


class ChargeCreationService:
    """Service responsible for creating charges"""

    def __init__(self):
        self.cobexpress_service = CobexpressService()
        self.installment_service = InstallmentService()

    def create_installment_charges(
        self,
        request_data: Dict[str, Any],
        assignor: Assignor,
        drawee: Drawee,
        contract: DraweeContract
    ) -> List[CobexpressCharge]:
        """Create multiple charges based on installment configuration"""

        # Validate and get installment configuration
        num_installments = self._validate_installments(request_data)
        total_value = self._validate_total_value(request_data)
        first_due_date = self._validate_due_date(request_data)

        # Calculate installment details
        installment_value = self.installment_service.calculate_installment_value(
            total_value,
            num_installments
        )

        due_dates = self.installment_service.generate_due_dates(
            first_due_date,
            num_installments
        )

        request_data_without_installment_number = request_data.pop(
            'numero_parcelas')
        request_data_without_valor_entrada = request_data.pop('valor_entrada')

        # Create charges
        return self._create_charges(
            request_data,
            installment_value,
            due_dates,
            assignor,
            drawee,
            contract
        )

    def _validate_due_date(self, request_data: Dict[str, Any]) -> date:
        """Validate due date from request data"""
        try:
            due_date = request_data.get('data_vencimento', '')
            if not due_date:
                raise ValidationError(
                    "Data de vencimento é obrigatório")
            due_date = date.fromisoformat(due_date)
        except TypeError:
            raise ValidationError(
                "Data de vencimento deve ser uma data válida")

        if due_date <= timezone.now().date():
            raise ValidationError(
                "Data de vencimento deve ser maior que a data atual")

        return due_date

    def _validate_total_value(self, request_data: Dict[str, Any]) -> Decimal:
        """Validate total value from request data"""
        total_value = Decimal(request_data.get('valor_documento', '0'))
        valor_entrada = request_data.get('valor_entrada') or '0'
        if total_value <= 0:
            raise ValidationError(
                "Total value is required and must be greater than 0")
        if Decimal(valor_entrada) > 0:
            return total_value - Decimal(valor_entrada)
        return total_value

    def _validate_installments(self, request_data: Dict[str, Any]) -> int:
        """Validate installment number from request data"""
        num_installments = int(request_data.get('numero_parcelas', 0))
        if num_installments <= 0:
            raise ValidationError(
                "numero_parcelas é obrigatório e deve ser maior que 0")
        return num_installments

    def _create_charges(
        self,
        request_data: Dict[str, Any],
        installment_value: Decimal,
        due_dates: List[date],
        assignor: Assignor,
        drawee: Drawee,
        contract: DraweeContract
    ) -> List[CobexpressCharge]:
        """Create individual charges for each installment"""

        charges = []

        for i, due_date in enumerate(due_dates):
            charge_data = self.installment_service.prepare_charge_data(
                request_data,
                installment_value,
                due_date,
                i
            )

            charge = self.cobexpress_service.create_charge(
                charge_data,
                assignor=assignor,
                drawee=drawee,
                contract=contract
            )
            charges.append(charge)

        return charges
