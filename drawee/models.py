from django.db import models
from utils.constants.list_of_states import STATES
from utils.constants.document_types import DOCUMENT_TYPES
from utils.constants.issuing_institutions import ISSUING_INSTITUTIONS
from utils.constants.list_of_countries import COUNTRIES


class Contract(models.Model):
    operation_code = models.IntegerField()


class PersonalDocument (models.Model):
    type_doc = models.CharField(
        max_length=150,
        choices=DOCUMENT_TYPES
    )
    identification = models.CharField(max_length=250, unique=True)
    document_issuer = models.CharField(max_length=250)
    issuer_date = models.DateField()
    issuer_state = models.CharField(
        max_length=50,
        choices=STATES
    )
    issuing_institution = models.CharField(
        max_length=150,
        choices=ISSUING_INSTITUTIONS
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
        choices=COUNTRIES
    )
    nationality = models.CharField(max_length=100)
    age = models.IntegerField()
    profession = models.CharField(max_length=100)
    income = models.DecimalField(max_digits=10, decimal_places=2)
    marital_status = models.CharField(max_length=50)
    email_confirmation_code = models.CharField(
        max_length=10, blank=True, null=True)
    phone_confirmation_code = models.CharField(
        max_length=10, blank=True, null=True)
    mother_name = models.CharField(max_length=255,)
    father_name = models.CharField(max_length=255, blank=True, null=True)
    additional_phone = models.CharField(max_length=11, blank=True, null=True)
    phone = models.CharField(max_length=11, default='')
    email = models.EmailField()

    def __str__(self):
        return self.name


class Spouse(models.Model):
    user = models.OneToOneField(
        Person, on_delete=models.CASCADE, related_name='spouse')
    name = models.CharField(max_length=255)
    nacionality = models.CharField(max_length=100)
    birthplace = models.CharField(
        max_length=250
    )

    def __str__(self):
        return self.name


class Business(models.Model):
    person = models.ForeignKey(
        Person, on_delete=models.CASCADE, related_name='business')
    employer_name = models.CharField(max_length=255)
    cnpj = models.CharField(max_length=18, blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    admission_date = models.DateField()
    residence_time = models.IntegerField(
        help_text="Time in residence in years")
    housing_type = models.CharField(max_length=50)

    def __str__(self):
        return self.employer_name


class Address(models.Model):
    person = models.ForeignKey(
        Person, on_delete=models.CASCADE, related_name='addresses')
    address_line = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=2)
    country = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)

    def __str__(self):
        return self.address_line


class Operation(models.Model):
    operation_code = models.CharField(max_length=100, unique=True)
    person = models.ForeignKey(
        Person, on_delete=models.CASCADE, related_name='operations')
    assignor = models.CharField(max_length=255)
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
        return self.code


class Drawee(models.Model):
    person = models.ForeignKey(
        Person, on_delete=models.CASCADE, related_name='drawees')
