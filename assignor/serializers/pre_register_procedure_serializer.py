from rest_framework import serializers
from assignor.models import PreRegisterProcedure
from assignor.serializers.procedure_serializer import ProcedureDetailSerializer


class PreRegisterProcedureDetailsSerializer(serializers.ModelSerializer):
    procedure = ProcedureDetailSerializer()

    class Meta:
        model = PreRegisterProcedure
        fields = ['id', 'procedure', 'quantity']
        read_only_fields = ['id', 'pre_register', 'created_at', 'updated_at']


class PreRegisterProcedureWriteSerializer(serializers.ModelSerializer):

    class Meta:
        model = PreRegisterProcedure
        fields = ['procedure', 'quantity']
        read_only_fields = ['id', 'pre_register', 'created_at', 'updated_at']
