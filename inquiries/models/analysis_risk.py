from django.db import models
from django.utils.translation import gettext_lazy as _


class AnalysisRisk(models.Model):
    cpf = models.CharField(
        max_length=11,
        verbose_name=_('CPF')
    )
    score_de_credito = models.IntegerField(
        verbose_name=_('Score de Crédito')
    )
    rating_de_credito = models.FloatField(
        verbose_name=_('Rating de Crédito')
    )
    registro_minimo = models.BooleanField(
        verbose_name=_('Registro mínimo')
    )
    consultas = models.IntegerField(
        verbose_name=_('Consultas')
    )
    indicador_negativo = models.BooleanField(
        verbose_name=_('Indicador Negativo')
    )
    indicador_de_consulta = models.BooleanField()
    valor_total_endividamento = models.DecimalField(
        max_digits=15,
        decimal_places=3,
        verbose_name=_('Valor Total Endividamento')
    )
    total_de_consultas_ultimos_30_dias = models.IntegerField(
        verbose_name=_('Total de Consultas Ultimos 30 dias')
    )
    patrimonio = models.DecimalField(
        max_digits=15,
        decimal_places=3,
        verbose_name=_('Patrimônio')
    )
    renda_estimada = models.DecimalField(
        max_digits=15,
        decimal_places=3,
        verbose_name=_('Renda Estimada')
    )
    empregado = models.BooleanField(
        verbose_name=_('Empregado')
    )
    recebendo_assistencia = models.BooleanField(
        verbose_name=_('Recebendo Assistência')
    )
    score_financeiro = models.FloatField(
        verbose_name=_('Score Financeiro')
    )
    nivel_de_risco = models.FloatField(
        verbose_name=_('Nível de Risco')
    )
    nome = models.CharField(
        max_length=200,
        verbose_name=_('Nome'))
    reprovado = models.BooleanField(
        verbose_name=_('Reprovado')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Análise de Risco'
        verbose_name_plural = 'Análise de Riscos'

    def __str__(self):
        return f"Nome {self.nome} - CPF: {self.cpf}"
