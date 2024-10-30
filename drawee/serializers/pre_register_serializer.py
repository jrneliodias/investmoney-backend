from rest_framework import serializers
from django.db import transaction
from drawee.validations import validate_phone_number, validate_email
from drawee.models import PreRegister
from assignor.models import Procedure
from drawee.validations import validate_cpf
import uuid
from assignor.serializers.pre_register_procedure_serializer import PreRegisterProcedureDetailsSerializer, PreRegisterProcedureWriteSerializer
from assignor.models import PreRegisterProcedure


class PreRegisterDetailsSerializer(serializers.ModelSerializer):
    procedures = PreRegisterProcedureDetailsSerializer(
        many=True, source='pre_register_procedures')

    class Meta:
        model = PreRegister
        fields = "__all__"


class PreRegisterWriteSerializer(serializers.ModelSerializer):

    procedures = PreRegisterProcedureWriteSerializer(
        many=True, source='pre_register_procedures')

    register_link = serializers.CharField(read_only=True)

    class Meta:
        model = PreRegister
        fields = "__all__"

    def validate_procedures(self, value):
        print('value', value)
        print('type of procedure', type(value[0]['procedure']))
        """ Ensure the procedures are provided and valid. """
        if not value:
            raise serializers.ValidationError(
                'At least one procedure must be provided.')

        procedure_ids = [
            item['procedure'].id for item in value if 'procedure' in item]

        # Get the IDs that exist in the database
        existing_procedures_ids = (
            Procedure.objects
            .filter(id__in=procedure_ids)
            .values_list('id', flat=True)
        )
        # Find th IDS that do noit exist in the database
        missing_ids = set(procedure_ids) - set(existing_procedures_ids)

        if missing_ids:
            raise serializers.ValidationError(
                f'The following procedures ids do not exist: {list(missing_ids)}'
            )
        return value

    def validate_phone(self, value):
        return validate_phone_number(value)

    def validate_email(self, value):
        return validate_email(value)

    def validate_empty_values(self, data):
        return super().validate_empty_values(data)

    def validate_cpf(self, value):
        return validate_cpf(value)

    @transaction.atomic
    def create(self, validated_data):
        validated_data['register_link'] = f"https://example.com/register/{uuid.uuid4()}"
        print('validated_data', validated_data)
        procedures_data = validated_data.pop('pre_register_procedures', [])
        pre_register = PreRegister.objects.create(**validated_data)

        self._create_pre_register_procedures(pre_register, procedures_data)

        return pre_register

    def update(self, instance, validated_data):
        procedures_data = validated_data.pop('pre_register_procedures', [])

        # Update main pre_register fields
        self._update_pre_register_core(instance, validated_data)

        # Update related models
        self._update_pre_register_procedures(instance, procedures_data)

        return instance

    def _update_pre_register_procedures(self, pre_register, procedures_data):
        """Update or create PreRegisterProcedure instances for the PreRegister."""
        # Get current procedures related to the pre_register
        existing_procedures = {
            proc.id: proc for proc in pre_register.pre_register_procedures.all()}
        incoming_procedures = {proc_data.get(
            'id'): proc_data for proc_data in procedures_data}

        # Update or create procedures
        for procedure_id, procedure_data in incoming_procedures.items():
            if procedure_id and procedure_id in existing_procedures:
                # Update existing procedure
                procedure_instance = existing_procedures[procedure_id]
                procedure_instance.quantity = procedure_data.get(
                    'quantity', procedure_instance.quantity)
                procedure_instance.procedure = procedure_data.get(
                    'procedure', procedure_instance.procedure)
                procedure_instance.save()
            else:
                # Create new procedure
                PreRegisterProcedure.objects.create(
                    pre_register=pre_register, **procedure_data)

        # Delete procedures that are no longer provided in the incoming data
        procedure_ids_to_keep = [proc_data.get(
            'id') for proc_data in procedures_data if proc_data.get('id')]
        procedures_to_delete = [proc for proc_id, proc in existing_procedures.items(
        ) if proc_id not in procedure_ids_to_keep]
        for procedure in procedures_to_delete:
            procedure.delete()

    def _update_pre_register_core(self, instance, validated_data):
        instance.name = validated_data.get('name', instance.name)
        instance.email = validated_data.get('email', instance.email)
        instance.phone = validated_data.get('phone', instance.phone)
        instance.cpf = validated_data.get('cpf', instance.cpf)
        instance.status = validated_data.get('status', instance.status)
        instance.save()

    def _create_pre_register_procedures(self, pre_register, procedures_data):
        for procedure_data in procedures_data:
            quantity = procedure_data.get('quantity', None)
            procedure = procedure_data.get('procedure', None)
            if not quantity:
                raise serializers.ValidationError(
                    'All procedures must have a quantity.'
                )

            PreRegisterProcedure.objects.create(
                pre_register=pre_register,
                quantity=quantity,
                procedure=procedure
            )
