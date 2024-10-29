
from rest_framework import serializers
from assignor.models import ProcedureCategory


class ProcedureCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ProcedureCategory
        fields = '__all__'
