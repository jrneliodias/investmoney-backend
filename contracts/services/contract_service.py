from decimal import Decimal, getcontext

class InquiryService:

    @staticmethod
    def calcular_parcelas(PV, i, n, m):
        getcontext().prec = 10

        PV = Decimal(PV)
        i = Decimal(i)
        n = Decimal(n)
        m = Decimal(m)

        fator_sem_carencia = (i * (1 + i) ** n) / ((1 + i) ** n - 1)

        fator_carencia = (1 + i) ** m

        PMT = PV * fator_sem_carencia * fator_carencia

        return PMT
