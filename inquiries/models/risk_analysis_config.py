# inquiries/models/configuration.py
from django.db import models
from django.utils.translation import gettext_lazy as _


class RiskAnalysisConfig(models.Model):
    learning_rate = models.FloatField(
        verbose_name=_('Learning Rate'),
        null=True,
        blank=True
    )
    num_iterations = models.IntegerField(
        verbose_name=_('Number of Iterations'),
        null=True,
        blank=True
    )
    batch_size = models.IntegerField(
        verbose_name=_('Batch Size'),
        null=True,
        blank=True
    )
    lambda_reg = models.FloatField(
        verbose_name=_(
            'Lambda Regularization'),
        null=True,
        blank=True
    )
    test_size = models.FloatField(
        verbose_name=_('Test Size'),
        null=True,
        blank=True
    )
    random_state = models.IntegerField(
        verbose_name=_('Random State'),
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        null=True,
        blank=True
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        null=True,
        blank=True
    )

    class Meta:
        verbose_name = _('Configuração de Análise de Risco')
        verbose_name_plural = _('Configurações de Análise de Risco')

    def __str__(self):
        return f"Learning Rate: {self.learning_rate}, Number of Iterations: {self.num_iterations}, Batch Size: {self.batch_size}, Lambda Regularization: {self.lambda_reg}, Test Size: {self.test_size}, Random State: {self.random_state}"
