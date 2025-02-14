from django.db import models
from django.utils.translation import gettext_lazy as _

class DraweeSimulation(models.Model):
    drawee = models.ForeignKey('drawee.Drawee', on_delete=models.CASCADE, related_name='drawee_simulations', verbose_name=_('Sacado'))
    original_amount = models.DecimalField(max_digits=10, decimal_places=2)
    total_installment_amount = models.DecimalField(max_digits=10, decimal_places=2)
    downpayment = models.DecimalField(max_digits=10, decimal_places=2)
    installment_number = models.IntegerField()
    installment_value = models.DecimalField(max_digits=10, decimal_places=2)
    due_day = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("created at"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("updated at"))
    is_deleted = models.BooleanField(default=False, verbose_name=_('Is deleted?'))

    def __str__(self):
        return f'{self.drawee.full_name}'

    class Meta:
        verbose_name = _('Simulação de sacado')
        verbose_name_plural = _('Simulação de sacados')