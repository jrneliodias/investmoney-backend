from twilio.rest import Client
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class TwilioService:
    def __init__(self):
        self.account_sid = settings.TWILIO_ACCOUNT_SID
        self.auth_token = settings.TWILIO_AUTH_TOKEN
        self.client = Client(self.account_sid, self.auth_token)

    def send_sms_message(self, body: str, from_: str, to: str):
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
