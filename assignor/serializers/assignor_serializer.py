from rest_framework import serializers
from assignor.models import Assignor


class AssignorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Assignor
        fields = '__all__'
