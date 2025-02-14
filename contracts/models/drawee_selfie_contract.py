from django.db import models
from django.utils.translation import gettext_lazy as _

from utils.enums.drawee_contract_status import DraweeContractSelfieType


class DraweeSelfieContract(models.Model):
    drawee = models.ForeignKey(
        'drawee.Drawee',
        on_delete=models.CASCADE,
        related_name='drawee_selfie_contracts',
        verbose_name=_('Sacado')
    )
    type = models.CharField(
        max_length=50,
        verbose_name=_(
            'Tipo'),
        choices=DraweeContractSelfieType.choices()
    )

    file_url = models.URLField(verbose_name=_('URL do arquivo'))
    status = models.CharField(
        max_length=50,
        verbose_name=_('Status'),
        default="PENDING",
        choices=(
            ('PENDING', 'Pendente'),
            ('APPROVED', 'Aprovado'),
            ('REPROVED', 'Reprovado'),
            ('REVIEW', 'Análise')
        )

    )
    is_deleted = models.BooleanField(
        default=False,
        verbose_name=_('Está deletado?')
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Criado em'))
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('Atualizado em'))
    
    def __str__(self):
        return f'{self.drawee.full_name} - {self.type}'

    class Meta:
        verbose_name = _('Selfie do Sacado para o contrato')
        verbose_name_plural = _('Selfies do Sacado para os contratos')
