
from enum import Enum


class RiskAnalysisTraininingColumns(Enum):
    CPF = 'cpf'
    SCORE_DE_CREDITO = 'score_de_credito'
    RATING_DE_CREDITO = 'rating_de_credito'
    REGISTRO_MINIMO = 'registro_minimo'
    CONSULTAS = 'consultas'
    INDICADOR_NEGATIVO = 'indicador_negativo'
    INDICADOR_DE_CONSULTA = 'indicador_de_consulta'
    VALOR_TOTAL_ENDIVIDAMENTO = 'valor_total_endividamento'
    TOTAL_DE_CONSULTAS_ULTIMOS_30_DIAS = 'total_de_consultas_ultimos_30_dias'
    PATRIMONIO = 'patrimonio'
    RENDA_ESTIMADA = 'renda_estimada'
    EMPREGADO = 'empregado'
    RECEBENDO_ASSISTENCIA = 'recebendo_assistencia'
    SCORE_FINANCEIRO = 'score_financeiro'
    NIVEL_DE_RISCO = 'nivel_de_risco'
    NOME = 'nome'
    REPROVADO = 'reprovado'
    CREATED_AT = 'created_at'
    UPDATED_AT = 'updated_at'

    @classmethod
    def choices(cls):
        return [(item.value, item.name) for item in cls]
