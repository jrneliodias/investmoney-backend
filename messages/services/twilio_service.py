import re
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
        self.twilio_whatsapp_number = 'whatsapp:+554199743398'
        self.twilio_sms_number = '+14176703588'

    def send_sms_message(self, body: str, to: str, from_: str = "+14176703588"):
        if not to.startswith("+55"):
            to = f"+55{to}"

        try:
            message = self.client.messages.create(
                body=body,
                from_=from_,
                to=to,

            )
            return {
                "message_sid": message.sid,
                "body": message.body,
                "status": message.status,
                "error_code": message.error_code,
                "error_message": message.error_message,
                "date_sent": message.date_sent,
                "date_updated": message.date_updated,
            }
        except Exception as e:
            logger.error(f"Error sending SMS: {e}")
            raise ValueError(f"Error sending SMS: {e}")

    def send_whatsapp_verification_code_message(self, verification_code: str, to: str, from_: str = 'whatsapp:+14155238886'):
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

    def send_whatsapp_drawee_login(
        self,
        username: str,
        password: str,
        to: str,
        from_: str = 'whatsapp:+554199743398',
        content_sid: str = 'HXa2ca94a4d9ae8edfb036b0c106aee6d2'
    ):
        # Remove the proxy number 9 from the phone number
        if len(to) == 11 and to[2] == '9':
            to = to[:2] + to[3:]

        try:
            content_variables = json.dumps({"1": username, "2": password})
            _to = f"whatsapp:+55{to}"
            message = self.client.messages.create(
                from_=from_,
                content_sid=content_sid,
                content_variables=content_variables,
                to=_to,

            )
            return {
                "message_sid": message.sid,
                "status": message.status,
                "error_code": message.error_code,
                "error_message": message.error_message,
                "date_sent": message.date_sent,
                "date_updated": message.date_updated,
                "price": message.price,
                "price_unit": message.price_unit

            }
        except Exception as e:
            logger.error(f"Error sending WhatsApp message: {e}")
            raise ValueError(f"Error sending WhatsApp message: {e}")

    def validation_phone_number(self, phone_number: str, friendly_name: str):

        try:
            validation_request = self.client.validation_requests.create(
                friendly_name=friendly_name,
                phone_number=phone_number
            )

            return {
                "account_sid": validation_request.account_sid,
                "friendly_name": validation_request.friendly_name,
                "phone_number": validation_request.phone_number,
                "validation_code": validation_request.validation_code
            }

        except Exception as e:
            logger.error(f"Error create valid number: {e}")
            raise ValueError(f"Error create valid number: {e}")
