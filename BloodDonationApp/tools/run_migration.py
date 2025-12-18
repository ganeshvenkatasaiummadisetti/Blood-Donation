#!/usr/bin/env python3
"""
Run a SQL migration file against a MySQL server using mysql-connector-python.
Usage:
  python run_migration.py --host HOST --user USER --password PASS --sql FILE [--database DB]

This script will execute the SQL file with multiple statements.
"""
import argparse
import mysql.connector
import sys


def run_migration(host, user, password, sql_file, database=None):
    try:
        conn_args = {"host": host, "user": user, "password": password}
        if database:
            conn_args["database"] = database

        conn = mysql.connector.connect(**conn_args)
        cursor = conn.cursor()

        with open(sql_file, "r", encoding="utf-8") as f:
            sql = f.read()

        # Execute SQL by splitting statements on semicolon.
        # This is simple and works for our plain DDL script.
        statements = [s.strip() for s in sql.split(";") if s.strip()]
        for stmt in statements:
            try:
                cursor.execute(stmt)
                # If the statement returned rows, consume them to avoid "Unread result found"
                try:
                    if cursor.with_rows:
                        _ = cursor.fetchall()
                except Exception:
                    pass
            except mysql.connector.Error as e:
                # Ignore harmless duplicates (column/table already exists)
                try:
                    code = e.errno
                except Exception:
                    code = None
                if code in (1050, 1060):
                    print(f"Warning (ignored): {e}")
                    continue
                # If a single statement fails, report and stop
                print(f"Error executing statement: {e}", file=sys.stderr)
                print("Statement:", stmt[:200], file=sys.stderr)
                cursor.close()
                conn.close()
                return 2

        conn.commit()
        cursor.close()
        conn.close()
        print("Migration applied successfully")
        return 0
    except mysql.connector.Error as e:
        print(f"MySQL error: {e}", file=sys.stderr)
        return 2
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 3


def main():
    p = argparse.ArgumentParser(description="Run SQL migration file")
    p.add_argument("--host", default="localhost")
    p.add_argument("--user", required=True)
    p.add_argument("--password", required=True)
    p.add_argument("--sql", required=True)
    p.add_argument("--database", required=False)
    args = p.parse_args()

    rc = run_migration(args.host, args.user, args.password, args.sql, args.database)
    sys.exit(rc)


if __name__ == "__main__":
    main()
