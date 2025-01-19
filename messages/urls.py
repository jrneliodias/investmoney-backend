from django.urls import path
from .views import *

urlpatterns = [
    path('messages/sms/send/', SendSmsMessageView.as_view(),
         name='send-sms-message'
         ),
    path('messages/whatsapp/send-verification-code/',
         SendWhatsappVerificationCodeMessageView.as_view(),
         name='send-whatsapp-verification-code-message'
         ),
    path('messages/whatsapp/send-drawee-login/',
         SendWhatsappDraweeLoginView.as_view(),
         name='send-whatsapp-drawee-login'
         ),
    path('messages/caller-id/register/',
         RegisterCallerIdView.as_view(),
         name='register-caller-id'),
    path(
        'messages/sms/resend-verification-code/',
        ResendSmsVerificationCodeMessageView.as_view(),
        name='resend-sms-verification-code-message'
    ),
    path(
        'messages/whatsapp/resend-drawee-login/',
        ResendWhatsappDraweeLoginView.as_view(),
        name='resend-whatsapp-drawee-login'
    ),
    path(
        'messages/email/send/',
        SendEmailView.as_view(),
        name='send-email'
    ),
    path(
        'messages/email/resend-drawee-login/',
        ResendEmailDraweeLoginView.as_view(),
        name='resend-email-drawee-login'
    )

]
