#!/usr/bin/env python3
"""
Run final smoke checks using Flask test client and direct DB queries.

Checks performed:
 - GET /register and /donor-login render (status 200)
 - Register a donor, then attempt duplicate registration -> expect error
 - Login with registered donor -> expect success
 - Check that emails, phone_numbers, notifications tables exist
"""
import os
import sys
import time
import random
import json
import mysql.connector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app import app

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Ganesh@03',
    'database': 'lifeflow_db'
}


def check_get(client, path):
    r = client.get(path)
    print(f'GET {path} ->', r.status_code)
    return r.status_code


def register_client(client, payload):
    return client.post('/api/register_donor', json=payload)


def login_client(client, email, password):
    return client.post('/donor-login', data={'email': email, 'password': password}, follow_redirects=True)


def check_tables():
    conn = mysql.connector.connect(**DB_CONFIG)
    cur = conn.cursor()
    tables = {}
    for t in ('emails','phone_numbers','notifications'):
        try:
            cur.execute(f'SELECT COUNT(*) FROM {t}')
            cnt = cur.fetchone()[0]
            tables[t] = cnt
        except Exception as e:
            tables[t] = f'ERROR: {e}'
    cur.close()
    conn.close()
    return tables


def main():
    app.testing = True
    client = app.test_client()

    # 1) Render checks
    print('Template render checks:')
    check_get(client, '/register')
    check_get(client, '/donor-login')

    # 2) Register a donor
    ts = int(time.time())
    email = f'finalcheck{ts}{random.randint(100,999)}@example.com'
    phone = f'+9199{random.randint(10000000,99999999)}'
    payload = {'name':'Final Check','blood':'B+','city':'CheckCity','email':email,'phone':phone,'password':'finalpass'}

    print('\nRegistering donor...')
    r1 = register_client(client, payload)
    print('First register status:', r1.status_code, 'body:', r1.get_json())

    print('Attempt duplicate registration...')
    r2 = register_client(client, payload)
    print('Second register status:', r2.status_code, 'body:', r2.get_json())

    # 3) Login test
    print('\nLogin test:')
    rlogin = login_client(client, email, 'finalpass')
    print('Login POST status:', rlogin.status_code)
    if b'Welcome' in rlogin.data or b'Welcome' in (rlogin.get_data() or b''):
        print('Login seems successful (Welcome found)')
    else:
        print('Login response length:', len(rlogin.data))

    # 4) DB table checks
    print('\nDB table counts:')
    tbls = check_tables()
    for k,v in tbls.items():
        print(f' - {k}: {v}')


if __name__ == '__main__':
    main()
