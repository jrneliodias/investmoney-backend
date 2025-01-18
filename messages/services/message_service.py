import re

from sendgrid import email
from messages.services.twilio_service import TwilioService
from messages.services.sendgrid_service import SendGridService
from django.conf import settings
from rest_framework import serializers


class MessageService():
    def __init__(self, request, twilio_service=None, sendgrid_service=None):
        self.twilio_service = twilio_service or TwilioService()
        self.sendgrid_service = sendgrid_service or SendGridService()
        self.request = request

    def send_verification_code_sms_to_drawee_person_phone(self, person):
        phone_confirmation_code = person.phone_confirmation_code
        drawee_phone = person.phone

        message_body = self._create_sms_body(
            phone_confirmation_code,
            person_id=person.id
        )
        try:
            return self.twilio_service.send_sms_message(
                body=message_body,
                to=drawee_phone
            )
        except Exception as e:
            raise serializers.ValidationError(
                {"sms_error": f"Failed to send SMS: {str(e)}"})

    def _create_sms_body(self, phone_confirmation_code, person_id):
        if self._is_mobile():
            return f"INVEST MONEY APP: Seu código de confirmação é {phone_confirmation_code}"

        frontend_prod_url = settings.FRONTEND_PROD_URL

        confirmation_url = f"{frontend_prod_url}/drawee/person/{person_id}/confirmation-code"
        sms_body = f"INVEST MONEY APP: Seu código de confirmação é {phone_confirmation_code}. Acesse {confirmation_url} para confirmar seu código."

        return sms_body

    def _is_mobile(self):
        user_agent = self.request.META.get('HTTP_USER_AGENT', '')
        print(user_agent)
        mobile_regex = re.compile(
            r'android|webos|iphone|ipad|ipod|blackberry|iemobile|opera mini|opera mobi|opera mobile',
            re.IGNORECASE
        )
        return bool(mobile_regex.search(user_agent))
    
    def send_credentials_to_user(self, user,user_phone):
        username = user.username
        email = user.email
        password = username[:5]
        try:
            self.twilio_service.send_whatsapp_drawee_login(
                to=user_phone,
                username=username,
                password=password
            )
        except Exception as e:
            raise serializers.ValidationError(
                {"message_error": f"Failed to send whatsapp message: {str(e)}"})
        
        try:
            return self.sendgrid_service.send_email(
                to_email=email,
                subject='TESTE PARA VER A API RODAR',
                html_content='HELLO MUNDO CARALHO'
            )
        except Exception as e:
            raise serializers.ValidationError(
                {"message_error": f"Failed to send email message: {e}"})
        
    
    def send_email_to_user(self, user, user_email):
        username = user.username
        email = user.email
        password = username[:5]
        try:
            return self.sendgrid_service.send_email(
                to=phone,
                username=username,
                password=password
            )
        except Exception as e:
            raise serializers.ValidationError(
                {"message_error": f"Failed to send whatsapp message: {str(e)}"})
        
        
    
