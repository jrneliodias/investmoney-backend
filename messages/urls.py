from django.urls import path
from .views import *

urlpatterns = [
    path('messages/sms/send/', SendSmsMessageView.as_view(),
         name='send-sms-message'),
    path('messages/whatsapp/send-verification-code/',
         SendWhatsappVerificationCodeMessageView.as_view(), name='send-whatsapp-verification-code-message'),
    path('messages/caller-id/register/', RegisterCallerIdView.as_view(),
         name='register-caller-id'),
]
