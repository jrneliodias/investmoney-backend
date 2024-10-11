from rest_framework import serializers
from drawee.validations import validate_phone_number, validate_email
from drawee.models import PreRegister
from drawee.validations import validate_cpf
import uuid


class PreRegisterSerializer(serializers.ModelSerializer):
    register_link = serializers.CharField(read_only=True)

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

    def create(self, validated_data):
        validated_data['register_link'] = f"https://example.com/register/{uuid.uuid4()}"
        return super().create(validated_data)
