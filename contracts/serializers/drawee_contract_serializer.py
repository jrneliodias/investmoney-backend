from rest_framework import serializers
from drawee.models import Drawee
from assignor.models import Assignor
from contracts.models import DraweeSelfieContract, DraweeContract, DraweeSimulation
from utils.enums.drawee_contract_status import DraweeContractStatus
from assignor.serializers.assignor_serializer import AssignorSerializer
from drawee.serializers.drawee_serializer import DraweePersonDetailSerializer


class DraweeContractSerializer(serializers.ModelSerializer):
    drawee = serializers.PrimaryKeyRelatedField(
        queryset=Drawee.objects.all(), required=False, allow_null=True)
    assignor = serializers.PrimaryKeyRelatedField(
        queryset=Assignor.objects.all(), required=False, allow_null=True)
    drawee_simulation = serializers.PrimaryKeyRelatedField(
        queryset=DraweeSimulation.objects.all(), required=False, allow_null=True)
    drawee_selfie_contract = serializers.PrimaryKeyRelatedField(
        queryset=DraweeSelfieContract.objects.all(), required=False, allow_null=True)
    total_amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    downpayment = serializers.DecimalField(max_digits=10, decimal_places=2)
    installment_number = serializers.IntegerField()
    installment_value = serializers.DecimalField(
        max_digits=10, decimal_places=2)
    due_day = serializers.IntegerField()
    status = serializers.ChoiceField(
        choices=DraweeContractStatus.choices(), default=DraweeContractStatus.PENDING)

    class Meta:
        model = DraweeContract
        fields = ['id', 'drawee', 'assignor', 'drawee_simulation', 'drawee_selfie_contract',
                  'total_amount', 'downpayment', 'installment_number', 'installment_value', 'due_day', 'status']
        read_only_fields = ['created_at', 'updated_at', 'is_deleted']


class DraweeContractDetailSerializer(serializers.ModelSerializer):
    drawee = DraweePersonDetailSerializer(required=False, allow_null=True)
    assignor = AssignorSerializer(required=False, allow_null=True)

    drawee_simulation = serializers.PrimaryKeyRelatedField(
        queryset=DraweeSimulation.objects.all(), required=False, allow_null=True)
    drawee_selfie_contract = serializers.PrimaryKeyRelatedField(
        queryset=DraweeSelfieContract.objects.all(), required=False, allow_null=True)
    total_amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    downpayment = serializers.DecimalField(max_digits=10, decimal_places=2)
    installment_number = serializers.IntegerField()
    installment_value = serializers.DecimalField(
        max_digits=10, decimal_places=2)
    due_day = serializers.IntegerField()
    status = serializers.ChoiceField(
        choices=DraweeContractStatus.choices(), default=DraweeContractStatus.PENDING)

    class Meta:
        model = DraweeContract
        fields = ['id', 'drawee', 'assignor', 'drawee_simulation', 'drawee_selfie_contract',
                  'total_amount', 'downpayment', 'installment_number', 'installment_value', 'due_day', 'status']
        read_only_fields = ['created_at', 'updated_at', 'is_deleted']
