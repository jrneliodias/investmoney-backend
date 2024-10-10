from rest_framework import serializers
from drawee.validations import validate_phone_number, validate_email
from drawee.models import PreRegister
from drawee.validations import validate_cpf


class PreRegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = PreRegister
        fields = '__all__'

    def validate_phone(self, value):
        return validate_phone_number(value)

    def validate_email(self, value):
        return validate_email(value)

    def validate_empty_values(self, data):
        return super().validate_empty_values(data)

    def validate_cpf(self, value):
        return validate_cpf(value)
