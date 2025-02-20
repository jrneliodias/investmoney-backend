from rest_framework import serializers

class DraweeInstallmentsSerializer(serializers.Serializer):
    downpayment = serializers.DecimalField(max_digits=10, decimal_places=2, allow_null=True)
    original_amount = serializers.DecimalField(max_digits=10, decimal_places=2)