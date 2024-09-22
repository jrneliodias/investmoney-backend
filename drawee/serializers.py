

from rest_framework import serializers
from .models import Drawee

class DraweeSerializer(serializers.ModelSerializer):
  class Meta:
        model = Drawee
        fields = '__all__'
