from django.db import models
from django.utils.translation import gettext_lazy as _
from utils.enums.drawee_contract_status import DraweeContractStatus


class DraweeContract(models.Model):
    drawee = models.ForeignKey(
        'drawee.Drawee',
        on_delete=models.CASCADE,
        related_name='drawee_contract',
        verbose_name=_('Drawee')
    )
    assignor = models.ForeignKey(
        'assignor.Assignor',
        on_delete=models.CASCADE,
        related_name='drawee_contract',
        verbose_name=_('Assignor')
    )

    drawee_simulation = models.ForeignKey(
        'contracts.DraweeSimulation',
        on_delete=models.CASCADE,
        related_name='drawee_contract',
        verbose_name=_('Drawee Simulation')
    )
    drawee_selfie_contract = models.ForeignKey(
        'contracts.DraweeSelfieContract',
        on_delete=models.CASCADE,
        related_name='drawee_contract',
        verbose_name=_('Drawee Selfie Contract')
    )
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_('Total Amount')
    )
    downpayment = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_('Downpayment')
    )
    installment_number = models.IntegerField(
        verbose_name=_('Installment Number')
    )
    installment_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_('Installment Value')
    )
    due_day = models.IntegerField(
        verbose_name=_('Due Day')
    )
    status = models.CharField(
        max_length=50,
        choices=DraweeContractStatus.choices(),
        default=DraweeContractStatus.PENDING,
        verbose_name=_('Status')
    )
    is_deleted = models.BooleanField(
        default=False,
        verbose_name=_('Is deleted?')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_("created at")
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_("updated at")
    )

    def __str__(self):
        return f'{self.drawee} - {self.assignor}'

    class Meta:
        verbose_name = _('Contrato')
        verbose_name_plural = _('Contratos')
