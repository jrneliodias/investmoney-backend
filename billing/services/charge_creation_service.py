from decimal import Decimal
from typing import List, Dict, Any
from django.core.exceptions import ValidationError
from django.utils import timezone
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
        assignor: Any,
        drawee: Any
    ) -> List[CobexpressCharge]:
        """Create multiple charges based on installment configuration"""

        # Validate and get installment configuration
        num_installments = self._validate_installments(request_data)
        total_value = Decimal(request_data.get('valor_documento', '0'))

        # Calculate installment details
        installment_value = self.installment_service.calculate_installment_value(
            total_value,
            num_installments
        )

        due_dates = self.installment_service.generate_due_dates(
            timezone.now().date(),
            num_installments
        )

        # Create charges
        return self._create_charges(
            request_data,
            installment_value,
            due_dates,
            assignor,
            drawee
        )

    def _validate_installments(self, request_data: Dict[str, Any]) -> int:
        """Validate installment number from request data"""
        num_installments = int(request_data.get('num_installments', 0))
        if num_installments <= 0:
            raise ValidationError(
                "Number of installments is required and must be greater than 0")
        return num_installments

    def _create_charges(
        self,
        request_data: Dict[str, Any],
        installment_value: Decimal,
        due_dates: List[date],
        assignor: Any,
        drawee: Any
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
                drawee=drawee
            )
            charges.append(charge)

        return charges
