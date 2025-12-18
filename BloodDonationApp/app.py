from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from config import Config
import mysql.connector
from flask_mail import Mail, Message
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
app.config.from_object(Config)

mail = Mail(app)

def get_db_connection():
    return mysql.connector.connect(
        host=app.config["DB_HOST"],
        user=app.config["DB_USER"],
        password=app.config["DB_PASS"],
        database=app.config["DB_NAME"],
        auth_plugin='mysql_native_password'
    )


def ensure_notifications_table():
    """Create a notifications table to log email/SMS attempts with donor/contact IDs."""
    con = get_db_connection()
    cur = con.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS notifications (
        id INT AUTO_INCREMENT PRIMARY KEY,
        emergency_id INT DEFAULT NULL,
        donor_id INT DEFAULT NULL COMMENT 'ID of recipient donor from donors table',
        method VARCHAR(10) NOT NULL,
        recipient VARCHAR(255) NOT NULL,
        content TEXT,
        status VARCHAR(50),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (emergency_id) REFERENCES emergencies(id) ON DELETE SET NULL,
        FOREIGN KEY (donor_id) REFERENCES donors(id) ON DELETE SET NULL
    ) ENGINE=InnoDB;
    """)
    con.commit()
    con.close()


def ensure_emails_table():
    """Create table to store donor emails."""
    con = get_db_connection()
    cur = con.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS emails (
        id INT AUTO_INCREMENT PRIMARY KEY,
        donor_id INT NOT NULL,
        email VARCHAR(255) NOT NULL UNIQUE,
        is_verified BOOLEAN DEFAULT FALSE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (donor_id) REFERENCES donors(id) ON DELETE CASCADE,
        INDEX idx_donor_id (donor_id),
        INDEX idx_email (email)
    ) ENGINE=InnoDB;
    """)
    con.commit()
    con.close()


