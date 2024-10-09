from rest_framework import serializers
from drawee.validations import validate_phone_number, validate_email
from drawee.models import PreRegister


class PreRegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = PreRegister
        fields = '__all__'

    def validate_phone(self, value):
        return validate_phone_number(value)

    def validate_email(self, value):
        return validate_email(value)
