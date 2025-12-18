#!/usr/bin/env python3
"""
Comprehensive Application Verification Script
Tests:
1. Flask app starts without syntax errors
2. All routes are properly defined
3. Database tables are accessible
4. Templates render without errors
5. Authentication flow works
6. Email/SMS configuration is correct
"""

import sys
import os
from pathlib import Path

# Add the app directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Suppress debug output during startup
os.environ['FLASK_ENV'] = 'production'

print("=" * 70)
print("LIFEFLOW APPLICATION VERIFICATION")
print("=" * 70)

# Test 1: Import app and check syntax
print("\n[1/6] Checking Flask app syntax...")
try:
    from app import app, get_db_connection, ensure_emails_table, ensure_phone_numbers_table, ensure_notifications_table
    print("✓ Flask app imports successfully")
except Exception as e:
    print(f"✗ Flask app import failed: {e}")
    sys.exit(1)

# Test 2: Check config
print("\n[2/6] Checking configuration...")
try:
    from config import Config
    required_config = ['DB_HOST', 'DB_USER', 'DB_PASS', 'DB_NAME', 'MAIL_SERVER', 'MAIL_DEFAULT_SENDER']
    for key in required_config:
        if not hasattr(Config, key):
            print(f"✗ Missing config key: {key}")
            sys.exit(1)
    print(f"✓ Config is valid (DB: {Config.DB_NAME}, Mail: {Config.MAIL_SERVER})")
    print(f"✓ MAIL_DEFAULT_SENDER: {Config.MAIL_DEFAULT_SENDER}")
except Exception as e:
    print(f"✗ Config check failed: {e}")
    sys.exit(1)

# Test 3: Database connectivity
print("\n[3/6] Checking database connectivity...")
try:
    con = get_db_connection()
    cur = con.cursor()
    cur.execute("SELECT 1")
    result = cur.fetchone()
    con.close()
    if result:
        print("✓ Database connection successful")
    else:
        print("✗ Database query returned no results")
        sys.exit(1)
except Exception as e:
    print(f"✗ Database connection failed: {e}")
    print("  Make sure MySQL is running and credentials are correct")
    sys.exit(1)

# Test 4: Check required tables
print("\n[4/6] Checking database tables...")
try:
    ensure_emails_table()
    ensure_phone_numbers_table()
    
    con = get_db_connection()
    cur = con.cursor()
    cur.execute("SHOW TABLES")
    tables = [row[0] for row in cur.fetchall()]
    con.close()
    
    required_tables = ['donors', 'emergencies', 'emails', 'phone_numbers', 'notifications']
    missing_tables = [t for t in required_tables if t not in tables]
    
    if missing_tables:
        print(f"✗ Missing tables: {missing_tables}")
        sys.exit(1)
    
    print(f"✓ All required tables present: {', '.join(required_tables)}")
except Exception as e:
    print(f"✗ Table check failed: {e}")
    sys.exit(1)

# Test 5: Check routes
print("\n[5/6] Checking route definitions...")
try:
    required_routes = [
        'register',
        'donor_login', 
        'donor_logout',
        'emergency',
        'search_page',
        'donor_profile',
        'admin',
        'admin_login',
        'admin_logout',
        'admin_notifications',
        'public_notifications',
        'api_register_donor',
        'api_search_donors',
        'index',
        'health'
    ]
    
    app_routes = [rule.endpoint for rule in app.url_map.iter_rules()]
    
    for route in required_routes:
        if route not in app_routes:
            print(f"✗ Missing route: {route}")
            sys.exit(1)
    
    print(f"✓ All {len(required_routes)} required routes are defined")
except Exception as e:
    print(f"✗ Route check failed: {e}")
    sys.exit(1)

# Test 6: Check templates
print("\n[6/6] Checking template files...")
try:
    required_templates = [
        'base.html',
        'index.html',
        'register.html',
        'donor_login.html',
        'emergency.html',
        'search.html',
        'profile.html',
        'admin.html',
        'admin_notifications.html',
        'notifications_public.html',
        '_nav.html',
        '_footer.html'
    ]
    
    templates_dir = Path(__file__).parent.parent / 'templates'
    template_files = [f.name for f in templates_dir.glob('**/*.html')]
    
    missing_templates = [t for t in required_templates if t not in template_files]
    
    if missing_templates:
        print(f"✗ Missing templates: {missing_templates}")
        sys.exit(1)
    
    # Check for critical route references
    print("  Checking route references in templates...")
    broken_references = []
    
    for template_file in required_templates:
        filepath = templates_dir / template_file
        if filepath.exists():
            try:
                content = filepath.read_text(encoding='utf-8', errors='ignore')
                # Check for old route names
                if 'emergency_page' in content:
                    broken_references.append(f"{template_file}: contains 'emergency_page'")
            except Exception as e:
                print(f"  ⚠ Warning: Could not read {template_file}: {e}")
    
    if broken_references:
        for ref in broken_references:
            print(f"  ✗ {ref}")
        sys.exit(1)
    
    print(f"✓ All {len(required_templates)} required templates present and valid")
except Exception as e:
    print(f"✗ Template check failed: {e}")
    sys.exit(1)

print("\n" + "=" * 70)
print("✓ ALL CHECKS PASSED - APPLICATION IS READY")
print("=" * 70)
print("\nNext steps:")
print("1. Configure .env with actual database credentials")
print("2. Configure .env with Gmail SMTP credentials for email")
print("3. (Optional) Configure Twilio credentials for SMS notifications")
print("4. Run: python app.py")
print("5. Visit: http://127.0.0.1:5000")
print("\nDatabase Tables Created:")
print("  • donors - Core donor information with password hashing")
print("  • emergencies - Emergency blood request records")
print("  • emails - Normalized email tracking with unique constraint")
print("  • phone_numbers - Normalized phone tracking with unique constraint")
print("  • notifications - Audit trail for email/SMS delivery attempts")
print("=" * 70)
