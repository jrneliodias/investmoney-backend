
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

    def validate(self, data):
        """
        Perform custom validation based on the `type_doc` field.
        If the document type is CPF, validate the `identification_number` field as CPF.
        """
        type_doc = data.get('type_doc')

        # If type_doc is 'RG', ensure issuer_date, issuer_state, and issuing_institution are not null
        if type_doc == 'RG':
            if not data.get('issuer_date'):
                raise serializers.ValidationError({
                    'issuer_date': 'Issuer date is required for RG.'
                })
            if not data.get('issuer_state'):
                raise serializers.ValidationError({
                    'issuer_state': 'Issuer state is required for RG.'
                })
            if not data.get('issuing_institution'):
                raise serializers.ValidationError({
                    'issuing_institution': 'Issuing institution is required for RG.'
                })
        else:
            # For non-RG documents, set issuer fields to null if they are not provided
            data['issuer_date'] = data.get('issuer_date', None)
            data['issuer_state'] = data.get('issuer_state', None)
            data['issuing_institution'] = data.get('issuing_institution', None)

        # Check if the document type is CPF and validate CPF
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
