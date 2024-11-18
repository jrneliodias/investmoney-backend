from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)

        # Add custom claims like the username
        data['username'] = self.user.username
        group_names = list(self.user.groups.values_list('name', flat=True))
        data['groups'] = group_names

        return data
