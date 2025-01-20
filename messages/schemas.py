from drf_yasg import openapi

SEND_SMS_MESSAGE_DOC = {
    "operation_description": "Send an SMS message to a specified phone number.",
    "request_body": openapi.Schema(
        type=openapi.TYPE_OBJECT,
        required=["to", "body"],
        properties={
            "to": openapi.Schema(
                type=openapi.TYPE_STRING,
                description="The recipient's phone number."
            ),
            "body": openapi.Schema(
                type=openapi.TYPE_STRING,
                description="The content of the SMS message."
            ),
            "from": openapi.Schema(
                type=openapi.TYPE_STRING,
                description="The sender's phone number (optional)."
            )
        }
    ),
    "responses": {
        200: openapi.Response(
            description="SMS successfully sent.",
            examples={
                "application/json": {
                    "sid": "SMxxxxxxxxxxxxxxxxxx",
                    "status": "sent",
                    "to": "+5511999999999"
                }
            }
        ),
        400: "Bad Request"
    }
}

RESEND_SMS_VERIFICATION_CODE_DOC = {
    "operation_description": "Resend SMS verification code to the user's phone number associated with a given person_id.",
    "request_body": openapi.Schema(
        type=openapi.TYPE_OBJECT,
        required=["person_id", "body"],
        properties={
            "person_id": openapi.Schema(
                type=openapi.TYPE_INTEGER,
                description="ID of the person."
            ),

        }
    ),
    "responses": {
        200: openapi.Response(
            description="SMS verification code successfully sent.",
            examples={
                "application/json": {
                    "message_sid": "SM9e8afe6423e2396fd874a08b6dbbabd1",
                    "body": "INVEST MONEY APP: Seu código de confirmação é 842914",
                    "status": "queued",
                    "error_code": None,
                    "error_message": None,
                    "date_sent": None,
                    "date_updated": "2024-12-11T03:05:43Z"
                }
            }
        ),
        400: "Bad Request"
    }
}

SEND_WHATSAPP_VERIFICATION_CODE_DOC = {
    "operation_description": "Send a WhatsApp verification code message to a specified phone number.",
    "request_body": openapi.Schema(
        type=openapi.TYPE_OBJECT,
        required=["to", "verification_code"],
        properties={
            "to": openapi.Schema(
                type=openapi.TYPE_STRING,
                description="The recipient's WhatsApp-enabled phone number."
            ),
            "verification_code": openapi.Schema(
                type=openapi.TYPE_STRING,
                description="The verification code to send."
            ),
            "from": openapi.Schema(
                type=openapi.TYPE_STRING,
                description="The sender's WhatsApp number (optional)."
            )
        }
    ),
    "responses": {
        200: openapi.Response(
            description="WhatsApp verification code successfully sent.",
            examples={
                "application/json": {
                    "sid": "SMxxxxxxxxxxxxxxxxxx",
                    "status": "sent",
                    "to": "whatsapp:+5511999999999"
                }
            }
        ),
        400: "Bad Request"
    }
}

SEND_WHATSAPP_DRAWEE_LOGIN_DOC = {
    "operation_description": "Send WhatsApp message with login details (username and password) to a specified phone number.",
    "request_body": openapi.Schema(
        type=openapi.TYPE_OBJECT,
        required=["to", "username", "password"],
        properties={
            "to": openapi.Schema(
                type=openapi.TYPE_STRING,
                description="The recipient's WhatsApp-enabled phone number."
            ),
            "username": openapi.Schema(
                type=openapi.TYPE_STRING,
                description="Drawee username."
            ),
            "password": openapi.Schema(
                type=openapi.TYPE_STRING,
                description="Drawee password."
            )
        }
    ),
    "responses": {
        200: openapi.Response(
            description="WhatsApp login details successfully sent.",
            examples={
                "application/json": {
                    "sid": "SMxxxxxxxxxxxxxxxxxx",
                    "status": "sent",
                    "to": "whatsapp:+5511999999999"
                }
            }
        ),
        400: "Bad Request"
    }
}


RESEND_WHATSAPP_DRAWEE_LOGIN_DOC = {
    "operation_description": "Resend WhatsApp message with login details (username and password) to a specified phone number.",
    "request_body": openapi.Schema(
        type=openapi.TYPE_OBJECT,
        required=["pre_register_id", "body"],
        properties={
            "pre_register_id": openapi.Schema(
                type=openapi.TYPE_INTEGER,
                description="Pre RegisterID."
            ),

        }
    ),
    "responses": {
        200: openapi.Response(
            description="WhatsApp message successfully sent.",
            examples={
                "application/json": {
                    "message_sid": "SM9e8afe6423e2396fd874a08b6dbbabd1",
                    "body": "INVEST MONEY APP: Seu código de confirmação é 842914",
                    "status": "queued",
                    "error_code": None,
                    "error_message": None,
                    "date_sent": None,
                    "date_updated": "2024-12-11T03:05:43Z"
                }
            }
        ),
        400: "Bad Request"
    }
}

REGISTER_CALLER_ID_DOC = {
    "operation_description": "Register a caller ID with Twilio by providing a phone number and a friendly name.",
    "request_body": openapi.Schema(
        type=openapi.TYPE_OBJECT,
        required=["phone_number", "friendly_name"],
        properties={
            "phone_number": openapi.Schema(
                type=openapi.TYPE_STRING,
                description="The phone number to register."
            ),
            "friendly_name": openapi.Schema(
                type=openapi.TYPE_STRING,
                description="A friendly name for this number."
            )
        }
    ),
    "responses": {
        200: openapi.Response(
            description="Caller ID successfully registered.",
            examples={
                "application/json": {
                    "validation_code": "123456",
                    "phone_number": "+5511999999999",
                    "friendly_name": "My Company Line"
                }
            }
        ),
        400: "Bad Request"
    }
}

SEND_EMAIL_DOC = {
    "operation_description": "Send an email using SendGrid.",
    "request_body": openapi.Schema(
        type=openapi.TYPE_OBJECT,
        required=["from_email", "to_email", "subject", "html_content"],
        properties={
            "from_email": openapi.Schema(
                type=openapi.TYPE_STRING,
                description="The sender's email address."
            ),
            "to_email": openapi.Schema(
                type=openapi.TYPE_STRING,
                description="The recipient's email address."
            ),
            "subject": openapi.Schema(
                type=openapi.TYPE_STRING,
                description="The subject of the email."
            ),
            "html_content": openapi.Schema(
                type=openapi.TYPE_STRING,
                description="The HTML content of the email."
            )
        }
    ),
    "responses": {
        200: openapi.Response(
            description="Email sent successfully.",
            examples={
                "application/json": {
                    "message": "Email sent successfully"
                }
            }
        ),
        400: "Missing parameters"
    }
}
