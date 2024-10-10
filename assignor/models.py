from django.db import models

# Create your models here.


class Assignor(models.Model):
    fantasy_name = models.CharField(max_length=255)
    social_reason = models.CharField(max_length=255)
    cnpj = models.CharField(max_length=18, unique=True)
    address = models.ForeignKey(
        'drawee.Address', on_delete=models.CASCADE, related_name='assignor')
    phone = models.CharField(max_length=20)
    email = models.EmailField()

    def __str__(self):
        return self.fantasy_name
