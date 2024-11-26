from django.urls import path
from .views import CustomTokenObtainPairView, LogoutView, UserCreateView, UserUpdateView
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
    TokenBlacklistView

)

urlpatterns = [
    path('authentication/token/', CustomTokenObtainPairView.as_view(),
         name='token_obtain_pair'),
    path('authentication/refresh/',
         TokenRefreshView.as_view(), name='token_refresh'),
    path('authentication/token/verify/',
         TokenVerifyView.as_view(), name='token_verify'),
    path('authentication/logout/',
         TokenBlacklistView.as_view(), name='logout'),
    path('users/create/', UserCreateView.as_view(), name='user-create'),
    path('users/update/', UserUpdateView.as_view(), name='user-update'),
]
