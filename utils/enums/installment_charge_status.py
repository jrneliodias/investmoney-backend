from enum import Enum


class InstallmentChargeStatus(str, Enum):
    PENDING = 'PENDING'
    PAID = 'PAID'
    CANCELED = 'CANCELED'
    BLOCKED = 'BLOCKED'
    DOWNLOADED = 'DOWNLOADED'

    @classmethod
    def choices(cls):
        return [(item.value, item.get_display_name()) for item in cls]

    def get_display_name(self):
        display_names = {
            'PENDING': 'Pendente',
            'PAID': 'Pago',
            'CANCELED': 'Cancelado',
            'BLOCKED': 'Bloqueado',
            'DOWNLOADED': 'Baixado'
        }
        return display_names.get(self.value)
