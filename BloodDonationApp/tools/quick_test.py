#!/usr/bin/env python3
"""Quick test that app works after fixes"""
import sys
sys.path.insert(0, '.')

try:
    from app import app, get_db_connection
    print("[OK] App imports successfully")
    
    con = get_db_connection()
    cur = con.cursor()
    cur.execute("SHOW TABLES")
    tables = [row[0] for row in cur.fetchall()]
    con.close()
    print("[OK] Database connection successful")
    print("[OK] Tables found:", ", ".join(tables))
    
    # Check routes
    routes = [r.endpoint for r in app.url_map.iter_rules()]
    print("[OK] Routes found:", len(routes))
    
    # Check critical routes
    critical = ['admin', 'donor_login', 'register', 'emergency', 'search_page']
    missing = [r for r in critical if r not in routes]
    if missing:
        print("[FAIL] Missing routes:", missing)
        sys.exit(1)
    else:
        print("[OK] All critical routes present")
    
    print("\nSUMMARY: All checks passed!")
    
except Exception as e:
    print(f"[ERROR] {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
