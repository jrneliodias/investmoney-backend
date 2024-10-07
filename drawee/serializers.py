
from django.db import transaction
from rest_framework import serializers
from .models import Person, Spouse, Business, Address, PersonalDocument
from .validations import validate_phone_number, validate_cpf, validate_cnpj, validate_cep, validate_CPF_and_RG_is_present
from utils.constants.list_of_states import STATES
from utils.constants.document_types import DOCUMENT_TYPES
from utils.constants.issuing_institutions import ISSUING_INSTITUTIONS
from django.utils import timezone


class PersonalDocumentSerializer(serializers.ModelSerializer):
    user_id = serializers.IntegerField(source='user.id', read_only=True)
    spouse_id = serializers.IntegerField(source='spouse.id', read_only=True)

    class Meta:
        model = PersonalDocument
        fields = ['id', 'type_doc', 'identification_number',
                  'issuer_date', 'issuer_state', 'issuing_institution', 'user_id', 'spouse_id']

    def validate(self, data):
        """
        Perform custom validation based on the `type_doc` field.
        If the document type is CPF, validate the `identification_number` field as CPF.
        """
        type_doc = data.get('type_doc')
        identification_number = data.get('identification_number')

        # Check if the document type is CPF
        if type_doc == 'CPF':
            validate_cpf(identification_number)

        return data

    def validate_issuer_state(self, value):
        """
        Custom validation for issuer_state to ensure it's a valid choice from list_of_states.
        """

        valid_states = [state[0] for state in STATES]
        if value not in valid_states:
            raise serializers.ValidationError(f"{value} is not a valid state.")
        return value

    def validate_issuing_institution(self, value):
        """
        Custom validation for issuing_institution to ensure it's a valid choice from list_of_states.
        """

        valid_is_institution = [is_institution[0]
                                for is_institution in ISSUING_INSTITUTIONS]
        if value not in valid_is_institution:
            raise serializers.ValidationError(
                f"{value} is not a valid issuing institution.")
        return value

    def validate_type_doc(self, value):
        """
        Custom validation for type_doc to ensure it's a valid choice from list_of_states.
        """

        valid_document_types = [document_type[0]
                                for document_type in DOCUMENT_TYPES]
        if value not in valid_document_types:
            raise serializers.ValidationError(
                f"{value} is not a valid document type.")
        return value

    def validate_issuer_date(self, value):
        """
        Custom validation for issuer_date to ensure it's a valid date (not in the future).
        """
        today = timezone.now().date()
        if value > today:
            raise serializers.ValidationError(
                f"{value} is not a valid date. Issuer date cannot be in the future.")
        return value


class SpouseSerializer(serializers.ModelSerializer):
    spouse_documents = PersonalDocumentSerializer(many=True)

    class Meta:
        model = Spouse
        exclude = ['user']


class BusinessSerializer(serializers.ModelSerializer):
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


class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        exclude = ['person']

    def validate_postal_code(self, value):
        return validate_cep(value)


class PersonSerializer(serializers.ModelSerializer):

    spouse = SpouseSerializer(required=False)
    business = BusinessSerializer(many=True)
    addresses = AddressSerializer(many=True)
    personal_documents = PersonalDocumentSerializer(many=True)

    def validate_phone(self, value):
        return validate_phone_number(value)

    def validate_personal_documents(self, value):
        return validate_CPF_and_RG_is_present(value)

    class Meta:
        model = Person
        fields = '__all__'

    @transaction.atomic
    def create(self, validated_data):

        spouse_data = validated_data.pop('spouse', None)
        business_data = validated_data.pop('business', [])
        addresses_data = validated_data.pop('addresses', [])
        personal_documents_data = validated_data.pop('personal_documents', [])

        # Create Person
        person = Person.objects.create(**validated_data)

        if spouse_data:
            spouse_documents_data = spouse_data.pop('spouse_documents', [])
            spouse = Spouse.objects.create(user=person, **spouse_data)
            for document_data in spouse_documents_data:
                PersonalDocument.objects.create(
                    user=person, spouse=spouse, **document_data)

        for document_data in personal_documents_data:
            PersonalDocument.objects.create(user=person, **document_data)

        for employment_data in business_data:
            Business.objects.create(person=person, **employment_data)

        for address_data in addresses_data:
            Address.objects.create(person=person, **address_data)

        return person

    @transaction.atomic
    def update(self, instance, validated_data):
        # Update the Person instance fields
        spouse_data = validated_data.pop('spouse', None)
        employments_data = validated_data.pop('employments', [])
        addresses_data = validated_data.pop('addresses', [])
        personal_documents_data = validated_data.pop('personal_documents', [])

        instance.full_name = validated_data.get(
            'full_name', instance.full_name)
        instance.birth_date = validated_data.get(
            'birth_date', instance.birth_date)
        instance.birthplace = validated_data.get(
            'birthplace', instance.birthplace)
        instance.nationality = validated_data.get(
            'nationality', instance.nationality)
        instance.age = validated_data.get('age', instance.age)
        instance.profession = validated_data.get(
            'profession', instance.profession)
        instance.income = validated_data.get('income', instance.income)
        instance.marital_status = validated_data.get(
            'marital_status', instance.marital_status)
        instance.email_confirmation_code = validated_data.get(
            'email_confirmation_code', instance.email_confirmation_code)
        instance.phone_confirmation_code = validated_data.get(
            'phone_confirmation_code', instance.phone_confirmation_code)
        instance.mother_name = validated_data.get(
            'mother_name', instance.mother_name)
        instance.father_name = validated_data.get(
            'father_name', instance.father_name)
        instance.additional_phone = validated_data.get(
            'additional_phone', instance.additional_phone)
        instance.save()

        # Update or create the Spouse instance
        if spouse_data:
            spouse, created = Spouse.objects.update_or_create(
                user=instance, defaults=spouse_data)
            spouse_documents_data = spouse_data.pop('spouse_documents', [])
            for document_data in spouse_documents_data:
                PersonalDocument.objects.update_or_create(
                    spouse=spouse, user=instance, defaults=document_data)

        # Update or create Employment instances
        for employment_data in employments_data:
            Business.objects.update_or_create(
                person=instance, defaults=employment_data)

        # Update or create Address instances
        for address_data in addresses_data:
            Address.objects.update_or_create(
                person=instance, defaults=address_data)

        # Update or create Personal Documents for the Person
        for document_data in personal_documents_data:
            PersonalDocument.objects.update_or_create(
                user=instance, defaults=document_data)

        return instance
