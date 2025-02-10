from decimal import Decimal
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import (
    MinValueValidator,
    MaxValueValidator,
    MinLengthValidator,
    MaxLengthValidator,
    RegexValidator,
    EmailValidator
)

from utils.enums.installment_charge_status import InstallmentChargeStatus


class CobexpressCharge(models.Model):
    REMITTANCE_CHOICES = [
        ('1', _('Remessa')),
        ('2', _('Pedido de baixa')),
        ('4', _('Conceder abatimento')),
        ('5', _('Cancelar abatimento')),
        ('6', _('Alteração de vencimento')),
        ('8', _('Alteração de seu número')),
        ('9', _('Pedido de protesto')),
        ('18', _('Sustar protesto e baixar título')),
        ('19', _('Sustar protesto e manter em carteira')),
        ('31', _('Alteração de outros dados')),
        ('45', _('Pedido de negativação')),
        ('46', _('Excluir negativação e baixar')),
        ('47', _('Excluir negativação e manter em carteira')),
    ]

    PROTEST_TYPE_CHOICES = [
        ('0', _('Não Protestar / Negativar')),
        ('1', _('Dias corridos para protesto')),
        ('2', _('Dias corridos para negativação')),
    ]

    REGISTRATION_TYPE_CHOICES = [
        ('1', _('CPF')),
        ('2', _('CNPJ')),
    ]

    STATUS_CHOICES = (
        ('-99', 'Serviço indisponível no momento. Tente novamente mais tarde.'),
        ('-11', 'Verifique todas as informações enviadas, segundo a documentação'),
        ('-10', 'Assinatura Inválida'),
        ('-4', 'Não é possível incluir títulos para conta/carteira selecionada.'),
        ('-3', 'Convênio não encontrado'),
        ('-2', 'Convênio inativo'),
        ('-1', 'Convênio indisponível'),
        ('0', 'Entrada confirmada'),
        ('1', 'Entrada rejeitada'),
    )

    DOCUMENT_SPECIES_CHOICES = (
        ('02', 'DUPLICATA DE VENDA MERCANTIL'),
        ('04', 'DUPLICATA DE PRESTACAO DE SERVICOS'),
        ('07', 'LETRA DE CAMBIO'),
        ('12', 'NOTA PROMISSORIA'),
        ('16', 'NOTA DE SERVICO'),
        ('17', 'RECIBO'),
        ('19', 'NOTA DE DEBITO'),
        ('99', 'OUTROS'),
    )

    status = models.CharField(
        max_length=15,
        choices=InstallmentChargeStatus.choices(),
        verbose_name=_('Status'),
        default=InstallmentChargeStatus.PENDING.value
    )

    sequencial = models.PositiveIntegerField(
        default=1,
        verbose_name=_('Sequencial'),
        validators=[MinValueValidator(1)]
    )

    contract = models.ForeignKey(
        'contracts.DraweeContract',
        on_delete=models.PROTECT,
        related_name='installment_charges',
        verbose_name=_('Contrato')
    )

    assignor = models.ForeignKey(
        'assignor.Assignor',
        on_delete=models.PROTECT,
        related_name='installment_charges',
        verbose_name=_('Cedente')

    )
    drawee = models.ForeignKey(
        'drawee.Drawee',
        on_delete=models.PROTECT,
        related_name='installment_charges',
        verbose_name=_('Sacado')
    )

    # Required Fields
    ocorrencia_remessa = models.CharField(
        max_length=2,
        choices=REMITTANCE_CHOICES,
        verbose_name=_('Ocorrência Remessa'),
        validators=[RegexValidator(r'^\d{1,2}$')]
    )

    nosso_numero = models.CharField(
        max_length=11,
        null=True,
        blank=True,
        verbose_name=_('Nosso Número'),
        validators=[RegexValidator(r'^\d+$')]
    )

    numero_documento = models.CharField(
        max_length=10,
        verbose_name=_('Número do Documento'),
        validators=[MinLengthValidator(1)]
    )

    data_emissao = models.DateField(
        verbose_name=_('Data de Emissão')
    )

    data_vencimento = models.DateField(
        verbose_name=_('Data de Vencimento')
    )

    valor_documento = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_('Valor do Documento'),
        validators=[MinValueValidator(Decimal("0.01"))]
    )

    especie_documento = models.CharField(
        max_length=2,
        choices=DOCUMENT_SPECIES_CHOICES,
        verbose_name=_('Espécie do Documento'),
        validators=[RegexValidator(r'^\d{2}$')]
    )

    tipo_protesto_negativacao = models.CharField(
        max_length=1,
        choices=PROTEST_TYPE_CHOICES,
        verbose_name=_('Tipo Protesto/Negativação')
    )

    prazo_protesto_negativacao = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name=_('Prazo Protesto/Negativação'),
        validators=[MinValueValidator(5), MaxValueValidator(99)]
    )

    # Optional Fields
    controle_participante = models.CharField(
        max_length=25,
        null=True,
        blank=True,
        verbose_name=_('Controle do Participante')
    )

    pagamento_parcial = models.CharField(
        max_length=1,
        null=True,
        blank=True,
        verbose_name=_('Pagamento Parcial'),
        validators=[RegexValidator(r'^[SN]$')]
    )

    qtde_pagamento_parcial = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name=_('Quantidade Pagamento Parcial'),
        validators=[MaxValueValidator(999)]
    )

    percentual_juros = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name=_('Percentual Juros'),
        validators=[MinValueValidator(
            Decimal("0")), MaxValueValidator(Decimal("99.99"))]
    )

    valor_juros = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name=_('Valor Juros'),
        validators=[MinValueValidator(Decimal("0"))]
    )

    percentual_multa = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name=_('Percentual Multa'),
        validators=[MinValueValidator(
            Decimal("0")), MaxValueValidator(Decimal("99.99"))]
    )

    valor_desconto_1 = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name=_('Valor Desconto 1'),
        validators=[MinValueValidator(Decimal("0"))]
    )

    data_limite_desconto_1 = models.DateField(
        null=True,
        blank=True,
        verbose_name=_('Data Limite Desconto 1')
    )

    valor_abatimento = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name=_('Valor Abatimento'),
        validators=[MinValueValidator(Decimal("0"))]
    )

    # Payer Information (Required)
    codigo_pagador = models.CharField(
        max_length=15,
        verbose_name=_('Código Pagador'),
        validators=[
            RegexValidator(r'^\S+$', message=_('Não são permitidos espaços'))
        ]
    )

    tipo_inscricao_pagador = models.CharField(
        max_length=1,
        choices=REGISTRATION_TYPE_CHOICES,
        verbose_name=_('Tipo Inscrição Pagador')
    )

    inscricao_pagador = models.CharField(
        max_length=14,
        verbose_name=_('Inscrição Pagador'),
        validators=[RegexValidator(r'^\d{11,14}$')]
    )

    nome_pagador = models.CharField(
        max_length=70,
        verbose_name=_('Nome Pagador')
    )

    logradouro_pagador = models.CharField(
        max_length=40,
        verbose_name=_('Logradouro Pagador')
    )

    numero_logradouro_pagador = models.CharField(
        max_length=10,
        verbose_name=_('Número Logradouro Pagador')
    )

    complemento_logradouro_pagador = models.CharField(
        max_length=15,
        null=True,
        blank=True,
        verbose_name=_('Complemento Logradouro Pagador')
    )

    cep_pagador = models.CharField(
        max_length=8,
        verbose_name=_('CEP Pagador'),
        validators=[RegexValidator(r'^\d{8}$')]
    )

    bairro_pagador = models.CharField(
        max_length=40,
        verbose_name=_('Bairro Pagador')
    )

    municipio_pagador = models.CharField(
        max_length=30,
        verbose_name=_('Município Pagador')
    )

    uf_pagador = models.CharField(
        max_length=2,
        verbose_name=_('UF Pagador')
    )

    endereco_eletronico_pagador = models.EmailField(
        max_length=70,
        null=True,
        blank=True,
        verbose_name=_('Email Pagador'),
        validators=[EmailValidator()]
    )

    linhas_mensagem = models.JSONField(
        null=True,
        blank=True,
        verbose_name=_('Linhas Mensagem'),
        default=list
    )

    status_retorno = models.CharField(
        max_length=10,
        null=True,
        verbose_name=_('Status Retorno'),
        choices=STATUS_CHOICES
    )
    descricao = models.CharField(
        max_length=100,
        null=True,
        verbose_name=_('Descrição')
    )

    linha_digitavel = models.CharField(
        max_length=100,
        null=True,
        verbose_name=_('Linha Digitável')
    )
    codigo_barras = models.CharField(
        max_length=100,
        null=True,
        verbose_name=_('Código de Barras')
    )

    id_boleto = models.CharField(
        max_length=100,
        null=True,
        verbose_name=_('ID Boleto')
    )
    created_at = models.DateTimeField(
        auto_now_add=True, verbose_name=_('Criado em'))
    updated_at = models.DateTimeField(
        auto_now=True, verbose_name=_('Atualizado em'))
    is_deleted = models.BooleanField(
        default=False, verbose_name=_('Deletado'))

    class Meta:
        verbose_name = _('Cobrança CobExpress')
        verbose_name_plural = _('Cobranças CobExpress')
        ordering = ['-created_at']

    def clean(self):
        from django.core.exceptions import ValidationError
        from django.utils import timezone

        # Validate data_emissao not in future
        if self.data_emissao and self.data_emissao > timezone.now().date():
            raise ValidationError({
                'data_emissao': _('Data de emissão não pode ser maior que a data atual')
            })

        # Validate data_vencimento after data_emissao
        if self.data_emissao and self.data_vencimento and self.data_vencimento < self.data_emissao:
            raise ValidationError({
                'data_vencimento': _('Data de vencimento deve ser maior ou igual à data de emissão')
            })

        # Validate prazo_protesto_negativacao when required
        if self.tipo_protesto_negativacao in ['1', '2'] and not self.prazo_protesto_negativacao:
            raise ValidationError({
                'prazo_protesto_negativacao': _('Prazo é obrigatório para protesto/negativação')
            })

        # Validate desconto_1 date when value is provided
        if self.valor_desconto_1 and not self.data_limite_desconto_1:
            raise ValidationError({
                'data_limite_desconto_1': _('Data limite é obrigatória quando há valor de desconto')
            })

        # Validate percentual_juros and valor_juros are not both filled
        if self.percentual_juros and self.valor_juros:
            raise ValidationError(
                _('Não é permitido informar percentual e valor de juros simultaneamente')
            )

        # Validate address length
        address_length = len(str(self.logradouro_pagador or '')) + \
            len(str(self.numero_logradouro_pagador or '')) + \
            len(str(self.complemento_logradouro_pagador or ''))
        if address_length > 40:
            raise ValidationError(
                _('O comprimento total do endereço não pode exceder 40 caracteres')
            )

    def __str__(self):
        return f"{self.numero_documento} - {self.nome_pagador}"
