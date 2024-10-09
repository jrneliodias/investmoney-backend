from rest_framework import serializers
from drawee.validations import validate_cep
from drawee.models import Address


class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        exclude = ['person']

    def validate_postal_code(self, value):
        return validate_cep(value)
