import sys
from pathlib import Path

# Ensure project root is on sys.path so imports like `from config import Config` work
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from config import Config
import py_compile

print('SMS_ENABLED:', Config.SMS_ENABLED)
print('TWILIO_PHONE_NUMBER set:', bool(Config.TWILIO_PHONE_NUMBER))

try:
    from twilio.rest import Client
    print('twilio import: OK')
    try:
        client = Client(Config.TWILIO_ACCOUNT_SID, Config.TWILIO_AUTH_TOKEN)
        print('twilio client init: OK (no network call)')
    except Exception as e:
        print('twilio client init error:', e)
except Exception as e:
    print('twilio import failed:', e)

# Quick syntax check for app.py
try:
    py_compile.compile('app.py', doraise=True)
    print('app.py syntax: OK')
except py_compile.PyCompileError as e:
    print('app.py syntax error:', e)
