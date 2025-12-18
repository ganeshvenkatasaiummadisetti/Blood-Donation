#!/usr/bin/env python3
"""
Use Flask test client to POST to /api/register_donor internally (no network).
"""
import time
import random
import json
import sys
import os

# Ensure project root is on sys.path so we can import app
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app import app
import mysql.connector

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Ganesh@03",
    "database": "lifeflow_db",
}


def check_db(email):
    conn = mysql.connector.connect(**DB_CONFIG)
    cur = conn.cursor()
    cur.execute("SELECT id, name, email, phone, password FROM donors WHERE email=%s", (email,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row


def main():
    ts = int(time.time())
    uid = random.randint(1000,9999)
    email = f"testclient{ts}{uid}@example.com"
    phone = f"+9199{random.randint(10000000,99999999)}"
    payload = {
        "name": "Client Test",
        "blood": "A+",
        "city": "ClientCity",
        "email": email,
        "phone": phone,
        "password": "clientpass",
    }

    app.testing = True
    client = app.test_client()
    resp = client.post('/api/register_donor', json=payload)
    print('Response status:', resp.status_code)
    try:
        print('Response JSON:', resp.get_json())
    except Exception:
        print('Response data:', resp.data)

    if 200 <= resp.status_code < 300:
        row = check_db(email)
        print('DB row:', row)
        if row:
            pwd = row[4]
            if pwd and pwd != payload['password']:
                print('Password stored hashed (ok)')
            else:
                print('Password appears plaintext (problem)')


if __name__ == '__main__':
    main()
