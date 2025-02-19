from django.db import models
from django.utils.translation import gettext_lazy as _


class DraweeAssignorDistance(models.Model):
    pre_register = models.ForeignKey(
        'drawee.PreRegister',
        on_delete=models.PROTECT,
        related_name='drawee_assignor_distance',
        verbose_name=_('Sacado')
    )
    assignor = models.ForeignKey(
        'assignor.Assignor',
        on_delete=models.PROTECT,
        related_name='drawee_assignor_distance',
        verbose_name=_('Cedente')
    )
    assignor_latitude = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        verbose_name=_('Latitude Cedente')
    )
    assignor_longitude = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        verbose_name=_('Longitude Cedente')
    )
    drawee_latitude = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        verbose_name=_('Latitude Sacado')
    )
    drawee_longitude = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        verbose_name=_('Longitude Sacado')
    )
    distance = models.FloatField()
    created_at = models.DateTimeField(
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        auto_now=True
    )
    is_deleted = models.BooleanField(
        default=False
    )

    def __str__(self):
        return f"{self.pre_register} - {self.assignor}"

    class Meta:
        verbose_name = _("Distancia Cedente Sacado")
        verbose_name_plural = _("Distancias Cedente Sacado")
