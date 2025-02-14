from billing.services.cobexpress_service import CobexpressService
from billing.services.downpayment_service import DownpaymentService
from datetime import date

class DownPaymentCreationService:
    def __init__(self):
        self.cobexpress_service = CobexpressService()
        self.downpayment_service = DownpaymentService()

    def create_downpayment(self, request_data, assignor, drawee, contract):

        due_date = self.downpayment_service.calculate_due_date()

        request = self.downpayment_service.create_request(
            request_data,
            due_date
        )

        return self.create_charge(request, assignor, drawee, contract)
    
    def create_charge(self, request, assignor, drawee, contract):
        charge = self.cobexpress_service.create_charge(
            request,
            assignor=assignor,
            drawee=drawee,
            contract=contract
        )
        return charge