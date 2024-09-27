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
    identification = models.CharField(max_length=250)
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

    # assignor = models.ForeignKey(
    #   'Person',
    #   on_delete=models.CASCADE
    # )


class Person(models.Model):
    full_name = models.CharField(max_length=250)
    birth_data = models.DateField()
    Birthplace = models.CharField(
      max_length=250,
      choices=COUNTRIES
    )

class Drawee(models.Model):
    email = models.EmailField()
    phone = models.CharField(max_length=15)
