#!/usr/bin/env python3
"""
Test script: POST a new donor to /api/register_donor and verify DB row.
"""
import json
import sys
import time
import random
import urllib.request
import urllib.error
import mysql.connector

API_URL = "http://127.0.0.1:5000/api/register_donor"
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Ganesh@03",
    "database": "lifeflow_db",
}


def post_donor(payload):
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(API_URL, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.read().decode('utf-8'), resp.getcode()
    except urllib.error.HTTPError as e:
        return e.read().decode('utf-8'), e.code
    except Exception as e:
        return str(e), None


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
    email = f"testuser{ts}{uid}@example.com"
    phone = f"+9199{random.randint(10000000,99999999)}"
    payload = {
        "name": "Test User",
        "blood": "O+",
        "city": "TestCity",
        "email": email,
        "phone": phone,
        "password": "secret123",
    }

    print("Posting to API:", payload)
    body, code = post_donor(payload)
    print("API response code:", code)
    print("API response body:", body)

    if code and 200 <= code < 300:
        print("Checking DB for inserted donor...")
        row = check_db(email)
        if row:
            print("DB row:", row)
            pwd = row[4]
            if pwd and pwd != payload["password"]:
                print("Password appears hashed/stored differently (good).")
            else:
                print("Warning: password stored in DB equals plain password.")
        else:
            print("No DB row found for email", email)
    else:
        print("API call failed; not checking DB.")


if __name__ == '__main__':
    main()
