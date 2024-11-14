
from rest_framework import serializers
from assignor.models import Procedure
from assignor.serializers import AssignorSerializer
from assignor.serializers.procedure_category_serializer import ProcedureCategorySerializer


class ProcedureDetailSerializer(serializers.ModelSerializer):
    category = ProcedureCategorySerializer()
    assignor = AssignorSerializer()

    class Meta:
        model = Procedure
        fields = '__all__'

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "O preço não pode ser negativo!")
        return value


class ProcedureSerializer(serializers.ModelSerializer):

    class Meta:
        model = Procedure
        fields = '__all__'

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "O preço não pode ser negativo!")
        return value
