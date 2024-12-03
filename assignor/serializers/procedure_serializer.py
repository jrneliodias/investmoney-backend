
from rest_framework import serializers
from assignor.models import Procedure, Assignor


class ProcedureDetailSerializer(serializers.ModelSerializer):
    from assignor.serializers.assignor_serializer import AssignorSerializer
    from assignor.serializers.procedure_category_serializer import ProcedureCategorySerializer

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
    assignor = serializers.PrimaryKeyRelatedField(
        queryset=Assignor.objects.all(),
        required=False,
        allow_null=True
    )

    class Meta:
        model = Procedure
        fields = '__all__'

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "O preço não pode ser negativo!")
        return value

    def validate_assignor(self, value):
        user = self.context.get('request').user

        if user.is_superuser or user.groups.filter(name='admin').exists():
            return value

        if not Assignor.objects.filter(user=user, id=value.id).exists():
            raise serializers.ValidationError(
                "O cedente não pertence ao usuário logado!"
            )

        return value
