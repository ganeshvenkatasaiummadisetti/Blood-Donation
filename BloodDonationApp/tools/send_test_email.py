from pathlib import Path
import sys
# ensure project root on path
project_root = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(project_root))

from config import Config
import smtplib
from email.message import EmailMessage

recipient = Config.MAIL_USERNAME  # send to self by default
subject = "LifeFlow Test Email"
body = "This is a test email from LifeFlow app. If you receive this, SMTP is working."

print('Using SMTP server:', Config.MAIL_SERVER, Config.MAIL_PORT)
print('From/To:', Config.MAIL_USERNAME)

if not Config.MAIL_USERNAME or not Config.MAIL_PASSWORD:
    print('ERROR: MAIL_USERNAME or MAIL_PASSWORD not set in .env')
    sys.exit(2)

msg = EmailMessage()
msg['Subject'] = subject
msg['From'] = Config.MAIL_USERNAME
msg['To'] = recipient
msg.set_content(body)

try:
    server = smtplib.SMTP(Config.MAIL_SERVER, Config.MAIL_PORT, timeout=10)
    if Config.MAIL_USE_TLS:
        server.starttls()
    server.login(Config.MAIL_USERNAME, Config.MAIL_PASSWORD)
    server.send_message(msg)
    server.quit()
    print('Test email sent successfully to', recipient)
except smtplib.SMTPAuthenticationError as e:
    print('SMTP Authentication failed:', e)
    sys.exit(1)
except Exception as e:
    print('Failed to send email:', e)
    sys.exit(1)
