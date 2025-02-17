from django.db import models
from django.utils.translation import gettext_lazy as _


class Geolocalization(models.Model):
    assignor = models.ForeignKey(
        'assignor.Assignor',
        on_delete=models.CASCADE,
        related_name='geolocalization',
        verbose_name=_('Cedente')
    )
    latitude = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        verbose_name=_('Latitude')
    )
    longitude = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        verbose_name=_('Longitude')
    )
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
        return f"{self.assignor}"

    class Meta:
        verbose_name = _("Geolocalização")
        verbose_name_plural = _("Geolocalizações")