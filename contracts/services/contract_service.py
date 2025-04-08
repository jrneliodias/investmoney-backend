from decimal import Decimal, getcontext

from contracts.models.drawee_contract import DraweeContract
from drawee.models import PersonalDocument
from utils.enums.drawee_contract_status import DraweeContractStatus


class ContractService:

    def __init__(self):
        self.tax_fees = 0.1
        self.grace_period = 0
        self.installment_quantity = 12

    def calculate_installments(self, PV, tax_fees=None, grace_period=None, installment_quantity=None):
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

    def get_contract_by_cpf(self, cpf):
        """
        Get a contract by CPF identification number.

        Args:
            cpf (str): The CPF number to search for

        Returns:
            Contract or None: The contract if found, None otherwise
        """

        try:
            document = PersonalDocument.objects.get(
                type_doc='CPF', identification_number=cpf)
            person = document.user
            drawee = person.drawee
            contract = DraweeContract.objects.get(drawee=drawee)

            return contract
        except PersonalDocument.DoesNotExist:
            raise ValueError(
                "CPF não encontrado. Verifiquei se o CPF foi digitado corretamente e pertence a um sacado cadastrado.")
        except DraweeContract.DoesNotExist:
            raise ValueError(
                "Contrato não encontrado. O sacado registrado com o cpf informado ainda nao possui contrato cadastrado.")

    def approve_contract(self, contract: DraweeContract, score: float):
        if score >= 650:
            contract.status = DraweeContractStatus.APPROVED
            contract.save()
