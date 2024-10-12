from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import CustomTokenObtainPairSerializer
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken, TokenError


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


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
