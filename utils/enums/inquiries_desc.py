from enum import Enum

class HashMapFields(Enum):
    HAS_MIN_REGISTER = "Possui dados básicos de registro"
    HAS_NEGATIVE_INDICATOR = "Possui status de negativado"
    HAS_INQUIRY_INDICATOR = "Possui consultas de crédito"
    TOTAL_INDEBTEDNESS_VALUE = "Valor total de dívidas em aberto"
    TOTAL_ACTIVE_NEGATIVE_APPOINTMENTS = "Número total de apontamentos ativos para status de negativado"
    TOTAL_INACTIVE_NEGATIVE_APPOINTMENTS = "Número total de apontamentos inativos para status de negativado"
    TOTAL_LAWSUITS_APPOINTMENTS = "Total de processos judiciais"
    LAST_NEGATIVE_APPOINTMENT_DATE = "Data do último apontamento como negativado"
    TOTAL_REGISTERED_PROTESTS = "Total de processos registrados"
    TOTAL_INQUIRIES_LAST_30_DAYS = "Total de consultas nos últimos 30 dias"
    TOTAL_INQUIRIES_LAST_60_DAYS = "Total de consultas nos últimos 60 dias"
    TOTAL_INQUIRIES_LAST_90_DAYS = "Total de consultas nos últimos 90 dias"
    TOTAL_INQUIRIES_MORE_90_DAYS = "Total de consultas há mais de 90 dias"
    TOTAL_INQUIRIES_BY_SEGMENT = "Total de consultas separada pelos segmentos: Serviços, Indústria, Comércio, Instituições Financeiras e Outros"