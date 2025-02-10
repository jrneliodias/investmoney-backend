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
    
class DraweeSelfieContractType(str, Enum):
    DRAWEE_SELFIE_CONTRACT = 'DRAWEE_SELFIE_CONTRACT'

    @classmethod
    def choices(cls):
        return [(item.value, item.get_display_name()) for item in cls]

    def get_display_name(self):
        display_names = {
            'DRAWEE_SELFIE_CONTRACT': 'Contrato de Selfie'
        }
        return display_names.get(self.value)
    
