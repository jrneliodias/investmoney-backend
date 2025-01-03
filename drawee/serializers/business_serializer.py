
from rest_framework import serializers
from drawee.models import Business
from drawee.serializers.enterprise_serializer import EnterpriseSerializer

from django.utils import timezone


class BusinessSerializer(serializers.ModelSerializer):
    enterprise = EnterpriseSerializer(required=False, allow_null=True)
    person = serializers.PrimaryKeyRelatedField(
        queryset=Business.objects.all(), required=False, allow_null=True)

    class Meta:
        model = Business
        fields = '__all__'

    def validate_admission_date(self, value):
        today = timezone.now().date()
        if value > today:
            raise serializers.ValidationError(
                "Admission date cannot be in the future.")
        return value
