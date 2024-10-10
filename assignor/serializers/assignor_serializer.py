from rest_framework import serializers
from assignor.models import Assignor
from drawee.validations import validate_cnpj, validate_email, validate_phone_number


class AssignorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Assignor
        fields = '__all__'

    def validate_cnpj(self, value):
        return validate_cnpj(value)

    def validate_email(self, value):
        return validate_email(value)

    def validate_phone(self, value):
        return validate_phone_number(value)
