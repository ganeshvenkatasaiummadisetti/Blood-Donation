#!/usr/bin/env python3
"""
Test email and SMS sending to diagnose issues.
"""
import sys
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app import app, mail
from flask_mail import Message
from dotenv import load_dotenv

load_dotenv()

def test_email():
    print("Testing email sending...")
    try:
        with app.app_context():
            msg = Message(
                subject="Test Email from LifeFlow",
                recipients=["ganeshummadisetti@gmail.com"],
                body="This is a test email to verify email delivery is working."
            )
            mail.send(msg)
        print("✅ Email sent successfully!")
        return True
    except Exception as e:
        print(f"❌ Email failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_sms():
    print("\nTesting SMS sending...")
    try:
        from twilio.rest import Client
        account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        twilio_phone = os.getenv("TWILIO_PHONE_NUMBER")
        
        if not all([account_sid, auth_token, twilio_phone]):
            print("❌ Twilio credentials not fully configured in .env")
            print(f"  SID: {account_sid}")
            print(f"  TOKEN: {auth_token}")
            print(f"  PHONE: {twilio_phone}")
            return False
        
        client = Client(account_sid, auth_token)
        message = client.messages.create(
            body="Test SMS from LifeFlow Blood Donation App",
            from_=twilio_phone,
            to="+919876543210"  # Replace with a valid test number
        )
        print(f"✅ SMS sent successfully! SID: {message.sid}")
        return True
    except Exception as e:
        print(f"❌ SMS failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("LifeFlow Email & SMS Diagnostic Test")
    print("=" * 50)
    
    email_ok = test_email()
    sms_ok = test_sms()
    
    print("\n" + "=" * 50)
    print("Summary:")
    print(f"  Email: {'✅ OK' if email_ok else '❌ FAILED'}")
    print(f"  SMS:   {'✅ OK' if sms_ok else '❌ FAILED'}")
    print("=" * 50)
