from enum import Enum


class DraweeContractStatus(str, Enum):
    PENDING = 'PENDING'
    APPROVED = 'APPROVED'
    REPROVED = 'REPROVED'
    REVIEW = 'REVIEW'

    @classmethod
    def choices(cls):
        return [(item.value, item.get_display_name()) for item in cls]

    def get_display_name(self):
        display_names = {
            'PENDING': 'Pendente',
            'APPROVED': 'Aprovado',
            'REPROVED': 'Reprovado',
            'REVIEW': 'Análise'
        }
        return display_names.get(self.value)


class DraweeContractSelfieType(str, Enum):
    DRAWEE_CONTRACT_SELFIE = 'DRAWEE_CONTRACT_SELFIE'

    @classmethod
    def choices(cls):
        return [(item.value, item.get_display_name()) for item in cls]

    def get_display_name(self):
        display_names = {
            'DRAWEE_CONTRACT_SELFIE': 'Contrato de Selfie'
        }
        return display_names.get(self.value)
