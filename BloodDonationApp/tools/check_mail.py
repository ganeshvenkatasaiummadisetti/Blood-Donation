import sys
from pathlib import Path
# ensure project import path
project_root = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(project_root))

from config import Config
import smtplib

print('Mail config:')
print(' MAIL_SERVER:', Config.MAIL_SERVER)
print(' MAIL_PORT:', Config.MAIL_PORT)
print(' MAIL_USERNAME set:', bool(Config.MAIL_USERNAME))

if not Config.MAIL_USERNAME or not Config.MAIL_PASSWORD:
    print('\nERROR: MAIL_USERNAME or MAIL_PASSWORD not set in .env')
    sys.exit(2)

try:
    server = smtplib.SMTP(Config.MAIL_SERVER, Config.MAIL_PORT, timeout=10)
    print(' Connected to SMTP server')
    if Config.MAIL_USE_TLS:
        server.starttls()
        print(' STARTTLS succeeded')
    try:
        server.login(Config.MAIL_USERNAME, Config.MAIL_PASSWORD)
        print(' Login succeeded')
    except smtplib.SMTPAuthenticationError as e:
        print(' Login failed: SMTPAuthenticationError')
        print(' Details:', e)
    except Exception as e:
        print(' Login failed:', e)
    finally:
        try:
            server.quit()
        except Exception:
            pass
except Exception as e:
    print('Unable to connect to SMTP server or timeout:', e)
    sys.exit(1)
