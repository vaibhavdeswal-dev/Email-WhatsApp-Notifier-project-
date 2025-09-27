# Uses IMAP (Internet Message Access Protocol) to connect to Gmail.

# Requires App Password (since Google blocks normal password logins for IMAP

# email access
IMAP_SERVER = "imap.gmail.com"
IMAP_PORT = 993
EMAIL_USER = "*********@gmail.com"
EMAIL_PASS = "************ "

# These are required to send WhatsApp messages using Twilio API.
# Twilio / WhatsApp settings
TWILIO_ACCOUNT_SID = "AC************************"
TWILIO_AUTH_TOKEN = "e************************"
WHATSAPP_FROM = "whatsapp:+14155238886"    # Twilio sandbox “from”
WHATSAPP_TO = "whatsapp:+91 0000000000"    # your WhatsApp number
