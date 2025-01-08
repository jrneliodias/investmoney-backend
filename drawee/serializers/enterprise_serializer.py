
from django.forms import ValidationError
from rest_framework import serializers
from drawee.models import Enterprise
from drawee.validations import validate_phone_number, validate_cnpj


class EnterpriseSerializer(serializers.ModelSerializer):

    cnpj = serializers.CharField(
        max_length=18,
        validators=[validate_cnpj],
    )

    class Meta:
        model = Enterprise
        fields = '__all__'

    def to_internal_value(self, data):

        if isinstance(data, dict) and 'id' in data and data['id'] is not None:
            if any(key in data for key in ['name', 'email', 'phone', 'cnpj']):
                raise ValidationError(
                    "Enterprise data cannot include id and cnpj, name, email or phone when creating a business."
                )
            try:
                enterprise = Enterprise.objects.get(id=data['id'])
                return enterprise
            except Enterprise.DoesNotExist:
                raise serializers.ValidationError(
                    f"Enterprise with id {data['id']} does not exist."
                )

        return super().to_internal_value(data)

    def validate_cnpj(self, value):
        validate_cnpj(value)
        return value

    def validate_phone(self, value):
        return validate_phone_number(value)
