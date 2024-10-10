from django.db import models
from utils.constants.list_of_states import STATES
from utils.constants.document_types import DOCUMENT_TYPES
from utils.constants.issuing_institutions import ISSUING_INSTITUTIONS
from utils.constants.list_of_countries import COUNTRIES
from utils.constants.marital_status import MARITAL_STATUS


class Contract(models.Model):
    operation_code = models.IntegerField()


class PersonalDocument(models.Model):
    type_doc = models.CharField(
        max_length=150,
        choices=DOCUMENT_TYPES
    )
    identification_number = models.CharField(max_length=250, unique=True)
    issuer_date = models.DateField(null=True)
    issuer_state = models.CharField(
        max_length=50,
        choices=STATES,
        null=True
    )
    issuing_institution = models.CharField(
        max_length=150,
        choices=ISSUING_INSTITUTIONS,
        null=True
    )

    user = models.ForeignKey(
        'Person', on_delete=models.CASCADE, related_name='personal_documents', null=True)
    spouse = models.ForeignKey(
        'Spouse', on_delete=models.CASCADE, related_name='spouse_documents', null=True)


class Person(models.Model):
    full_name = models.CharField(max_length=250)
    birth_date = models.DateField()
    birthplace = models.CharField(
        max_length=250,
    )
    nationality = models.CharField(max_length=100, choices=COUNTRIES)
    profession = models.CharField(max_length=100)
    income = models.DecimalField(max_digits=10, decimal_places=2)
    marital_status = models.CharField(max_length=50, choices=MARITAL_STATUS)
    email_confirmation_code = models.CharField(
        max_length=10, blank=True, null=True)
    phone_confirmation_code = models.CharField(
        max_length=10, blank=True, null=True)
    mother_name = models.CharField(max_length=255,)
    father_name = models.CharField(max_length=255, blank=True, null=True)
    additional_phone = models.CharField(max_length=11, blank=True, null=True)
    phone = models.CharField(max_length=11, default='')
    email = models.EmailField()
    address = models.ForeignKey(
        'Address', on_delete=models.CASCADE, related_name='residents'
    )

    def __str__(self):
        return self.full_name


class Spouse(models.Model):
    user = models.OneToOneField(
        Person, on_delete=models.CASCADE, related_name='spouse', null=True, blank=True)
    name = models.CharField(max_length=255)
    nationality = models.CharField(max_length=100, choices=COUNTRIES)
    birthplace = models.CharField(
        max_length=250
    )

    def __str__(self):
        return self.name


class Business(models.Model):
    person = models.ForeignKey(
        Person, on_delete=models.CASCADE, related_name='business')
    employer_name = models.CharField(max_length=255)
    cnpj = models.CharField(max_length=18)
    phone = models.CharField(max_length=20, blank=True, null=True)
    admission_date = models.DateField()
    housing_type = models.CharField(max_length=50)

    def __str__(self):
        return self.employer_name


class Address(models.Model):
    street = models.CharField(max_length=255)
    number = models.CharField(max_length=10)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=2, choices=STATES)
    country = models.CharField(max_length=100, choices=COUNTRIES)
    postal_code = models.CharField(max_length=20)

    def __str__(self):
        return self.street


class Drawee(models.Model):
    status = models.CharField(max_length=50, choices=(
        ('pending', 'Pending'), ('accepted', 'Accepted'), ('rejected', 'Rejected')), default='pending')
    person = models.OneToOneField(
        Person, on_delete=models.CASCADE, related_name='drawee')
    assignor = models.ForeignKey(
        'assignor.Assignor', on_delete=models.CASCADE, related_name='drawee')
    pre_register = models.OneToOneField(
        'PreRegister', on_delete=models.CASCADE, related_name='drawee', db_column='pre_register_id')
    operation = models.ForeignKey(
        'Operation', on_delete=models.CASCADE, related_name='drawee')

    def __str__(self):
        return self.person.full_name


class Operation(models.Model):
    operation_code = models.CharField(max_length=100, unique=True)
    assignor = models.ForeignKey(
        'assignor.Assignor', on_delete=models.CASCADE, related_name='operations')

    free_consultations = models.BooleanField(default=False)
    needs_proofs = models.BooleanField(default=False)
    has_previous_assignor = models.BooleanField(default=False)
    previous_procedure = models.TextField(blank=True, null=True)
    is_continuous = models.BooleanField(default=False)
    im_contact = models.CharField(max_length=255,
                                  choices=[
                                      ("email", "Email"),
                                      ("phone", "Phone"),
                                      ("whatsapp", "WhatsApp")
                                  ])

    def __str__(self):
        return self.operation_code


class PreRegister(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField()
    cpf = models.CharField(max_length=11, unique=True)
    phone = models.CharField(max_length=11)
    register_link = models.CharField(max_length=255)
    status = models.CharField(max_length=50, choices=(
        ('pending', 'Pending'), ('registred', 'Registred'), ('rejected', 'Rejected')), default='pending')
