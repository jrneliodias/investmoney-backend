from django.urls import path
from .views import *

urlpatterns = [
    path('messages/sms/send/', SendSmsMessageView.as_view(),
         name='send-sms-message'),
]
