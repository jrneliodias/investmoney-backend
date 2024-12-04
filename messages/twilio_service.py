from twilio.rest import Client
from django.conf import settings
import logging
import json
logger = logging.getLogger(__name__)


class TwilioService:
    def __init__(self):
        self.account_sid = settings.TWILIO_ACCOUNT_SID
        self.auth_token = settings.TWILIO_AUTH_TOKEN
        self.client = Client(self.account_sid, self.auth_token)
        self.twilio_whatsapp_number = 'whatsapp:+14155238886'
        self.twilio_sms_number = '+14176703588'

    def send_sms_message(self, body: str, to: str, from_: str = "+14176703588"):
        try:
            message = self.client.messages.create(
                body=body,
                from_=from_,
                to=to,

            )
            return {"message_sid": message.sid}
        except Exception as e:
            logger.error(f"Error sending SMS: {e}")
            raise ValueError(f"Error sending SMS: {e}")

    def send_whatsapp_verification_code_message(self, verification_code: str, to: str, from_: str = 'whatsapp:+14155238886'):
        print(from_)
        try:
            content_variables = json.dumps({"1": verification_code})
            message = self.client.messages.create(
                from_=from_,
                content_sid='HX229f5a04fd0510ce1b071852155d3e75',
                content_variables=content_variables,
                to=f"whatsapp:{to}",

            )
            return {"message_sid": message.sid}
        except Exception as e:
            logger.error(f"Error sending WhatsApp message: {e}")
            raise ValueError(f"Error sending WhatsApp message: {e}")
