from django.db import models
# Create your models here.
from django.utils.translation import gettext_lazy as _


class S3File(models.Model):
    file_name = models.CharField(max_length=255, verbose_name=_('Arquivo'))
    file_url = models.URLField(verbose_name=_('URL'))
    uploaded_at = models.DateTimeField(
        auto_now_add=True, verbose_name=_('Data de Upload'))

    def __str__(self):
        return self.file_name

    class Meta:
        verbose_name = _('Arquivo')
        verbose_name_plural = _('Arquivos')
