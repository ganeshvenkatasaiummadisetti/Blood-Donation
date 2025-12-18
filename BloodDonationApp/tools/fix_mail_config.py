#!/usr/bin/env python3
"""
Script to test email sending after adding sender configuration.
"""
import sys
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from dotenv import load_dotenv
load_dotenv()

# Update config first
print("Updating config.py with MAIL_DEFAULT_SENDER...")
config_file = os.path.join(ROOT, 'config.py')
with open(config_file, 'r') as f:
    config_content = f.read()

if 'MAIL_DEFAULT_SENDER' not in config_content:
    config_content = config_content.replace(
        '    MAIL_PASSWORD = os.getenv("MAIL_PASS")',
        '    MAIL_PASSWORD = os.getenv("MAIL_PASS")\n    MAIL_DEFAULT_SENDER = os.getenv("MAIL_USER", "noreply@lifeflow.com")'
    )
    with open(config_file, 'w') as f:
        f.write(config_content)
    print("✅ config.py updated")
else:
    print("✅ config.py already has MAIL_DEFAULT_SENDER")

# Update app.py to include sender in Message()
print("Updating app.py Message() calls with sender parameter...")
app_file = os.path.join(ROOT, 'app.py')
with open(app_file, 'r') as f:
    app_content = f.read()

old_message = '''                msg = Message(
                    f"Emergency Blood Request: {title}",
                    recipients=[email],
                    body=f"Blood group {blood} needed urgently in {city}. Contact: {contact}\\n\\n{description}"
                )'''

new_message = '''                msg = Message(
                    f"Emergency Blood Request: {title}",
                    recipients=[email],
                    sender=app.config.get('MAIL_DEFAULT_SENDER'),
                    body=f"Blood group {blood} needed urgently in {city}. Contact: {contact}\\n\\n{description}"
                )'''

if old_message in app_content:
    app_content = app_content.replace(old_message, new_message)
    with open(app_file, 'w') as f:
        f.write(app_content)
    print("✅ app.py Message() updated with sender parameter")
else:
    print("⚠️  Could not find Message() call to update (may already be updated)")

print("\nNow testing email sending...")
from app import app, mail
from flask_mail import Message

try:
    with app.app_context():
        test_msg = Message(
            subject="Test from LifeFlow",
            recipients=[os.getenv("MAIL_USER")],
            sender=app.config.get('MAIL_DEFAULT_SENDER'),
            body="This is a test email to verify email is working."
        )
        mail.send(test_msg)
    print("✅ Test email sent successfully!")
except Exception as e:
    print(f"❌ Test email failed: {e}")
