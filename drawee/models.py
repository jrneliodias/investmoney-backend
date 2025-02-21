from django.db import models
from utils.constants.list_of_states import STATES
from utils.constants.document_types import DOCUMENT_TYPES
from utils.constants.issuing_institutions import ISSUING_INSTITUTIONS
from utils.constants.list_of_countries import COUNTRIES
from utils.constants.marital_status import MARITAL_STATUS
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.models import User


class Contract(models.Model):
    operation_code = models.IntegerField()


class PersonalDocument(models.Model):
    type_doc = models.CharField(
        max_length=150,
        choices=DOCUMENT_TYPES,
        verbose_name=_('Documentos Pessoais'),
    )
    identification_number = models.CharField(
        max_length=250, unique=True, verbose_name=_('Número de identificação'))
    issuer_date = models.DateField(
        null=True, verbose_name=_('Data de emissão'))
    issuer_state = models.CharField(
        max_length=50,
        choices=STATES,
        null=True,
        verbose_name=_('Estado de emissão')
    )
    issuing_institution = models.CharField(
        max_length=150,
        choices=ISSUING_INSTITUTIONS,
        null=True,
        verbose_name=_('Instituição de emissão')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    user = models.ForeignKey(
        'Person', on_delete=models.CASCADE, related_name='personal_documents', null=True, verbose_name=_('Pessoa'))
    spouse = models.ForeignKey(
        'Spouse', on_delete=models.CASCADE, related_name='spouse_documents', null=True, verbose_name=_('Cônjuge'))

    class Meta:
        verbose_name = _('Documento Pessoal')
        verbose_name_plural = _('Documentos Pessoais')


class Person(models.Model):
    full_name = models.CharField(
        max_length=250, verbose_name=_('Nome Completo'))
    birth_date = models.DateField(verbose_name=_('Data de Nascimento'))
    birthplace = models.CharField(
        max_length=250,
        verbose_name=_('Naturalidade')
    )
    nationality = models.CharField(
        max_length=100, choices=COUNTRIES, verbose_name=_('Nacionalidade'))
    profession = models.CharField(max_length=100, verbose_name=_('Profissão'))
    income = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name=_('Renda'))
    marital_status = models.CharField(
        max_length=50, choices=MARITAL_STATUS, verbose_name=_('Estado Civil'))
    email_confirmation_code = models.CharField(
        max_length=10, blank=True, null=True, verbose_name=_('Código de confirmação de email'))
    phone_confirmation_code = models.CharField(
        max_length=10, blank=True, null=True, verbose_name=_('Código de confirmação de telefone'))
    is_phone_confirmed = models.BooleanField(
        default=False, verbose_name=_('Telefone confirmado')
    )
    is_email_confirmed = models.BooleanField(
        default=False, verbose_name=_('Email confirmado')
    )
    mother_name = models.CharField(
        max_length=255, verbose_name=_('Nome da Mãe'))
    father_name = models.CharField(
        max_length=255, blank=True, null=True, verbose_name=_('Nome do Pai'))
    additional_phone = models.CharField(
        max_length=13, blank=True, null=True, verbose_name=_('Telefone adicional'))
    phone = models.CharField(max_length=14,
                             verbose_name=_('Telefone'))
    email = models.EmailField(verbose_name=_('E-mail'))
    address = models.ForeignKey(
        'Address', on_delete=models.CASCADE, related_name='residents', verbose_name=_('Endereço')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    business = models.ForeignKey(
        'drawee.business', on_delete=models.SET_NULL, null=True, blank=True, related_name='persons', verbose_name=_('Empregabilidade')
    )

    def __str__(self):
        return self.full_name

    class Meta:
        verbose_name = _('Pessoa')
        verbose_name_plural = _('Pessoas')

    def save(self, *args, **kwargs):
        if not self.phone_confirmation_code:
            self.phone_confirmation_code = self._generate_confirmation_code()
        if not self.email_confirmation_code:
            self.email_confirmation_code = self._generate_confirmation_code()
        super().save(*args, **kwargs)

    @staticmethod
    def _generate_confirmation_code():
        import random
        return str(random.randint(100000, 999999))


class Spouse(models.Model):
    user = models.OneToOneField(
        Person, on_delete=models.CASCADE, related_name='spouse', null=True, blank=True, verbose_name=_('Pessoa'))
    name = models.CharField(max_length=255, verbose_name=_('Nome do Cônjuge'))
    nationality = models.CharField(
        max_length=100, choices=COUNTRIES, verbose_name=_('Nacionalidade'))
    birthplace = models.CharField(
        max_length=250,
        verbose_name=_('Naturalidade')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = _('Cônjuge')
        verbose_name_plural = _('Cônjuges')


class Enterprise(models.Model):
    name = models.CharField(max_length=255, verbose_name=_('Nome'))
    cnpj = models.CharField(max_length=18, unique=True, verbose_name=_('CNPJ'))
    email = models.EmailField(verbose_name=_('E-mail'))
    phone = models.CharField(max_length=20, blank=True,
                             null=True, verbose_name=_('Telefone'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = _('Empresa')
        verbose_name_plural = _('Empresas')


class Business(models.Model):

    enterprise = models.ForeignKey(
        'Enterprise', on_delete=models.CASCADE, related_name='businesses', verbose_name=_('Empresa')
    )
    admission_date = models.DateField(verbose_name=_('Data de Admissão'))
    housing_type = models.CharField(max_length=50, verbose_name=_('Vinculo'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.enterprise.name}"

    class Meta:
        verbose_name = _('Empregabilidade')
        verbose_name_plural = _('Empregabilidades')


class Address(models.Model):
    street = models.CharField(max_length=255, verbose_name=_('Rua'))
    number = models.CharField(max_length=10, verbose_name=_('Número'))
    neighborhood = models.CharField(max_length=100,blank=True, null=True, verbose_name=_('Bairro'))
    complement = models.CharField(max_length=100, blank=True, null=True, verbose_name=_('Complemento'))
    city = models.CharField(max_length=100, verbose_name=_('Cidade'))
    state = models.CharField(
        max_length=2, choices=STATES, verbose_name=_('Estado'))
    country = models.CharField(
        max_length=100, choices=COUNTRIES, verbose_name=_('Pais'))
    postal_code = models.CharField(max_length=20, verbose_name=_('CEP'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.street

    class Meta:
        verbose_name = _('Endereço')
        verbose_name_plural = _('Endereços')


class Drawee(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='drawee_profile', verbose_name=_('Usuário'))
    status = models.CharField(max_length=50, choices=(
        ('pending', 'Pending'), ('accepted', 'Accepted'), ('rejected', 'Rejected')), default='pending', verbose_name=_('Status'))
    person = models.OneToOneField(
        Person, on_delete=models.CASCADE, related_name='drawee', verbose_name=_('Pessoa'))
    assignor = models.ForeignKey(
        'assignor.Assignor', on_delete=models.CASCADE, related_name='drawee', verbose_name=_('Cedente'))

    history_summary = models.ForeignKey(
        'drawee.HistorySummary', null=True, on_delete=models.CASCADE, related_name='drawee', verbose_name=_('Operação'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.person.full_name

    class Meta:
        verbose_name = _('Sacado')
        verbose_name_plural = _('Sacados')


class HistorySummary(models.Model):
    operation_code = models.CharField(
        max_length=100, unique=True, verbose_name=_('Código da Operação'))
    assignor = models.ForeignKey(
        'assignor.Assignor', on_delete=models.CASCADE, related_name='operations', verbose_name=_('Cedente'))

    free_consultations = models.BooleanField(
        default=False, verbose_name=_('Consultas Gratuitas'))
    needs_proofs = models.BooleanField(
        default=False, verbose_name=_('Precisa de Documentos'))
    has_previous_assignor = models.BooleanField(
        default=False, verbose_name=_('Possui Credenciamento Anterior'))
    previous_procedure = models.TextField(
        blank=True, null=True, verbose_name=_('Procedimento Anterior'))
    is_continuous = models.BooleanField(
        default=False, verbose_name=_('Operação Contínua'))
    im_contact = models.CharField(max_length=255,
                                  choices=[
                                      ("email", "Email"),
                                      ("phone", "Phone"),
                                      ("whatsapp", "WhatsApp")
                                  ], default="email", verbose_name=_('Contato IM'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.operation_code

    class Meta:
        verbose_name = _('Operação')
        verbose_name_plural = _('Operações')


class PreRegister(models.Model):
    assignor = models.ForeignKey(
        'assignor.Assignor', on_delete=models.CASCADE, related_name='pre_register', verbose_name=_('Cedente'))
    name = models.CharField(max_length=255, verbose_name=_('Nome'))
    email = models.EmailField(verbose_name=_('E-mail'))
    cpf = models.CharField(max_length=11, unique=True, verbose_name=_('CPF'))
    phone = models.CharField(max_length=13, verbose_name=_('Telefone'))
    register_link = models.CharField(
        max_length=255, verbose_name=_('Link do Cadastro'))
    status = models.CharField(max_length=50, choices=(
        ('pending', 'Pending'), ('registered', 'Registered'), ('rejected', 'Rejected')), default='pending', verbose_name=_('Status'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Pré-cadastro')
        verbose_name_plural = _('Pré-cadastros')

    def __str__(self):
        return self.name
