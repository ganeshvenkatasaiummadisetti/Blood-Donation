import sys
from pathlib import Path
import os

# ensure project root in path
project_root = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(project_root))

from config import Config

if len(sys.argv) < 2:
    print("Usage: python send_test_sms.py <E.164-phone-number> [message]")
    sys.exit(2)

to_number = sys.argv[1]
message_text = sys.argv[2] if len(sys.argv) > 2 else "Test: 🚨 This is a LifeFlow SMS test. Reply if you receive it."

if not Config.SMS_ENABLED:
    print("SMS_ENABLED is False in config. Aborting.")
    sys.exit(1)

try:
    from twilio.rest import Client
except Exception as e:
    print("twilio import failed:", e)
    sys.exit(1)

client = Client(Config.TWILIO_ACCOUNT_SID, Config.TWILIO_AUTH_TOKEN)
try:
    msg = client.messages.create(body=message_text, from_=Config.TWILIO_PHONE_NUMBER, to=to_number)
    print('Message sent. SID:', msg.sid)
    print('Status:', msg.status)
except Exception as e:
    print('Send failed:', e)
    sys.exit(1)
