import re

from sendgrid import subject

from messages.services.twilio_service import TwilioService
from messages.services.sendgrid_service import SendGridService
from django.conf import settings
from rest_framework import serializers
import os
from messages.templates.email_template import EMAIL_TEMPLATE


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
        confirmation_sms_header = "INVEST MONEY APP: Seu código de confirmação é "
        confirmation_sms_footer = ". Acesse {} para confirmar seu código."
        if self._is_mobile():
            return f"{confirmation_sms_header}{phone_confirmation_code}"

        frontend_prod_url = settings.FRONTEND_PROD_URL

        confirmation_url = f"{frontend_prod_url}/drawee/person/{person_id}/confirmation-code"
        sms_body = f"{confirmation_sms_header}{phone_confirmation_code}{confirmation_sms_footer.format(confirmation_url)}"

        return sms_body

    def _is_mobile(self):
        user_agent = self.request.META.get('HTTP_USER_AGENT', '')
        print(user_agent)
        mobile_regex = re.compile(
            r'android|webos|iphone|ipad|ipod|blackberry|iemobile|opera mini|opera mobi|opera mobile',
            re.IGNORECASE
        )
        return bool(mobile_regex.search(user_agent))

    def send_credentials_to_user(self, user, user_phone):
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

        html_content = self.build_email_message(username, password)
        subject = 'Bem-vindo ao Invest Money App - Suas credenciais de acesso'
        try:
            return self.sendgrid_service.send_email(
                to_email=email,
                subject=subject,
                html_content=html_content
            )
        except Exception as e:
            raise serializers.ValidationError(
                {"message_error": f"Failed to send email message: {e}"})

    def send_email_to_user(self, user, user_email):
        username = user.username
        email = user.email
        password = username[:5]

        html_content = self.build_email_message(username, password)
        subject = 'Bem-vindo ao Invest Money App - Suas credenciais de acesso'

        try:
            return self.sendgrid_service.send_email(
                to_email=email,
                subject=subject,
                html_content=html_content
            )
        except Exception as e:
            raise serializers.ValidationError(
                {"message_error": f"Failed to send whatsapp message: {str(e)}"})

    def build_email_message(self, username, password):
        logo_url = settings.INVESTMONEY_LOGO_BLACK_PNG_URL
        html_content = EMAIL_TEMPLATE.format(
            logo_url=logo_url, username=username, password=password)
        return html_content
