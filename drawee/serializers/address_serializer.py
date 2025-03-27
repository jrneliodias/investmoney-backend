from rest_framework import serializers
from drawee.validations import validate_cep
from drawee.models import Address


class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = '__all__'

    def validate_postal_code(self, value):
        return validate_cep(value)

    def create(self, validated_data):
        address, created = Address.objects.get_or_create(
            street=validated_data.get('street'),
            number=validated_data.get('number'),
            complement=validated_data.get('complement', ''),
            neighborhood=validated_data.get('neighborhood'),
            city=validated_data.get('city'),
            state=validated_data.get('state'),
            postal_code=validated_data.get('postal_code'),
            country=validated_data.get('country', 'Brasil'),
        )
        return address
