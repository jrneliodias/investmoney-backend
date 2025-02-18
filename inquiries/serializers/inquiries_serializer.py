from rest_framework import serializers
from inquiries.models.inquiries import ConsultaDetalheNegativo

class ConsultaDetalheNegativoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConsultaDetalheNegativo
        fields = '__all__'
