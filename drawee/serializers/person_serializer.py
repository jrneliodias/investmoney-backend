
from django.db import transaction
from rest_framework import serializers
from drawee.models import Person, Spouse, Business, Address, PersonalDocument
from drawee.validations import validate_phone_number, validate_CPF_and_RG_is_present
from . import PersonalDocumentSerializer, SpouseSerializer, BusinessSerializer, AddressSerializer
from datetime import datetime


class PersonSerializer(serializers.ModelSerializer):

    spouse = SpouseSerializer(required=False, allow_null=True)
    business = BusinessSerializer(many=True)
    address = AddressSerializer()
    personal_documents = PersonalDocumentSerializer(many=True)

    def validate_phone(self, value):
        return validate_phone_number(value)

    def validate_personal_documents(self, value):
        request_method = self.context.get('request').method

        if request_method == 'POST':
            return validate_CPF_and_RG_is_present(value)
        return value

    class Meta:
        model = Person
        fields = '__all__'

    @transaction.atomic
    def create(self, validated_data):

        spouse_data = validated_data.pop('spouse', None)
        business_data = validated_data.pop('business', [])
        addresses_data = validated_data.pop('address', None)
        personal_documents_data = validated_data.pop('personal_documents', [])

        address = Address.objects.create(**addresses_data)

        # Create Person
        person = Person.objects.create(address=address, **validated_data
                                       )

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

        return person

    @transaction.atomic
    def update(self, instance, validated_data):
        # Update the Person instance fields
        spouse_data = validated_data.pop('spouse', None)
        business_data = validated_data.pop('business', [])
        addresses_data = validated_data.pop('address', [])
        personal_documents_data = validated_data.pop('personal_documents', [])

        instance.full_name = validated_data.get(
            'full_name', instance.full_name)
        instance.email = validated_data.get('email', instance.email)
        instance.phone = validated_data.get('phone', instance.phone)
        instance.birth_date = validated_data.get(
            'birth_date', instance.birth_date)
        instance.birthplace = validated_data.get(
            'birthplace', instance.birthplace)
        instance.nationality = validated_data.get(
            'nationality', instance.nationality)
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
                    spouse=spouse, defaults=document_data)

        # Update or create Employment instances
        for employment_data in business_data:
            Business.objects.update_or_create(
                person=instance, defaults=employment_data)

        # Update or create Address instances
        if addresses_data:
            if instance.address:
                for key, value in addresses_data.items():
                    setattr(instance.address, key, value)
                instance.address.save()
            else:
                new_address = Address.objects.create(**addresses_data)
                instance.address = new_address
                instance.save()

        # Update or create Personal Documents for the Person
        for document_data in personal_documents_data:
            type_doc = document_data.get('type_doc')

        # Update or create based on the 'type_doc' and 'user'
            PersonalDocument.objects.update_or_create(
                user=instance,
                type_doc=type_doc,  # Ensure we match the type of document
                defaults=document_data  # Update the rest of the fields
            )

        return instance
