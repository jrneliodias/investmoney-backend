
from django.db import transaction
from rest_framework import serializers
from drawee.models import Person, Spouse, Business, Address, PersonalDocument
from drawee.validations import validate_phone_number, validate_CPF_and_RG_is_present
from . import PersonalDocumentSerializer, SpouseSerializer, BusinessSerializer, AddressSerializer
from datetime import datetime
from rest_framework.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from django.db import IntegrityError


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
        read_only_fields = [
            'created_at',
            'updated_at',
            'email_confirmation_code',
            'phone_confirmation_code',
            'is_email_confirmed',
            'is_phone_confirmed'
        ]

    @transaction.atomic
    def create(self, validated_data):

        try:

            spouse_data = validated_data.pop('spouse', None)
            business_data = validated_data.pop('business', [])
            addresses_data = validated_data.pop('address', None)
            personal_documents_data = validated_data.pop(
                'personal_documents', [])

            address = Address.objects.create(**addresses_data)

            # Create Person
            person = Person.objects.create(address=address, **validated_data
                                           )

            if spouse_data:
                spouse_documents_data = spouse_data.pop('spouse_documents', [])
                spouse = Spouse.objects.create(user=person, **spouse_data)
                for document_data in spouse_documents_data:
                    PersonalDocument.objects.create(
                        spouse=spouse, **document_data)

            for document_data in personal_documents_data:
                PersonalDocument.objects.create(user=person, **document_data)

            for employment_data in business_data:
                Business.objects.create(person=person, **employment_data)

        except IntegrityError as e:
            error_message = str(e)
            if 'duplicate key value violates unique constraint' in error_message:

                detail = (
                    error_message
                    .split('\nDETAIL: ')[-1]
                    if '\n' in error_message
                    else error_message
                )
                # Raise a custom response with a meaningful error message
                raise serializers.ValidationError(
                    {'error': detail})
            raise ValidationError(
                _('An unexpected error occurred while creating the person.'))

        return person

    @transaction.atomic
    def update(self, instance, validated_data):
        spouse_documents_data = []

        # Extract related data
        spouse_data = validated_data.pop('spouse', None)
        business_data = validated_data.pop('business', [])
        addresses_data = validated_data.pop('address', [])
        personal_documents_data = validated_data.pop('personal_documents', [])

        # Update main person fields
        self._update_person(instance, validated_data)

        # Update related models
        self._update_business(instance, business_data)
        self._update_address(instance, addresses_data)
        self._update_personal_documents(instance, personal_documents_data)

        if spouse_data:
            spouse_documents_data = spouse_data.pop('spouse_documents', [])

        self._update_spouse_documents(instance, spouse_documents_data)

        self._update_spouse(instance, spouse_data)

        return instance

    def _update_person(self, instance, validated_data):
        """Update the Person fields."""
        fields = [
            'full_name', 'email', 'phone', 'birth_date', 'birthplace',
            'nationality', 'profession', 'income', 'marital_status',
            'email_confirmation_code', 'phone_confirmation_code',
            'mother_name', 'father_name', 'additional_phone'
        ]

        for field in fields:
            new_value = validated_data.get(field, None)
            current_value = getattr(instance, field, None)

            if new_value and new_value != current_value:
                setattr(instance, field, new_value)

        instance.save()

    def _update_spouse(self, instance, spouse_data):
        """Update or create the Spouse instance."""
        if spouse_data:
            spouse, created = Spouse.objects.update_or_create(
                user=instance, defaults=spouse_data)

    def _update_business(self, instance, business_data):
        """Update or create Employment instances."""
        for employment_data in business_data:
            cnpj = employment_data.get('cnpj', None)

            if not cnpj:
                Business.objects.update_or_create(
                    person=instance,
                    defaults=employment_data
                )
                continue
           # Try to retrieve the existing business with matching CNPJ for the person
            business, created = Business.objects.get_or_create(
                person=instance, defaults=employment_data)

            # If business already exists, check if CNPJ matches
            if business.cnpj == cnpj:
                # Update only other fields
                employment_data.pop('cnpj', None)

            # Update or create with the current employment data
            Business.objects.update_or_create(
                person=instance, defaults=employment_data)

    def _update_address(self, instance, addresses_data):
        """Update or create Address instance."""
        if addresses_data:
            if instance.address:
                for key, value in addresses_data.items():
                    setattr(instance.address, key, value)
                instance.address.save()
            else:
                new_address = Address.objects.create(**addresses_data)
                instance.address = new_address
                instance.save()

    def _update_personal_documents(self, instance, personal_documents_data):
        """Update or create Personal Documents for the Person."""
        for document_data in personal_documents_data:
            document_id = document_data.get('id')
            type_doc = document_data.get('type_doc')
            identification_number = document_data.pop(
                'identification_number', None)

            if not document_id:
                raise serializers.ValidationError(
                    f"Missing document ID for document type {type_doc}"
                )

            try:
                personal_document = PersonalDocument.objects.get(
                    user=instance,
                    id=document_id
                )
                if (type_doc and type_doc != personal_document.type_doc):
                    raise serializers.ValidationError(
                        f"Cannot change document type from {personal_document.type_doc} to {type_doc}"
                    )

                if (identification_number and identification_number != personal_document.identification_number):
                    setattr(personal_document, 'identification_number',
                            identification_number)

                for key, value in document_data.items():
                    setattr(personal_document, key, value)

                personal_document.save()

            except PersonalDocument.DoesNotExist:
                raise serializers.ValidationError(
                    f"PersonalDocument with id {document_id} does not exist.")

    def _update_spouse_documents(self, instance, spouse_documents_data):

        if not spouse_documents_data:
            return

        user_spouse = Spouse.objects.get(user=instance)

        """Update or create Personal Documents for the Person."""
        for document_data in spouse_documents_data:
            document_id = document_data.get('id')

        if not document_id:
            # If no document ID is provided, create a new document for the spouse
            PersonalDocument.objects.create(
                spouse=user_spouse,  # Associate the spouse instance
                **document_data  # Include other document data
            )
        else:
            try:
                # If document ID exists, try to find and update the document
                personal_document = PersonalDocument.objects.get(
                    spouse=user_spouse,
                    id=document_id
                )
                # Update fields on the existing document
                for key, value in document_data.items():
                    if value:
                        setattr(personal_document, key, value)
                personal_document.save()

            except PersonalDocument.DoesNotExist:
                raise serializers.ValidationError(
                    f"PersonalDocument with id {document_id} does not exist.")
