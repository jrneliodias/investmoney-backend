from django.db import models
from django.utils.translation import gettext_lazy as _
# Create your models here.


class Assignor(models.Model):
    fantasy_name = models.CharField(
        max_length=255, verbose_name=_('Nome Fantasia'))
    social_reason = models.CharField(
        max_length=255, verbose_name=_('Razão Social'))
    cnpj = models.CharField(max_length=18, unique=True, verbose_name=_('CNPJ'))
    address = models.ForeignKey(
        'drawee.Address', on_delete=models.CASCADE, related_name='assignor', verbose_name=_('Endereço'))
    phone = models.CharField(max_length=20, verbose_name=_('Telefone'))
    email = models.EmailField(verbose_name=_('E-mail'))

    def __str__(self):
        return self.fantasy_name

    class Meta:
        verbose_name = _('Cedente')
        verbose_name_plural = _('Cedentes')
