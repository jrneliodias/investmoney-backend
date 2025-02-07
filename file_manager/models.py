from django.db import models
# Create your models here.
from django.utils.translation import gettext_lazy as _
from utils.constants.document_types import DOCUMENT_UPLOAD_TYPES
from utils.enums.document_types import AssignorDocumentType, AssignorDocumentCategory
from utils.enums.drawee_document_types import DraweeDocumentUploadType


class S3File(models.Model):
    file_name = models.CharField(max_length=255, verbose_name=_('Arquivo'))
    file_url = models.URLField(verbose_name=_('URL'))
    drawee = models.ForeignKey(
        'drawee.Drawee',
        on_delete=models.CASCADE,
        related_name='files',
        verbose_name=_('Sacado'),
    )
    type = models.CharField(
        max_length=50,
        verbose_name=_('Tipo'),
        choices=DraweeDocumentUploadType.choices()
    )

    status = models.CharField(
        max_length=50,
        verbose_name=_('Status'),
        default='pending',
        choices=[
            ('pending', 'Pending'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected')
        ]
    )
    created_at = models.DateTimeField(
        auto_now_add=True, verbose_name=_('Criado em'))
    updated_at = models.DateTimeField(
        auto_now=True, verbose_name=_('Atualizado em'))

    is_deleted = models.BooleanField(
        default=False, verbose_name=_('Excluído'))

    def __str__(self):
        return self.file_name

    class Meta:
        verbose_name = _('Arquivo do Sacado')
        verbose_name_plural = _('Arquivos do Sacado')


class AssignorS3File(models.Model):
    file_name = models.CharField(max_length=255, verbose_name=_('Arquivo'))
    file_url = models.URLField(verbose_name=_('URL'))
    assignor = models.ForeignKey(
        'assignor.Assignor',
        on_delete=models.CASCADE,
        related_name='files',
        verbose_name=_('Arquivos'),
    )

    type = models.CharField(
        max_length=50,
        verbose_name=_('Tipo'),
        choices=AssignorDocumentType.choices(),
    )

    category = models.CharField(
        max_length=50,
        verbose_name=_('Categoria'),
        choices=AssignorDocumentCategory.choices(),
    )

    status = models.CharField(
        max_length=50,
        verbose_name=_('Status'),
        default='SENT',
        choices=[
            ('SENT', 'SENT'),
            ('PENDING', 'PENDING'),
            ('REVIEW', 'REVIEW'),
            ('APPROVED', 'APPROVED'),
            ('REPROVED', 'REPROVED')
        ]
    )

    created_at = models.DateTimeField(
        auto_now_add=True, verbose_name=_('Criado em'))

    updated_at = models.DateTimeField(
        auto_now=True, verbose_name=_('Atualizado em'))

    is_deleted = models.BooleanField(
        default=False, verbose_name=_('Excluído'))

    def __str__(self):
        return self.file_name

    class Meta:
        verbose_name = _('Arquivos do Assignor')
        verbose_name_plural = _('Arquivos do Assignor')
        ordering = ['-updated_at']  # Order by upload date descending
