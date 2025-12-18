#!/usr/bin/env python3
"""
Print the `donors` table schema to verify `password` column exists.
"""
import mysql.connector
import sys

HOST = "localhost"
USER = "root"
PASSWORD = "Ganesh@03"
DATABASE = "lifeflow_db"

def main():
    try:
        conn = mysql.connector.connect(host=HOST, user=USER, password=PASSWORD, database=DATABASE)
        cur = conn.cursor()
        cur.execute("DESCRIBE donors")
        rows = cur.fetchall()
        print("donors table schema:")
        for r in rows:
            print(r)
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()