def ensure_phone_numbers_table():
    """Create table to store donor phone numbers."""
    con = get_db_connection()
    cur = con.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS phone_numbers (
        id INT AUTO_INCREMENT PRIMARY KEY,
        donor_id INT NOT NULL,
        phone VARCHAR(20) NOT NULL UNIQUE,
        is_verified BOOLEAN DEFAULT FALSE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (donor_id) REFERENCES donors(id) ON DELETE CASCADE,
        INDEX idx_donor_id (donor_id),
        INDEX idx_phone (phone)
    ) ENGINE=InnoDB;
    """)
    con.commit()
    con.close()

# -------- Donor Registration & Login --------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        # form submit - require all fields including password
        name = request.form.get("name", "").strip()
        blood = request.form.get("blood", "").strip()
        city = request.form.get("city", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "").strip()
        
        # Validate all fields
        if not name or not blood or not city or not email or not phone or not password:
            flash("All fields (name, blood group, city, email, phone, password) are required", "error")
            return redirect(url_for("register"))
        
        # Validate password strength (at least 6 characters)
        if len(password) < 6:
            flash("Password must be at least 6 characters", "error")
            return redirect(url_for("register"))
        
        # Ensure tables exist
        try:
            ensure_emails_table()
            ensure_phone_numbers_table()
        except Exception as e:
            app.logger.warning(f"Could not ensure email/phone tables: {e}")
        
        # Check if email or phone already exist before proceeding
        con_check = get_db_connection()
        cur_check = con_check.cursor(dictionary=True)
        
        cur_check.execute("SELECT COUNT(*) as cnt FROM emails WHERE email=%s", (email,))
        email_exists = cur_check.fetchone()["cnt"] > 0
        
        cur_check.execute("SELECT COUNT(*) as cnt FROM phone_numbers WHERE phone=%s", (phone,))
        phone_exists = cur_check.fetchone()["cnt"] > 0
        
        con_check.close()
        
        if email_exists or phone_exists:
            if email_exists and phone_exists:
                flash("Email and phone are both already registered. Please log in or use different details.", "error")
            elif email_exists:
                flash("Email is already registered. Please log in or use a different email.", "error")
            else:
                flash("Phone number is already registered. Please log in or use a different phone.", "error")
            return redirect(url_for("register"))
        
        # Hash password
        hashed_password = generate_password_hash(password)
        
        con = get_db_connection()
        cur = con.cursor()
        
        try:
            # Insert donor with hashed password
            cur.execute(
                "INSERT INTO donors (name, blood_group, city, email, phone, password) VALUES (%s,%s,%s,%s,%s,%s)",
                (name, blood, city, email, phone, hashed_password)
            )
            donor_id = cur.lastrowid
            con.commit()
            
            # Insert into emails table
            try:
                cur.execute("INSERT INTO emails (donor_id, email) VALUES (%s,%s)", (donor_id, email))
                con.commit()
            except Exception as e:
                app.logger.warning(f"Failed to insert email: {e}")
            
            # Insert into phone_numbers table
            try:
                cur.execute("INSERT INTO phone_numbers (donor_id, phone) VALUES (%s,%s)", (donor_id, phone))
                con.commit()
            except Exception as e:
                app.logger.warning(f"Failed to insert phone: {e}")
            
            con.close()
            flash("Registered successfully! Please log in with your email and password.", "success")
            return redirect(url_for("donor_login"))
            
        except Exception as e:
            con.close()
            flash(f"Registration failed: {e}", "error")
            app.logger.error(f"Registration error: {e}")
            return redirect(url_for("register"))
    
    return render_template("register.html")

@app.route("/donor-login", methods=["GET", "POST"])
def donor_login():
    """Donor login page - login with email and password (no name required)"""
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()
        
        if not email or not password:
            flash("Email and password are required", "error")
            return redirect(url_for("donor_login"))
        
        # Verify donor exists and password matches
        con = get_db_connection()
        cur = con.cursor(dictionary=True)
        cur.execute("SELECT id, name, blood_group, city, password FROM donors WHERE email=%s", (email,))
        donor = cur.fetchone()
        con.close()
        
        if donor and check_password_hash(donor["password"], password):
            # Credentials valid - store donor info in session
            session["donor_id"] = donor["id"]
            session["donor_name"] = donor["name"]
            session["donor_blood"] = donor["blood_group"]
            session["donor_city"] = donor["city"]
            flash(f"Welcome, {donor['name']}!", "success")
            return redirect(url_for("search_page"))
        else:
            flash("Invalid email or password. Please try again.", "error")
            return redirect(url_for("donor_login"))
    
    return render_template("donor_login.html")

@app.route("/donor-logout")
def donor_logout():
    """Logout donor and clear session"""
    session.clear()
    flash("Logged out successfully", "success")
    return redirect(url_for("index"))

# -------- Main Routes --------
@app.route("/")
def index():
    username = session.get("donor_name")
    return render_template("index.html", username=username)

# -------- Search & Browse --------
@app.route("/search")
def search_page():
    username = session.get("donor_name")
    return render_template("search.html", username=username)

@app.route("/donor/<int:donor_id>")
def donor_profile(donor_id):
    con = get_db_connection()
    cur = con.cursor(dictionary=True)
    cur.execute("SELECT id, name, blood_group, city, email, phone FROM donors WHERE id=%s", (donor_id,))
    row = cur.fetchone()
    con.close()

    if not row:
        flash("Donor not found", "error")
        return redirect(url_for("search_page"))

    return render_template("profile.html", donor=row, username=session.get("donor_name"))

# -------- Emergency --------
@app.route("/emergency", methods=["GET", "POST"])
def emergency():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        blood = request.form.get("blood", "").strip()
        city = request.form.get("city", "").strip()
        contact = request.form.get("contact", "").strip()
        description = request.form.get("description", "").strip()

        if not title or not blood or not city or not contact:
            flash("Title, blood group, city and contact are required", "error")
            return redirect(url_for("emergency"))

        con = get_db_connection()
        cur = con.cursor()
        cur.execute(
            "INSERT INTO emergencies (title, blood_group, city, contact, description) VALUES (%s,%s,%s,%s,%s)",
            (title, blood, city, contact, description)
        )
        emergency_id = cur.lastrowid
        con.commit()

        # Find matching donors
        cur.execute(
            "SELECT id, name, email, phone FROM donors WHERE blood_group=%s AND LOWER(city)=LOWER(%s)",
            (blood, city)
        )
        matching_donors = cur.fetchall()
        con.close()

        # Prepare recipient lists
        email_recipients = [(d[0], d[2]) for d in matching_donors if d[2]]  # (donor_id, email)
        phone_recipients = [(d[0], d[3]) for d in matching_donors if d[3]]  # (donor_id, phone)

        # Send emails
        for donor_id, email in email_recipients:
            try:
                msg = Message(
                    f"Emergency Blood Request: {title}",
                    recipients=[email],
                    sender=app.config.get('MAIL_DEFAULT_SENDER'),
                    body=f"Blood group {blood} needed urgently in {city}. Contact: {contact}\n\n{description}"
                )
                mail.send(msg)
                # Log notification
                con = get_db_connection()
                cur = con.cursor()
                cur.execute(
                    "INSERT INTO notifications (emergency_id, donor_id, method, recipient, content, status) VALUES (%s,%s,%s,%s,%s,%s)",
                    (emergency_id, donor_id, "email", email, msg.body, "SENT")
                )
                con.commit()
                con.close()
            except Exception as e:
                app.logger.error(f"Failed to send email to {email}: {e}")
                con = get_db_connection()
                cur = con.cursor()
                cur.execute(
                    "INSERT INTO notifications (emergency_id, donor_id, method, recipient, content, status) VALUES (%s,%s,%s,%s,%s,%s)",
                    (emergency_id, donor_id, "email", email, "", "FAILED")
                )
                con.commit()
                con.close()

        # Send SMS (Twilio)
        if app.config.get('SMS_ENABLED'):
            try:
                from twilio.rest import Client
                client = Client(app.config['TWILIO_ACCOUNT_SID'], app.config['TWILIO_AUTH_TOKEN'])
                for donor_id, phone in phone_recipients:
                    try:
                        msg_sms = client.messages.create(
                            body=f"Emergency: Blood group {blood} needed in {city}. Contact: {contact}",
                            from_=app.config['TWILIO_PHONE_NUMBER'],
                            to=phone
                        )
                        # Log notification
                        con = get_db_connection()
                        cur = con.cursor()
                        cur.execute(
                            "INSERT INTO notifications (emergency_id, donor_id, method, recipient, content, status) VALUES (%s,%s,%s,%s,%s,%s)",
                            (emergency_id, donor_id, "sms", phone, msg_sms.body, "SENT")
                        )
                        con.commit()
                        con.close()
                    except Exception as e:
                        app.logger.error(f"Failed to send SMS to {phone}: {e}")
                        con = get_db_connection()
                        cur = con.cursor()
                        cur.execute(
                            "INSERT INTO notifications (emergency_id, donor_id, method, recipient, content, status) VALUES (%s,%s,%s,%s,%s,%s)",
                            (emergency_id, donor_id, "sms", phone, "", "FAILED")
                        )
                        con.commit()
                        con.close()
            except ImportError:
                app.logger.warning("Twilio not available")

        flash("Emergency posted and notifications attempted", "success")
        return redirect(url_for("index"))
    
    return render_template("emergency.html", username=session.get("donor_name"))

# -------- API endpoints (AJAX) --------
@app.route("/api/register_donor", methods=["POST"])
def api_register_donor():
    data = request.get_json(force=True)
    name = data.get("name")
    blood = data.get("blood")
    city = data.get("city")
    email = data.get("email")
    phone = data.get("phone")
    password = data.get("password")
    
    if not name or not blood or not city or not email or not phone or not password:
        return jsonify({"status":"error","message":"All fields required: name, blood group, city, email, phone, password"}), 400
    
    if len(password) < 6:
        return jsonify({"status":"error","message":"Password must be at least 6 characters"}), 400
    
    # Ensure tables exist
    try:
        ensure_emails_table()
        ensure_phone_numbers_table()
    except Exception as e:
        app.logger.warning(f"Could not ensure email/phone tables: {e}")
    
    con = get_db_connection()
    cur = con.cursor(dictionary=True)
    
    # Check if email or phone already exist (prevent duplicate registration)
    cur.execute("SELECT COUNT(*) as cnt FROM emails WHERE email=%s", (email,))
    email_exists = cur.fetchone()["cnt"] > 0
    
    cur.execute("SELECT COUNT(*) as cnt FROM phone_numbers WHERE phone=%s", (phone,))
    phone_exists = cur.fetchone()["cnt"] > 0
    
    if email_exists or phone_exists:
        con.close()
        msg = "Email or phone already registered"
        if email_exists and phone_exists:
            msg = "Email and phone are both already registered"
        elif email_exists:
            msg = "Email is already registered"
        else:
            msg = "Phone number is already registered"
        return jsonify({"status":"error","message":msg}), 400
    
    cur = con.cursor()  # Switch back to non-dictionary cursor
    
    try:
        hashed_password = generate_password_hash(password)
        cur.execute(
            "INSERT INTO donors (name, blood_group, city, email, phone, password) VALUES (%s,%s,%s,%s,%s,%s)",
            (name, blood, city, email, phone, hashed_password)
        )
        donor_id = cur.lastrowid
        con.commit()
        
        # Insert into emails and phone_numbers tables
        if email:
            try:
                cur.execute("INSERT INTO emails (donor_id, email) VALUES (%s,%s)", (donor_id, email))
                con.commit()
            except Exception as e:
                app.logger.warning(f"Failed to insert email into emails table: {e}")
        
        if phone:
            try:
                cur.execute("INSERT INTO phone_numbers (donor_id, phone) VALUES (%s,%s)", (donor_id, phone))
                con.commit()
            except Exception as e:
                app.logger.warning(f"Failed to insert phone into phone_numbers table: {e}")
        
        con.close()
        return jsonify({"status":"ok","message":"Donor registered"})
        
    except Exception as e:
        con.close()
        return jsonify({"status":"error","message":f"Registration failed: {e}"}), 400

@app.route("/api/search_donors", methods=["GET"])
def api_search_donors():
    city = (request.args.get("city") or "").strip().lower()
    blood = (request.args.get("blood") or "").strip()
    con = get_db_connection()
    cur = con.cursor(dictionary=True)
    query = "SELECT id, name, blood_group AS blood, city, email, phone FROM donors WHERE 1=1"
    params = []
    if city:
        query += " AND LOWER(city) LIKE %s"
        params.append(f"%{city}%")
    if blood:
        query += " AND blood_group=%s"
        params.append(blood)
    cur.execute(query, tuple(params))
    rows = cur.fetchall()
    con.close()
    return jsonify(rows)

# -------- Admin --------
@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        u = request.form.get("user")
        p = request.form.get("password")
        if u == app.config.get("ADMIN_USER") and p == app.config.get("ADMIN_PASS"):
            session["admin_logged_in"] = True
            return redirect(url_for("admin"))
        else:
            flash("Invalid admin credentials", "error")
    if session.get("admin_logged_in"):
        con = get_db_connection()
        cur = con.cursor(dictionary=True)
        cur.execute("SELECT * FROM donors ORDER BY created_at DESC")
        donors = cur.fetchall()
        cur.execute("SELECT * FROM emergencies ORDER BY created_at DESC")
        emergencies = cur.fetchall()
        con.close()
        return render_template("admin.html", login=False, donors=donors, emergencies=emergencies)
    else:
        return render_template("admin.html", login=True)

@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_logged_in", None)
    flash("Admin logged out", "success")
    return redirect(url_for("index"))

@app.route("/admin/login", methods=["POST"])
def admin_login():
    u = request.form.get("user")
    p = request.form.get("password")
    if u == app.config.get("ADMIN_USER") and p == app.config.get("ADMIN_PASS"):
        session["admin_logged_in"] = True
        return redirect(url_for("admin"))
    else:
        flash("Invalid admin credentials", "error")
        return redirect(url_for("admin"))

@app.route("/admin/notifications")
def admin_notifications():
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin"))
    con = get_db_connection()
    cur = con.cursor(dictionary=True)
    cur.execute("""
        SELECT n.id, n.emergency_id, n.donor_id, n.method, n.recipient, n.status, n.created_at,
               e.title, d.name
        FROM notifications n
        LEFT JOIN emergencies e ON n.emergency_id = e.id
        LEFT JOIN donors d ON n.donor_id = d.id
        ORDER BY n.created_at DESC
        LIMIT 100
    """)
    notes = cur.fetchall()
    con.close()
    return render_template("admin_notifications.html", notifications=notes)

@app.route("/notifications")
def public_notifications():
    con = get_db_connection()
    cur = con.cursor(dictionary=True)
    cur.execute("""
        SELECT n.id, n.emergency_id, n.donor_id, n.method, n.recipient, n.status, n.created_at,
               e.title, e.blood_group, e.city
        FROM notifications n
        LEFT JOIN emergencies e ON n.emergency_id = e.id
        ORDER BY n.created_at DESC
        LIMIT 50
    """)
    raw_notes = cur.fetchall()
    con.close()

    # Mask recipient info for privacy
    notes = []
    try:
        for r in raw_notes:
            rec = r.get('recipient') or ''
            masked = rec
            try:
                # mask email: keep first char of local part + '***' + @domain
                if '@' in rec:
                    local, dom = rec.split('@', 1)
                    if len(local) > 1:
                        masked = local[0] + '***@' + dom
                    else:
                        masked = '***@' + dom
                # mask phone: show last 4 digits
                else:
                    digits = ''.join([c for c in rec if c.isdigit()])
                    if len(digits) > 4:
                        masked = '***' + digits[-4:]
            except Exception:
                masked = '***'
            r['masked_recipient'] = masked
            notes.append(r)
    except Exception as e:
        app.logger.error(f"Failed to fetch public notifications: {e}")

    return render_template('notifications_public.html', notifications=notes)

# -------- Utility routes for health --------
@app.route("/health")
def health():
    return "OK", 200

if __name__ == "__main__":
    app.run(debug=True)
