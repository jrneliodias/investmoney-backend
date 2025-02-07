from enum import Enum


class DraweeDocumentType(str, Enum):
    RG = 'RG'
    CPF = 'CPF'
    CNH = 'CNH'
    PASS = 'PASS'

    @classmethod
    def choices(cls):
        return [(item.value, item.get_display_name()) for item in cls]

    def get_display_name(self):
        display_names = {
            'RG': 'Registro Civil',
            'CPF': 'Cadastro de Pessoa Física',
            'CNH': 'Carteira Nacional de Habilitação',
            'PASS': 'Passaporte'
        }
        return display_names.get(self.value)


class DraweeDocumentUploadType(str, Enum):
    DOCUMENT = 'document'
    CPF_DOCUMENT = 'cpf_document'
    FRONT_RG_DOCUMENT = 'front_rg_document'
    BACK_RG_DOCUMENT = 'back_rg_document'
    SOCIAL_CONTRACT_PROOF = 'social_contract_proof'
    FRONT_SELFIE = 'front_selfie'
    DOCUMENT_SELFIE = 'document_selfie'
    PAY_STUB = 'pay_stub'
    SIGNATURE = 'signature'
    BANK_EXTRACT = 'bank_extract'
    SPOUSE_SIGNATURE = 'spouse_signature'
    SPOUSE_RG_DOCUMENT = 'spouse_rg_document'
    SPOUSE_CPF_DOCUMENT = 'spouse_cpf_document'
    CREDIT_CARD_INVOICE = 'credit_card_invoice'
    INCOME_PROOF = 'income_proof'
    FRONT_CNH = 'front_cnh'
    BACK_CNH = 'back_cnh'
    PASSPORT = 'passport'
    RESIDENCE_PROOF = 'residence_proof'
    OTHER = 'other'

    @classmethod
    def choices(cls):
        return [(item.value, item.get_display_name()) for item in cls]

    def get_display_name(self):
        display_names = {
            'document': 'Documento',
            'cpf_document': 'Documento de CPF',
            'front_rg_document': 'Frente do RG',
            'back_rg_document': 'Verso do RG',
            'social_contract_proof': 'Comprovante de Contrato Social',
            'front_selfie': 'Selfie de Frente',
            'document_selfie': 'Selfie com Documento',
            'pay_stub': 'Holerite',
            'signature': 'Assinatura',
            'bank_extract': 'Extrato Bancário',
            'spouse_signature': 'Assinatura do Cônjuge',
            'spouse_rg_document': 'RG do Cônjuge',
            'spouse_cpf_document': 'CPF do Cônjuge',
            'credit_card_invoice': 'Fatura do Cartão de Crédito',
            'income_proof': 'Comprovante de Renda',
            'front_cnh': 'Frente da CNH',
            'back_cnh': 'Verso da CNH',
            'passport': 'Passaporte',
            'residence_proof': 'Comprovante de Residência',
            'other': 'Outro'
        }
        return display_names.get(self.value)