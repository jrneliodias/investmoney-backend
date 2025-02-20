from decimal import Decimal, getcontext

class ContractService:

    def __init__(self):
        self.tax_fees = 0.1
        self.grace_period = 0
        self.installment_quantity = 12

    def calculate_installments(self, PV, tax_fees = None, grace_period = None, installment_quantity = None):
        if tax_fees is None:
            tax_fees = self.tax_fees
        if grace_period is None:
            grace_period = self.grace_period
        if installment_quantity is None:
            installment_quantity = self.installment_quantity
        getcontext().prec = 10

        PV = Decimal(PV)
        i = Decimal(tax_fees)
        n = Decimal(installment_quantity)
        m = Decimal(grace_period)

        no_grace_period_factor = (i * (1 + i) ** n) / ((1 + i) ** n - 1)

        grace_period_factor = (1 + i) ** m

        PMT = PV * no_grace_period_factor * grace_period_factor

        return PMT
