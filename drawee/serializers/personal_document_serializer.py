
from rest_framework import serializers
from drawee.models import PersonalDocument
from drawee.validations import validate_cpf
from utils.constants.list_of_states import STATES
from utils.constants.document_types import DOCUMENT_TYPES
from utils.constants.issuing_institutions import ISSUING_INSTITUTIONS
from django.utils import timezone
from django.db import IntegrityError
from rest_framework.exceptions import ValidationError


class PersonalDocumentSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(required=False)
    user_id = serializers.IntegerField(source='user.id', read_only=True)
    spouse_id = serializers.IntegerField(source='spouse.id', read_only=True)

    class Meta:
        model = PersonalDocument
        fields = ['id', 'type_doc', 'identification_number',
                  'issuer_date', 'issuer_state', 'issuing_institution', 'user_id', 'spouse_id']

    # Allow issuer_date, issuer_state, and issuing_institution to be null
    issuer_date = serializers.DateField(allow_null=True, required=False)
    issuer_state = serializers.CharField(allow_null=True, required=False)
    issuing_institution = serializers.CharField(
        allow_null=True, required=False)
    identification_number = serializers.CharField(required=True)

    def update(self, instance, validated_data):
        """
        Custom update method that bypasses unique constraint errors if the document
        being updated already has the same identification_number.
        """
        identification_number = validated_data.get(
            'identification_number', None)

        # If the identification_number exists and is different, apply it
        if identification_number and instance.identification_number != identification_number:
            instance.identification_number = identification_number

        # Update other fields
        instance.type_doc = validated_data.get('type_doc', instance.type_doc)
        instance.issuer_date = validated_data.get(
            'issuer_date', instance.issuer_date)
        instance.issuer_state = validated_data.get(
            'issuer_state', instance.issuer_state)
        instance.issuing_institution = validated_data.get(
            'issuing_institution', instance.issuing_institution)

        instance.save()
        return instance

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({"request": self.request})  # Pass request in context
        return context

    def validate(self, data):
        """
        Perform custom validation based on the `type_doc` field.
        If the document type is CPF, validate the `identification_number` field as CPF.
        """
        type_doc = data.get('type_doc')

        # If type_doc is 'RG', ensure issuer_date, issuer_state, and issuing_institution are not null
        request_method = self.context.get(
            'request').method if 'request' in self.context else None

        def validate_rg_fields():
            """Validate the required fields for RG documents."""
            required_fields = {
                'issuer_date': 'Issuer date is required for RG.',
                'issuer_state': 'Issuer state is required for RG.',
                'issuing_institution': 'Issuing institution is required for RG.'
            }
            # Check for missing required fields and raise validation error
            errors = {field: message for field,
                      message in required_fields.items() if not data.get(field)}
            if errors:
                raise serializers.ValidationError(errors)

        def handle_issuer_fields():
            """Ensure issuer fields are set to None if they are not provided."""
            data['issuer_date'] = data.get('issuer_date', None)
            data['issuer_state'] = data.get('issuer_state', None)
            data['issuing_institution'] = data.get('issuing_institution', None)

        # Handle RG validation for POST requests
        if request_method == 'POST' and type_doc == 'RG':
            validate_rg_fields()
        else:
            handle_issuer_fields()

        # Handle CPF validation
        if type_doc == 'CPF':
            identification_number = data.get('identification_number')
            validate_cpf(identification_number)  # Custom CPF validation
        return data

    def validate_issuer_state(self, value):
        """
        Custom validation for issuer_state to ensure it's a valid choice from list_of_states.
        """
        if value is None:
            return value

        valid_states = [state[0] for state in STATES]
        if value not in valid_states:
            raise serializers.ValidationError(f"{value} is not a valid state.")
        return value

    def validate_issuing_institution(self, value):
        """
        Custom validation for issuing_institution to ensure it's a valid choice from list_of_states.
        """
        if value is None:
            return value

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
        if value is None:
            return value

        today = timezone.now().date()
        if value > today:
            raise serializers.ValidationError(
                f"{value} is not a valid date. Issuer date cannot be in the future.")
        return value

    def create(self, validated_data):
        """
        Custom create method that checks for unique constraints during creation.
        """
        try:
            return PersonalDocument.objects.create(**validated_data)
        except IntegrityError as e:
            raise ValidationError(
                {"detail": "A document with the same identification number already exists."})

    def update(self, instance, validated_data):
        """
        Custom update method that bypasses unique constraint errors if the document
        being updated already has the same identification_number.
        """
        identification_number = validated_data.get(
            'identification_number', None)

        # If the identification_number exists and is different, apply it
        if identification_number and instance.identification_number != identification_number:
            instance.identification_number = identification_number

        # Update other fields
        instance.type_doc = validated_data.get('type_doc', instance.type_doc)
        instance.issuer_date = validated_data.get(
            'issuer_date', instance.issuer_date)
        instance.issuer_state = validated_data.get(
            'issuer_state', instance.issuer_state)
        instance.issuing_institution = validated_data.get(
            'issuing_institution', instance.issuing_institution)

        instance.save()
        return instance
