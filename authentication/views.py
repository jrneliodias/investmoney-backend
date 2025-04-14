from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import CustomTokenObtainPairSerializer
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status, generics
from rest_framework_simplejwt.tokens import RefreshToken, TokenError
from django.contrib.auth.models import User
from .serializers import UserSerializer, UserDetailSerializer
from authentication.permissions import IsAdmin
from django.contrib.auth.models import Group
from django.db import transaction


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer

    def get(self, request, *args, **kwargs):
        try:
            return super().get(request, *args, **kwargs)
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class LogoutView(APIView):
    permission_classes = (IsAuthenticated,)

    def post(self, request):
        # Extract the refresh token from Authorization header
        auth_header = request.headers.get('Authorization')
        if auth_header is None:
            return Response({'detail': 'Authorization header missing'}, status=status.HTTP_400_BAD_REQUEST)

        # Split and check the token type
        token_type, token = auth_header.split(' ')
        if token_type != 'Bearer':
            return Response({'detail': 'Invalid token type'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            refresh_token = RefreshToken(token)
            refresh_token.blacklist()  # Blacklist the token

            return Response({"message": "Successfully logged out."}, status=status.HTTP_200_OK)

        except TokenError as e:
            # Handle invalid or already blacklisted tokens
            return Response({"detail": "Invalid or already blacklisted token."}, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class UserCreateView(generics.ListCreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdmin]  # Anyone can create a new user

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return UserDetailSerializer

        return UserSerializer

    @transaction.atomic
    def perform_create(self, serializer):
        user = serializer.save()
        # Adding the groups information to the response
        serializer = UserSerializer(user)
        self.response_data = serializer.data

    def create(self, request, *args, **kwargs):
        response = super().create(request, *args, **kwargs)
        user = User.objects.get(pk=response.data['id'])
        group_names = user.groups.values_list('name', flat=True)
        response.data['groups'] = list(group_names)
        return Response(response.data, status=status.HTTP_201_CREATED)


class UserUpdateView(generics.RetrieveUpdateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    # Only authenticated users can update their data
    permission_classes = [IsAdmin]
    lookup_field = 'id'

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return UserDetailSerializer

        return UserSerializer

    def update(self, request, *args, **kwargs):
        response = super().update(request, *args, **kwargs)
        user = User.objects.get(pk=response.data['id'])
        group_names = user.groups.values_list('name', flat=True)
        response.data['groups'] = list(group_names)
        return Response(response.data, status=status.HTTP_200_OK)
