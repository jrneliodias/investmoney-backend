from django.db import models
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.models import User
# Create your models here.


class Assignor(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='assignor_profile', verbose_name=_('Usuário'))
    fantasy_name = models.CharField(
        max_length=255, verbose_name=_('Nome Fantasia'))
    social_reason = models.CharField(
        max_length=255, verbose_name=_('Razão Social'))
    cnpj = models.CharField(max_length=18, unique=True, verbose_name=_('CNPJ'))
    address = models.ForeignKey(
        'drawee.Address', on_delete=models.CASCADE, related_name='assignor', verbose_name=_('Endereço'))
    phone = models.CharField(max_length=20, verbose_name=_('Telefone'))
    email = models.EmailField(verbose_name=_('E-mail'))
    responsible_name = models.CharField(
        null=True,
        blank=True,
        max_length=255,
        verbose_name=_('Nome do Responsável')
    )
    responsible_email = models.EmailField(
        null=True,
        blank=True,
        verbose_name=_('E-mail do Responsável')
    )
    responsible_phone = models.CharField(
        null=True,
        blank=True,
        max_length=20, verbose_name=_('Telefone do Responsável')
    )
    status = models.CharField(
        default='pending',
        max_length=20,
        verbose_name=_('Status'),
        choices=(('active', 'Ativo'), ('inactive', 'Inativo'),
                 ('pending', 'Pendente'))
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.fantasy_name

    class Meta:
        verbose_name = _('Cedente')
        verbose_name_plural = _('Cedentes')


class ProcedureCategory(models.Model):
    name = models.CharField(
        max_length=255, verbose_name=_('Nome'), unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Transform to uppercase and remove extra whitespace
        if self.name:
            self.name = " ".join(self.name.upper().split())
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = _('Categoria de Procedimento')
        verbose_name_plural = _('Categorias de Procedimentos')


class Procedure(models.Model):
    assignor = models.ForeignKey(
        'assignor.Assignor',
        on_delete=models.CASCADE,
        related_name='procedures',
        verbose_name=_('Cedente'),
    )
    name = models.CharField(
        max_length=255, verbose_name=_('Nome'), unique=True)
    description = models.TextField(verbose_name=_('Descrição'))
    price = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name=_('Preço'))
    isActive = models.BooleanField(default=True, verbose_name=_('Ativo'))
    category = models.ForeignKey(
        'assignor.ProcedureCategory',
        on_delete=models.CASCADE,
        related_name='procedures',
        verbose_name=_('Categoria'),
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Transform to uppercase and remove extra whitespace
        if self.name:
            self.name = " ".join(self.name.upper().split())
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = _('Procedimento')
        verbose_name_plural = _('Procedimentos')


class PreRegisterProcedure(models.Model):
    pre_register = models.ForeignKey('drawee.PreRegister', on_delete=models.CASCADE,
                                     related_name='pre_register_procedures', verbose_name=_('Pré-cadastro'))
    procedure = models.ForeignKey('assignor.Procedure', on_delete=models.CASCADE,
                                  related_name='pre_register_procedures', verbose_name=_('Procedimento'))
    quantity = models.IntegerField(verbose_name=_('Quantidade'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Pré-cadastro de Procedimento')
        verbose_name_plural = _('Pré-cadastros de Procedimentos')
        unique_together = ('pre_register', 'procedure')

class AssignorBankData(models.Model):
    assignor = models.ForeignKey(
        'assignor.Assignor', on_delete=models.CASCADE, related_name='bank_data', verbose_name=_('Cedente'))
    bank_name = models.CharField(max_length=255, verbose_name=_('Banco'))
    agency_number = models.CharField(max_length=50, verbose_name=_('Agência'))
    account_number = models.CharField(max_length=50, verbose_name=_('Conta'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_deleted = models.BooleanField(default=False, verbose_name=_('Excluído'))
    deleted_at = models.DateTimeField(null=True, blank=True)
    class Meta:
        verbose_name = _('Dados Bancários')
        verbose_name_plural = _('Dados Bancários')
