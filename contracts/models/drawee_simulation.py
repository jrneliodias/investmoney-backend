from django.db import models
from django.utils.translation import gettext_lazy as _

class DraweeSimulation(models.Model):
    drawee = models.ForeignKey('drawee.Drawee', on_delete=models.CASCADE, related_name='drawee_simulations', verbose_name=_('Sacado'))
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    downpayment = models.DecimalField(max_digits=10, decimal_places=2)
    installment_number = models.IntegerField()
    installment_value = models.DecimalField(max_digits=10, decimal_places=2)
    due_day = models.IntegerField()

    class Meta:
        verbose_name = _('Simulação de sacado')
        verbose_name_plural = _('Simulação de sacados')