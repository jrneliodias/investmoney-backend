
from rest_framework import serializers
from drawee.models import Business
from drawee.validations import validate_phone_number, validate_cnpj

from django.utils import timezone


class BusinessSerializer(serializers.ModelSerializer):

    cnpj = serializers.CharField(
        max_length=18,
        validators=[validate_cnpj],
    )

    class Meta:
        model = Business

        exclude = ['person']

    def validate_cnpj(self, value):
        validate_cnpj(value)
        return value

    def validate_phone(self, value):
        return validate_phone_number(value)

    def validate_admission_date(self, value):
        today = timezone.now().date()
        if value > today:
            raise serializers.ValidationError(
                "Admission date cannot be in the future.")
        return value
