
from django.db import transaction
from rest_framework import serializers
from assignor.models import Assignor
from drawee.validations import validate_cnpj, validate_email, validate_phone_number
from drawee.models import Address
from drawee.serializers.address_serializer import AddressSerializer
from django.contrib.auth.models import User
from assignor.serializers.assignor_bank_data_serializer import AssignorBankDataSerializer


class AssignorDetailSerializer(serializers.ModelSerializer):
    address = AddressSerializer()
    bank_data = serializers.SerializerMethodField(method_name='get_bank_data')
    user = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        required=False,
        allow_null=True,
    )
    email = serializers.EmailField(
        required=True,
        error_messages={
            'required': 'E-mail é obrigatório.'
        }
    )
    responsible_name = serializers.CharField(
        max_length=128,
        required=True,
        error_messages={
            'required': 'Nome do responsável é obrigatório.'
        }
    )
    responsible_email = serializers.EmailField(
        required=True,
        error_messages={
            'required': 'Email do responsável é obrigatório.'
        }
    )
    responsible_phone = serializers.CharField(
        required=True,
        error_messages={
            'required': 'Telefone do responsável é obrigatório.'
        }
    )

    username = serializers.CharField(
        write_only=True, required=False, allow_null=True)
    password = serializers.CharField(
        write_only=True, required=False, allow_null=True)

    class Meta:
        model = Assignor
        fields = '__all__'
        extra_kwargs = {
            'username': {'write_only': True},
            'password': {'write_only': True},
        }

    def validate_cnpj(self, value):
        return validate_cnpj(value)

    def validate_email(self, value):
        return validate_email(value)

    def validate_phone(self, value):
        return validate_phone_number(value)

    def get_bank_data(self, obj):
        bank_data = obj.bank_data.filter(is_deleted=False)
        if bank_data:
            return AssignorBankDataSerializer(bank_data, many=True).data
        return None

    @transaction.atomic
    def create(self, validated_data):
        address_data = validated_data.pop('address')

        if not address_data:
            raise serializers.ValidationError(
                "Endereço é obrigatório.")
        # Check if address already exists
        address = Address.objects.filter(
            **address_data
        ).first()

    # If not found, create new address
        if not address:
            address = Address.objects.create(**address_data)

        user_fields = ['username', 'password']
        for field in user_fields:
            validated_data.pop(field, None)

        assignor = Assignor.objects.create(
            address=address, **validated_data)
        return assignor

    @transaction.atomic
    def update(self, instance, validated_data):
        address_data = validated_data.pop('address', None)

        for key, value in validated_data.items():
            setattr(instance, key, value)
        instance.save()

        if address_data:
            address_instance = instance.address
            for key, value in address_data.items():
                setattr(address_instance, key, value)
            address_instance.save()
        return instance


class AssignorSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), required=False)

    class Meta:
        model = Assignor
        fields = '__all__'

    def validate_cnpj(self, value):
        return validate_cnpj(value)

    def validate_email(self, value):
        return validate_email(value)

    def validate_phone(self, value):
        return validate_phone_number(value)

    @transaction.atomic
    def create(self, validated_data):
        address_data = validated_data.pop('address')
        address_data = Address.objects.create(**address_data)

        assignor = Assignor.objects.create(
            address=address_data, **validated_data)
        return assignor

    @transaction.atomic
    def update(self, instance, validated_data):
        address_data = validated_data.pop('address', None)

        for key, value in validated_data.items():
            setattr(instance, key, value)
        instance.save()

        if address_data:
            address_instance = instance.address
            for key, value in address_data.items():
                setattr(address_instance, key, value)
            address_instance.save()
        return instance
