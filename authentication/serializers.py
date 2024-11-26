from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth.models import User
from rest_framework import serializers


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)

        # Add custom claims like the username
        data['username'] = self.user.username
        group_names = list(self.user.groups.values_list('name', flat=True))
        data['groups'] = group_names

        return data


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        # Specify fields you want to serialize
        fields = ['id', 'username']
