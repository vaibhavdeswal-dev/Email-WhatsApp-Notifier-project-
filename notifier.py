# notifier.py

from twilio.rest import Client
import settings


# Uses Twilio REST API client.

# Sends a WhatsApp message with the given body text.

# Returns a unique message SID (like a delivery ID).

def send_whatsapp_message(body: str):
    client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
    message = client.messages.create(
        from_=settings.WHATSAPP_FROM,
        to=settings.WHATSAPP_TO,
        body=body
    )
    print("Sent WhatsApp message, SID:", message.sid)



