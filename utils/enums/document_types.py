from enum import Enum


class AssignorDocumentType(str, Enum):
    PARTNER_FRONT_RG_DOCUMENT = 'PARTNER_FRONT_RG_DOCUMENT'
    PARTNER_BACK_RG_DOCUMENT = 'PARTNER_BACK_RG_DOCUMENT'
    PARTNER_FRONT_CNH_DOCUMENT = 'PARTNER_FRONT_CNH_DOCUMENT'
    PARTNER_BACK_CNH_DOCUMENT = 'PARTNER_BACK_CNH_DOCUMENT'
    PARTNER_PASSPORT_DOCUMENT = 'PARTNER_PASSPORT_DOCUMENT'
    OPERATING_LICENSE = 'OPERATING_LICENSE'
    NATIONAL_SIMPLE_EXTRACT = 'NATIONAL_SIMPLE_EXTRACT'
    ANNUAL_REVENUE = 'ANNUAL_REVENUE'
    PARTNER_ADDRESS_PROOF = 'PARTNER_ADDRESS_PROOF'
    BUSINESS_ADDRESS_PROOF = 'BUSINESS_ADDRESS_PROOF'
    CRO = 'CRO'
    CRM = 'CRM'
    AESTHETIC_CERTIFICATION = 'AESTHETIC_CERTIFICATION'
    BANK_STATEMENT = 'BANK_STATEMENT'
    DEPOSIT_RECEIPT = 'DEPOSIT_RECEIPT'

    @classmethod
    def choices(cls):
        return [(item.value, item.get_display_name()) for item in cls]

    def get_display_name(self):
        display_names = {
            'PARTNER_FRONT_RG_DOCUMENT': 'Frente do RG do Sócio',
            'PARTNER_BACK_RG_DOCUMENT': 'Verso do RG do Sócio',
            'PARTNER_FRONT_CNH_DOCUMENT': 'Frente da CNH do Sócio',
            'PARTNER_BACK_CNH_DOCUMENT': 'Verso da CNH do Sócio',
            'PARTNER_PASSPORT_DOCUMENT': 'Passaporte do Sócio',
            'OPERATING_LICENSE': 'Licença de Funcionamento',
            'NATIONAL_SIMPLE_EXTRACT': 'Extrato do Simples Nacional',
            'ANNUAL_REVENUE': 'Faturamento Anual',
            'PARTNER_ADDRESS_PROOF': 'Comprovante de Endereço do Sócio',
            'BUSINESS_ADDRESS_PROOF': 'Comprovante de Endereço da Empresa',
            'CRO': 'CRO',
            'CRM': 'CRM',
            'AESTHETIC_CERTIFICATION': 'Certificação de Assistência Estética',
            'BANK_STATEMENT': 'Extrato Bancário',
            'DEPOSIT_RECEIPT': 'Recibo de Depósito'
        }
        return display_names.get(self.value)


class AssignorDocumentCategory(str, Enum):
    PHOTO_DOCUMENTS = 'PHOTO_DOCUMENTS'
    OPERATING_LICENSE = 'OPERATING_LICENSE'
    REVENUE = 'REVENUE'
    ADDRESS_PROOF = 'ADDRESS_PROOF'
    COUNCIL_CARD = 'COUNCIL_CARD'
    BANK_DETAILS = 'BANK_DETAILS'

    @classmethod
    def choices(cls):
        return [(item.value, item.get_display_name()) for item in cls]

    def get_display_name(self):
        display_names = {
            'PHOTO_DOCUMENTS': 'Documentos com Foto',
            'OPERATING_LICENSE': 'Licença de Funcionamento',
            'REVENUE': 'Faturamento',
            'ADDRESS_PROOF': 'Comprovante de Endereço',
            'COUNCIL_CARD': 'Carteira do Conselho',
            'BANK_DETAILS': 'Dados Bancários'
        }
        return display_names.get(self.value)
    
    
class AssignorDocumentStatus(str, Enum):
    SENT = 'SENT'
    PENDING = 'PENDING'
    REVIEW = 'REVIEW'
    APPROVED = 'APPROVED'
    REPROVED = 'REPROVED'

    @classmethod
    def choices(cls):
        return [(item.value, item.get_display_name()) for item in cls]

    def get_display_name(self):
        display_names = {
            'SENT': 'Enviado',
            'PENDING': 'Pendente',
            'REVIEW': 'Análise',
            'APPROVED': 'Aprovado',
            'REPROVED': 'Reprovado'
        }
        return display_names.get(self.value)