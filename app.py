# ============================================================
# Eternal Bond Matrimonial Web Application
# Advanced Database Management Systems (ADBMS) Project
# ============================================================

import os
import uuid
import random
from datetime import datetime, date, timedelta
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import pymysql
from dotenv import load_dotenv

# Load environment configuration
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "eternal_bond_production_secret_2026")

# File upload setup
UPLOAD_FOLDER = os.path.join(app.root_path, 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 8 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Database connection settings
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "eternal_bond_db")

def get_db():
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True
    )

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --- Decorators & Access Guards ---

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in as an administrator.", "warning")
            return redirect(url_for('login'))
        if session.get('role') != 'admin':
            flash("Access denied. Administrator privileges required.", "danger")
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# --- Template Filters ---

@app.template_filter('calculate_age')
def calculate_age_filter(dob):
    if not dob:
        return 0
    if isinstance(dob, str):
        try:
            dob = datetime.strptime(dob, "%Y-%m-%d").date()
        except ValueError:
            return 0
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

@app.template_filter('format_currency')
def format_currency_filter(value):
    if value is None or value == 0:
        return "Not Specified"
    if value >= 100000:
        lakhs = value / 100000
        return f"₹ {lakhs:,.1f} Lakhs/Yr"
    return f"₹ {value:,}/Yr"

# --- Context Processors & Session Validation ---

@app.before_request
def check_user_status():
    # If user is logged in, verify they haven't been frozen by admin
    if 'user_id' in session and not request.path.startswith('/static/'):
        try:
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute("SELECT status, role FROM users WHERE id = %s", (session['user_id'],))
            row = cursor.fetchone()
            cursor.close()
            conn.close()

            if not row or row['status'] == 'Frozen':
                session.clear()
                flash("Your account has been temporarily frozen by administration. Please contact support.", "danger")
                return redirect(url_for('login'))
            session['role'] = row['role']
        except Exception:
            pass

@app.context_processor
def inject_global_data():
    if 'user_id' not in session:
        return {}
    try:
        conn = get_db()
        cursor = conn.cursor()
        uid = session['user_id']

        cursor.execute("SELECT * FROM profiles WHERE user_id = %s", (uid,))
        profile = cursor.fetchone()

        cursor.execute("""
            SELECT COUNT(*) AS unread 
            FROM messages 
            WHERE receiver_id = %s AND read_status = 0
        """, (uid,))
        unread_count = cursor.fetchone()['unread']

        cursor.execute("""
            SELECT COUNT(*) AS pending 
            FROM interests 
            WHERE receiver_id = %s AND status = 'pending'
        """, (uid,))
        pending_count = cursor.fetchone()['pending']

        cursor.close()
        conn.close()

        return {
            'current_profile': profile,
            'unread_messages_count': unread_count,
            'pending_requests_count': pending_count,
            'is_admin': session.get('role') == 'admin'
        }
    except Exception:
        return {}

# --- Helper Utilities ---

def get_blocked_user_ids(user_id):
    """Returns list of user IDs that are blocked either by user or who blocked user"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT blocked_id AS uid FROM blocked_users WHERE blocker_id = %s
        UNION
        SELECT blocker_id AS uid FROM blocked_users WHERE blocked_id = %s
    """, (user_id, user_id))
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return [r['uid'] for r in rows]

def calculate_compatibility(my_profile, their_profile, my_pref):
    if not my_profile or not their_profile:
        return 0
    if my_profile['gender'] == their_profile['gender']:
        return 0

    score = 0
    their_age = calculate_age_filter(their_profile.get('dob'))

    if my_pref:
        if my_pref['min_age'] <= their_age <= my_pref['max_age']:
            score += 25
        if my_pref['religion'] == 'Any' or my_pref['religion'].lower() == their_profile['religion'].lower():
            score += 20
        if my_pref['mother_tongue'] == 'Any' or my_pref['mother_tongue'].lower() == their_profile['mother_tongue'].lower():
            score += 20
        if (their_profile.get('income') or 0) >= my_pref['min_income']:
            score += 20
        if my_pref['city'] == 'Any' or my_pref['city'].lower() == their_profile['city'].lower():
            score += 15
    else:
        score = 75

    return min(score, 100)

# ============================================================
# Core Public & Authentication Routes
# ============================================================

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    stories = [
        {"names": "Rohit & Priya", "story": "Met through Eternal Bond in early 2024. Their common interest in classical arts and tech innovation sparked an unbreakable bond.", "image": "story1"},
        {"names": "Aditya & Ananya", "story": "Found compatibility across Bangalore's tech corridor. Shared values and mutual respect made it an instant connection.", "image": "story2"},
        {"names": "Vikram & Sneha", "story": "Connected between Delhi and Surat over creative design and travel. Happily married since spring 2025.", "image": "story3"}
    ]
    return render_template('index.html', stories=stories)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        full_name = request.form.get('full_name', '').strip()
        gender = request.form.get('gender')
        dob = request.form.get('dob')
        religion = request.form.get('religion')
        mother_tongue = request.form.get('mother_tongue')
        city = request.form.get('city', '').strip()
        profession = request.form.get('profession', '').strip()
        income = request.form.get('income', 0)
        bio = request.form.get('bio', '').strip()
        sec_question = request.form.get('security_question', 'What was the name of your first school?')
        sec_answer = request.form.get('security_answer', '').strip().lower()

        if not email or not password or not full_name or not gender or not dob or not religion or not mother_tongue or not city:
            flash("Please fill in all required registration fields.", "danger")
            return render_template('register.html')

        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "warning")
            return render_template('register.html')

        try:
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
            if cursor.fetchone():
                flash("An account with this email already exists. Please log in.", "warning")
                cursor.close()
                conn.close()
                return redirect(url_for('login'))

            pass_hash = generate_password_hash(password)
            answer_hash = generate_password_hash(sec_answer) if sec_answer else None

            cursor.execute("""
                INSERT INTO users (email, password_hash, role, status, security_question, security_answer_hash)
                VALUES (%s, %s, 'user', 'Active', %s, %s)
            """, (email, pass_hash, sec_question, answer_hash))
            user_id = cursor.lastrowid

            # Generate initials and color avatar
            names = full_name.split()
            initials = ("".join([n[0] for n in names[:2]])).upper()
            palette = ["#D32F2F", "#1976D2", "#7B1FA2", "#388E3C", "#F57C00", "#0288D1", "#C2185B", "#00796B", "#AD1457"]
            avatar_col = random.choice(palette)

            cursor.execute("""
                INSERT INTO profiles 
                (user_id, full_name, gender, dob, religion, mother_tongue, city, profession, income, bio, avatar_color, avatar_text)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (user_id, full_name, gender, dob, religion, mother_tongue, city, profession, int(income) if income else 0, bio, avatar_col, initials))

            cursor.execute("""
                INSERT INTO partner_preferences (user_id, min_age, max_age, religion, mother_tongue, min_income, city)
                VALUES (%s, 21, 38, 'Any', 'Any', 0, 'Any')
            """, (user_id,))

            cursor.close()
            conn.close()

            flash("Account registered successfully! You may now sign in.", "success")
            return redirect(url_for('login'))
        except Exception as e:
            flash(f"Registration failed: {e}", "danger")
            return render_template('register.html')

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        try:
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
            user = cursor.fetchone()

            if user and check_password_hash(user['password_hash'], password):
                if user['status'] == 'Frozen':
                    flash("Your account has been frozen by the administrator. Please contact support.", "danger")
                    cursor.close()
                    conn.close()
                    return render_template('login.html')

                session['user_id'] = user['id']
                session['email'] = user['email']
                session['role'] = user['role']

                cursor.execute("SELECT full_name FROM profiles WHERE user_id = %s", (user['id'],))
                prof = cursor.fetchone()
                session['full_name'] = prof['full_name'] if prof else user['email'].split('@')[0]

                cursor.close()
                conn.close()

                if user['role'] == 'admin':
                    return redirect(url_for('admin_dashboard'))
                return redirect(url_for('dashboard'))
            else:
                flash("Invalid email or password. Please try again.", "danger")
                cursor.close()
                conn.close()
        except Exception as e:
            flash(f"Login error: {e}", "danger")

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been signed out safely.", "info")
    return redirect(url_for('login'))

# ============================================================
# Password Recovery Flow (Measures: Security Question + Verification PIN)
# ============================================================

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT id, email, security_question, status FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()

        if not user:
            cursor.close()
            conn.close()
            flash("No registered account found with that email address.", "danger")
            return render_template('forgot_password.html', step='lookup')

        if user['status'] == 'Frozen':
            cursor.close()
            conn.close()
            flash("This account is currently frozen. Password reset is restricted. Contact support.", "danger")
            return render_template('forgot_password.html', step='lookup')

        # Generate a 6-digit security token
        reset_pin = f"{random.randint(100000, 999999)}"
        expiry = datetime.now() + timedelta(minutes=20)

        cursor.execute("""
            UPDATE users 
            SET reset_token = %s, reset_token_expiry = %s 
            WHERE id = %s
        """, (reset_pin, expiry, user['id']))

        cursor.close()
        conn.close()

        return render_template(
            'forgot_password.html',
            step='verify',
            email=email,
            security_question=user['security_question'] or 'What was the name of your first school?',
            demo_pin=reset_pin
        )

    return render_template('forgot_password.html', step='lookup')

@app.route('/reset-password', methods=['POST'])
def reset_password():
    email = request.form.get('email', '').strip().lower()
    verification_code = request.form.get('verification_code', '').strip()
    security_answer = request.form.get('security_answer', '').strip().lower()
    new_password = request.form.get('new_password', '')
    confirm_password = request.form.get('confirm_password', '')

    if new_password != confirm_password:
        flash("Passwords do not match. Please verify and re-enter.", "danger")
        return redirect(url_for('forgot_password'))

    if len(new_password) < 6:
        flash("Password must be at least 6 characters long.", "warning")
        return redirect(url_for('forgot_password'))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, security_answer_hash, reset_token, reset_token_expiry 
        FROM users 
        WHERE email = %s
    """, (email,))
    user = cursor.fetchone()

    if not user:
        cursor.close()
        conn.close()
        flash("Account verification failed.", "danger")
        return redirect(url_for('forgot_password'))

    # Verify either security pin OR security question answer
    pin_valid = False
    if user['reset_token'] and user['reset_token'] == verification_code:
        if user['reset_token_expiry'] and user['reset_token_expiry'] >= datetime.now():
            pin_valid = True

    answer_valid = False
    if security_answer and user['security_answer_hash']:
        if check_password_hash(user['security_answer_hash'], security_answer):
            answer_valid = True

    if not (pin_valid or answer_valid):
        cursor.close()
        conn.close()
        flash("Invalid security PIN or security answer provided.", "danger")
        return redirect(url_for('forgot_password'))

    new_hash = generate_password_hash(new_password)
    cursor.execute("""
        UPDATE users 
        SET password_hash = %s, reset_token = NULL, reset_token_expiry = NULL 
        WHERE id = %s
    """, (new_hash, user['id']))

    cursor.close()
    conn.close()

    flash("Your password has been successfully reset. Please log in with your new credentials.", "success")
    return redirect(url_for('login'))

# ============================================================
# User Dashboard & Match Discovery
# ============================================================

@app.route('/dashboard')
@login_required
def dashboard():
    user_id = session['user_id']
    blocked_ids = get_blocked_user_ids(user_id)
    blocked_tuple = tuple(blocked_ids) if blocked_ids else (-1,)

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM profiles WHERE user_id = %s", (user_id,))
    my_profile = cursor.fetchone()

    cursor.execute("SELECT * FROM partner_preferences WHERE user_id = %s", (user_id,))
    my_pref = cursor.fetchone()

    completeness = 40
    if my_profile:
        if my_profile.get('profession'): completeness += 15
        if my_profile.get('income'): completeness += 15
        if my_profile.get('bio'): completeness += 15
        if my_profile.get('education'): completeness += 15

    target_gender = 'Female' if my_profile and my_profile['gender'] == 'Male' else 'Male'

    # Filter out blocked users, frozen users, and admin account
    cursor.execute(f"""
        SELECT p.*, u.email 
        FROM profiles p 
        JOIN users u ON p.user_id = u.id 
        WHERE p.gender = %s 
          AND p.user_id != %s 
          AND u.status = 'Active' 
          AND u.role != 'admin'
          AND p.user_id NOT IN %s
    """, (target_gender, user_id, blocked_tuple))
    candidates = cursor.fetchall()

    recommendations = []
    for cand in candidates:
        cursor.execute("""
            SELECT status, sender_id 
            FROM interests 
            WHERE (sender_id = %s AND receiver_id = %s) 
               OR (sender_id = %s AND receiver_id = %s)
        """, (user_id, cand['user_id'], cand['user_id'], user_id))
        conn_row = cursor.fetchone()

        score = calculate_compatibility(my_profile, cand, my_pref)
        cand['compatibility'] = score
        cand['connection_status'] = conn_row['status'] if conn_row else 'none'
        cand['is_sender'] = conn_row['sender_id'] == user_id if conn_row else False
        recommendations.append(cand)

    recommendations = sorted(recommendations, key=lambda x: x['compatibility'], reverse=True)[:6]

    # Incoming pending requests (excluding blocked)
    cursor.execute(f"""
        SELECT i.id AS interest_id, p.*, i.sent_at 
        FROM interests i 
        JOIN profiles p ON i.sender_id = p.user_id 
        JOIN users u ON p.user_id = u.id
        WHERE i.receiver_id = %s 
          AND i.status = 'pending'
          AND u.status = 'Active'
          AND p.user_id NOT IN %s
        ORDER BY i.sent_at DESC
    """, (user_id, blocked_tuple))
    incoming = cursor.fetchall()

    cursor.execute(f"""
        SELECT COUNT(*) AS cnt 
        FROM profiles p 
        JOIN users u ON p.user_id = u.id 
        WHERE p.gender = %s AND u.status = 'Active' AND p.user_id != %s AND p.user_id NOT IN %s
    """, (target_gender, user_id, blocked_tuple))
    total_matches = cursor.fetchone()['cnt']

    cursor.execute("""
        SELECT COUNT(*) AS cnt 
        FROM interests 
        WHERE (sender_id = %s OR receiver_id = %s) AND status = 'accepted'
    """, (user_id, user_id))
    active_conns = cursor.fetchone()['cnt']

    cursor.close()
    conn.close()

    return render_template(
        'dashboard.html',
        my_profile=my_profile,
        profile_completeness=completeness,
        recommendations=recommendations,
        incoming_interests=incoming,
        total_matches_count=total_matches,
        active_connections_count=active_conns
    )

@app.route('/matches')
@login_required
def matches():
    user_id = session['user_id']
    blocked_ids = get_blocked_user_ids(user_id)
    blocked_tuple = tuple(blocked_ids) if blocked_ids else (-1,)

    age_min = request.args.get('age_min', type=int)
    age_max = request.args.get('age_max', type=int)
    religion = request.args.get('religion', '').strip()
    mother_tongue = request.args.get('mother_tongue', '').strip()
    city = request.args.get('city', '').strip()
    min_income = request.args.get('min_income', type=int)

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM profiles WHERE user_id = %s", (user_id,))
    my_profile = cursor.fetchone()

    cursor.execute("SELECT * FROM partner_preferences WHERE user_id = %s", (user_id,))
    my_pref = cursor.fetchone()

    target_gender = 'Female' if my_profile and my_profile['gender'] == 'Male' else 'Male'

    query = f"""
        SELECT p.*, u.email 
        FROM profiles p 
        JOIN users u ON p.user_id = u.id 
        WHERE p.gender = %s 
          AND p.user_id != %s 
          AND u.status = 'Active'
          AND u.role != 'admin'
          AND p.user_id NOT IN %s
    """
    params = [target_gender, user_id, blocked_tuple]

    if religion:
        query += " AND p.religion = %s"
        params.append(religion)
    if mother_tongue:
        query += " AND p.mother_tongue = %s"
        params.append(mother_tongue)
    if city:
        query += " AND p.city LIKE %s"
        params.append(f"%{city}%")
    if min_income:
        query += " AND p.income >= %s"
        params.append(min_income)

    cursor.execute(query, params)
    candidates = cursor.fetchall()

    filtered = []
    for cand in candidates:
        cand_age = calculate_age_filter(cand['dob'])
        if age_min and cand_age < age_min:
            continue
        if age_max and cand_age > age_max:
            continue

        cursor.execute("""
            SELECT status, sender_id 
            FROM interests 
            WHERE (sender_id = %s AND receiver_id = %s) 
               OR (sender_id = %s AND receiver_id = %s)
        """, (user_id, cand['user_id'], cand['user_id'], user_id))
        conn_row = cursor.fetchone()

        cand['age'] = cand_age
        cand['compatibility'] = calculate_compatibility(my_profile, cand, my_pref)
        cand['connection_status'] = conn_row['status'] if conn_row else 'none'
        cand['is_sender'] = conn_row['sender_id'] == user_id if conn_row else False
        filtered.append(cand)

    filtered = sorted(filtered, key=lambda x: x['compatibility'], reverse=True)

    cursor.execute("SELECT DISTINCT religion FROM profiles WHERE gender = %s", (target_gender,))
    religions = [r['religion'] for r in cursor.fetchall() if r['religion']]

    cursor.execute("SELECT DISTINCT mother_tongue FROM profiles WHERE gender = %s", (target_gender,))
    languages = [l['mother_tongue'] for l in cursor.fetchall() if l['mother_tongue']]

    cursor.close()
    conn.close()

    return render_template(
        'matches.html',
        matches=filtered,
        religions=religions,
        mother_tongues=languages,
        filters={
            'age_min': age_min or '',
            'age_max': age_max or '',
            'religion': religion,
            'mother_tongue': mother_tongue,
            'city': city,
            'min_income': min_income or ''
        }
    )

# ============================================================
# Profiles, Gallery & Preferences Management
# ============================================================

@app.route('/profile/<int:target_user_id>')
@login_required
def view_profile(target_user_id):
    user_id = session['user_id']
    if target_user_id == user_id:
        return redirect(url_for('my_profile'))

    conn = get_db()
    cursor = conn.cursor()

    # Check if blocked in either direction
    cursor.execute("""
        SELECT blocker_id FROM blocked_users 
        WHERE (blocker_id = %s AND blocked_id = %s) OR (blocker_id = %s AND blocked_id = %s)
    """, (user_id, target_user_id, target_user_id, user_id))
    block_entry = cursor.fetchone()

    cursor.execute("""
        SELECT p.*, u.email, u.created_at, u.status 
        FROM profiles p 
        JOIN users u ON p.user_id = u.id 
        WHERE p.user_id = %s
    """, (target_user_id,))
    target_profile = cursor.fetchone()

    if not target_profile or target_profile['status'] == 'Frozen':
        cursor.close()
        conn.close()
        flash("This profile is currently unavailable.", "warning")
        return redirect(url_for('matches'))

    cursor.execute("SELECT * FROM profiles WHERE user_id = %s", (user_id,))
    my_profile = cursor.fetchone()

    cursor.execute("SELECT * FROM partner_preferences WHERE user_id = %s", (user_id,))
    my_pref = cursor.fetchone()

    compatibility = calculate_compatibility(my_profile, target_profile, my_pref)

    cursor.execute("""
        SELECT status, sender_id 
        FROM interests 
        WHERE (sender_id = %s AND receiver_id = %s) 
           OR (sender_id = %s AND receiver_id = %s)
    """, (user_id, target_user_id, target_user_id, user_id))
    connection = cursor.fetchone()

    cursor.close()
    conn.close()

    is_blocked_by_me = block_entry and block_entry['blocker_id'] == user_id

    return render_template(
        'profile.html',
        profile=target_profile,
        compatibility=compatibility,
        connection_status=connection['status'] if connection else 'none',
        is_sender=connection['sender_id'] == user_id if connection else False,
        is_blocked=bool(block_entry),
        is_blocked_by_me=is_blocked_by_me
    )

@app.route('/my-profile', methods=['GET', 'POST'])
@login_required
def my_profile():
    user_id = session['user_id']
    conn = get_db()
    cursor = conn.cursor()

    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        marital_status = request.form.get('marital_status', 'Never Married')
        education = request.form.get('education', '').strip()
        profession = request.form.get('profession', '').strip()
        income = request.form.get('income', 0)
        city = request.form.get('city', '').strip()
        height = request.form.get('height')
        lifestyle_veg = request.form.get('lifestyle_veg', 'Vegetarian')
        lifestyle_drink = request.form.get('lifestyle_drink', 'No')
        lifestyle_smoke = request.form.get('lifestyle_smoke', 'No')
        bio = request.form.get('bio', '').strip()

        # Security question update
        sec_question = request.form.get('security_question')
        sec_answer = request.form.get('security_answer', '').strip().lower()

        cursor.execute("""
            UPDATE profiles 
            SET full_name = %s, marital_status = %s, education = %s, profession = %s, 
                income = %s, city = %s, height = %s, lifestyle_veg = %s, 
                lifestyle_drink = %s, lifestyle_smoke = %s, bio = %s
            WHERE user_id = %s
        """, (full_name, marital_status, education, profession, 
              int(income) if income else 0, city, float(height) if height else None, 
              lifestyle_veg, lifestyle_drink, lifestyle_smoke, bio, user_id))

        if sec_question and sec_answer:
            cursor.execute("""
                UPDATE users 
                SET security_question = %s, security_answer_hash = %s 
                WHERE id = %s
            """, (sec_question, generate_password_hash(sec_answer), user_id))

        # Partner Preferences
        min_age = request.form.get('pref_min_age', 18, type=int)
        max_age = request.form.get('pref_max_age', 70, type=int)
        religion = request.form.get('pref_religion', 'Any')
        mother_tongue = request.form.get('pref_mother_tongue', 'Any')
        min_income = request.form.get('pref_min_income', 0, type=int)
        pref_city = request.form.get('pref_city', 'Any')

        cursor.execute("""
            INSERT INTO partner_preferences (user_id, min_age, max_age, religion, mother_tongue, min_income, city)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE 
                min_age = VALUES(min_age), max_age = VALUES(max_age), religion = VALUES(religion),
                mother_tongue = VALUES(mother_tongue), min_income = VALUES(min_income), city = VALUES(city)
        """, (user_id, min_age, max_age, religion, mother_tongue, min_income, pref_city))

        # Photo Uploads
        for field in ['profile_pic', 'photo1', 'photo2', 'photo3', 'photo4', 'photo5']:
            if field in request.files:
                file = request.files[field]
                if file and file.filename != '' and allowed_file(file.filename):
                    ext = file.filename.rsplit('.', 1)[1].lower()
                    filename = f"user_{user_id}_{field}_{uuid.uuid4().hex[:8]}.{ext}"
                    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(filepath)
                    cursor.execute(f"UPDATE profiles SET {field} = %s WHERE user_id = %s", (f"uploads/{filename}", user_id))

        flash("Profile and matchmaking preferences updated successfully!", "success")

    cursor.execute("SELECT * FROM profiles WHERE user_id = %s", (user_id,))
    profile = cursor.fetchone()

    cursor.execute("SELECT * FROM partner_preferences WHERE user_id = %s", (user_id,))
    preferences = cursor.fetchone()

    cursor.execute("SELECT security_question FROM users WHERE id = %s", (user_id,))
    user_sec = cursor.fetchone()

    cursor.close()
    conn.close()

    return render_template('my_profile.html', profile=profile, preferences=preferences, user_sec=user_sec)

# ============================================================
# Connections, Chat & Blocking
# ============================================================

@app.route('/connections')
@login_required
def connections():
    user_id = session['user_id']
    blocked_ids = get_blocked_user_ids(user_id)
    blocked_tuple = tuple(blocked_ids) if blocked_ids else (-1,)

    conn = get_db()
    cursor = conn.cursor()

    # Received Pending Interests
    cursor.execute(f"""
        SELECT i.id AS interest_id, p.*, i.sent_at 
        FROM interests i
        JOIN profiles p ON i.sender_id = p.user_id
        JOIN users u ON p.user_id = u.id
        WHERE i.receiver_id = %s AND i.status = 'pending' AND u.status = 'Active' AND p.user_id NOT IN %s
        ORDER BY i.sent_at DESC
    """, (user_id, blocked_tuple))
    received = cursor.fetchall()

    # Sent Pending Interests
    cursor.execute(f"""
        SELECT i.id AS interest_id, p.*, i.sent_at 
        FROM interests i
        JOIN profiles p ON i.receiver_id = p.user_id
        JOIN users u ON p.user_id = u.id
        WHERE i.sender_id = %s AND i.status = 'pending' AND u.status = 'Active' AND p.user_id NOT IN %s
        ORDER BY i.sent_at DESC
    """, (user_id, blocked_tuple))
    sent = cursor.fetchall()

    # Mutual Accepted Connections
    cursor.execute(f"""
        SELECT p.*, u.email 
        FROM interests i
        JOIN profiles p ON (i.sender_id = p.user_id OR i.receiver_id = p.user_id)
        JOIN users u ON p.user_id = u.id
        WHERE (i.sender_id = %s OR i.receiver_id = %s) 
          AND i.status = 'accepted'
          AND p.user_id != %s
          AND u.status = 'Active'
          AND p.user_id NOT IN %s
    """, (user_id, user_id, user_id, blocked_tuple))
    conns = cursor.fetchall()

    # Blocked accounts list
    cursor.execute("""
        SELECT b.id AS block_id, b.created_at AS blocked_at, p.* 
        FROM blocked_users b
        JOIN profiles p ON b.blocked_id = p.user_id
        WHERE b.blocker_id = %s
        ORDER BY b.created_at DESC
    """, (user_id,))
    blocked_profiles = cursor.fetchall()

    # Admin Support Contact (always accessible for user support inquiries)
    admin_contact = None
    if session.get('role') != 'admin':
        cursor.execute("SELECT p.*, u.email FROM profiles p JOIN users u ON p.user_id = u.id WHERE u.role = 'admin' LIMIT 1")
        admin_contact = cursor.fetchone()

    cursor.close()
    conn.close()

    for r in received: r['age'] = calculate_age_filter(r['dob'])
    for s in sent: s['age'] = calculate_age_filter(s['dob'])
    for c in conns: c['age'] = calculate_age_filter(c['dob'])
    for b in blocked_profiles: b['age'] = calculate_age_filter(b['dob'])

    return render_template(
        'connections.html',
        received=received,
        sent=sent,
        connections=conns,
        blocked_users=blocked_profiles,
        admin_contact=admin_contact
    )

@app.route('/api/interest', methods=['POST'])
@login_required
def handle_interest():
    user_id = session['user_id']
    data = request.json or {}
    target_id = data.get('target_id')
    action = data.get('action') # 'send', 'accept', 'decline', 'cancel', 'remove'

    if not target_id:
        return jsonify({"success": False, "error": "Target user required."}), 400

    conn = get_db()
    cursor = conn.cursor()

    try:
        if action == 'send':
            cursor.execute("""
                INSERT INTO interests (sender_id, receiver_id, status)
                VALUES (%s, %s, 'pending')
                ON DUPLICATE KEY UPDATE status = 'pending', sent_at = CURRENT_TIMESTAMP
            """, (user_id, target_id))
            msg = "Interest expressed successfully."

        elif action == 'accept':
            cursor.execute("""
                UPDATE interests 
                SET status = 'accepted' 
                WHERE receiver_id = %s AND sender_id = %s
            """, (user_id, target_id))
            msg = "Connection request accepted."

        elif action == 'decline':
            cursor.execute("""
                UPDATE interests 
                SET status = 'declined' 
                WHERE receiver_id = %s AND sender_id = %s
            """, (user_id, target_id))
            msg = "Interest declined."

        elif action == 'cancel':
            cursor.execute("DELETE FROM interests WHERE sender_id = %s AND receiver_id = %s", (user_id, target_id))
            msg = "Request cancelled."

        elif action == 'remove':
            # Remove existing connection completely
            cursor.execute("""
                DELETE FROM interests 
                WHERE (sender_id = %s AND receiver_id = %s) 
                   OR (sender_id = %s AND receiver_id = %s)
            """, (user_id, target_id, target_id, user_id))
            msg = "Connection removed successfully."

        else:
            cursor.close()
            conn.close()
            return jsonify({"success": False, "error": "Unsupported action."}), 400

        cursor.close()
        conn.close()
        return jsonify({"success": True, "message": msg})
    except Exception as e:
        cursor.close()
        conn.close()
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/block', methods=['POST'])
@login_required
def handle_block():
    user_id = session['user_id']
    data = request.json or {}
    target_id = data.get('target_id')
    action = data.get('action', 'block') # 'block', 'unblock'

    if not target_id:
        return jsonify({"success": False, "error": "Target required."}), 400

    conn = get_db()
    cursor = conn.cursor()

    try:
        if action == 'block':
            cursor.execute("""
                INSERT IGNORE INTO blocked_users (blocker_id, blocked_id)
                VALUES (%s, %s)
            """, (user_id, target_id))

            # Sever any connection and cancel pending interests
            cursor.execute("""
                DELETE FROM interests 
                WHERE (sender_id = %s AND receiver_id = %s) 
                   OR (sender_id = %s AND receiver_id = %s)
            """, (user_id, target_id, target_id, user_id))

            cursor.close()
            conn.close()
            return jsonify({"success": True, "message": "User blocked successfully."})

        elif action == 'unblock':
            cursor.execute("DELETE FROM blocked_users WHERE blocker_id = %s AND blocked_id = %s", (user_id, target_id))
            cursor.close()
            conn.close()
            return jsonify({"success": True, "message": "User unblocked successfully."})

        cursor.close()
        conn.close()
        return jsonify({"success": False, "error": "Invalid block action."}), 400
    except Exception as e:
        cursor.close()
        conn.close()
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/chat', methods=['GET', 'POST'])
@login_required
def handle_chat():
    user_id = session['user_id']
    conn = get_db()
    cursor = conn.cursor()

    try:
        if request.method == 'GET':
            target_id = request.args.get('target_id', type=int)
            if not target_id:
                cursor.close()
                conn.close()
                return jsonify({"success": False, "error": "Target user required."}), 400

            # Verify neither party has blocked the other
            cursor.execute("""
                SELECT id FROM blocked_users 
                WHERE (blocker_id = %s AND blocked_id = %s) 
                   OR (blocker_id = %s AND blocked_id = %s)
            """, (user_id, target_id, target_id, user_id))
            if cursor.fetchone():
                cursor.close()
                conn.close()
                return jsonify({"success": False, "error": "Chat unavailable due to block restrictions."}), 403

            # Verify connection OR verify communication with support admin
            cursor.execute("SELECT role FROM users WHERE id IN (%s, %s)", (user_id, target_id))
            roles = [r['role'] for r in cursor.fetchall()]
            is_support_chat = 'admin' in roles

            if not is_support_chat:
                cursor.execute("""
                    SELECT status FROM interests 
                    WHERE ((sender_id = %s AND receiver_id = %s) OR (sender_id = %s AND receiver_id = %s))
                      AND status = 'accepted'
                """, (user_id, target_id, target_id, user_id))
                if not cursor.fetchone():
                    cursor.close()
                    conn.close()
                    return jsonify({"success": False, "error": "You must connect before sending messages."}), 403

            cursor.execute("""
                SELECT id, sender_id, receiver_id, message_text, sent_at, read_status 
                FROM messages 
                WHERE (sender_id = %s AND receiver_id = %s) 
                   OR (sender_id = %s AND receiver_id = %s)
                ORDER BY sent_at ASC
            """, (user_id, target_id, target_id, user_id))
            msgs = cursor.fetchall()

            for m in msgs:
                if isinstance(m['sent_at'], (datetime, date)):
                    m['sent_at'] = m['sent_at'].strftime("%Y-%m-%d %H:%M")

            # Mark unread messages as read
            cursor.execute("""
                UPDATE messages SET read_status = 1 
                WHERE sender_id = %s AND receiver_id = %s
            """, (target_id, user_id))

            cursor.close()
            conn.close()
            return jsonify({"success": True, "messages": msgs})

        elif request.method == 'POST':
            data = request.json or {}
            target_id = data.get('target_id')
            message_text = (data.get('message_text') or '').strip()

            if not target_id or not message_text:
                cursor.close()
                conn.close()
                return jsonify({"success": False, "error": "Empty message or missing target."}), 400

            # Block check
            cursor.execute("""
                SELECT id FROM blocked_users 
                WHERE (blocker_id = %s AND blocked_id = %s) 
                   OR (blocker_id = %s AND blocked_id = %s)
            """, (user_id, target_id, target_id, user_id))
            if cursor.fetchone():
                cursor.close()
                conn.close()
                return jsonify({"success": False, "error": "Communication blocked."}), 403

            cursor.execute("SELECT role FROM users WHERE id IN (%s, %s)", (user_id, target_id))
            roles = [r['role'] for r in cursor.fetchall()]
            is_support_chat = 'admin' in roles

            if not is_support_chat:
                cursor.execute("""
                    SELECT status FROM interests 
                    WHERE ((sender_id = %s AND receiver_id = %s) OR (sender_id = %s AND receiver_id = %s))
                      AND status = 'accepted'
                """, (user_id, target_id, target_id, user_id))
                if not cursor.fetchone():
                    cursor.close()
                    conn.close()
                    return jsonify({"success": False, "error": "Only connected members can exchange messages."}), 403

            cursor.execute("""
                INSERT INTO messages (sender_id, receiver_id, message_text)
                VALUES (%s, %s, %s)
            """, (user_id, target_id, message_text))

            cursor.close()
            conn.close()
            return jsonify({"success": True})
    except Exception as e:
        cursor.close()
        conn.close()
        return jsonify({"success": False, "error": str(e)}), 500

# ============================================================
# Admin Portal & Administrative Operations
# ============================================================

@app.route('/admin')
@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    conn = get_db()
    cursor = conn.cursor()

    search = request.args.get('search', '').strip()
    status_filter = request.args.get('status', '').strip()
    gender_filter = request.args.get('gender', '').strip()

    # System KPIs
    cursor.execute("SELECT COUNT(*) AS total_users FROM users WHERE role != 'admin'")
    total_users = cursor.fetchone()['total_users']

    cursor.execute("SELECT COUNT(*) AS active_users FROM users WHERE status = 'Active' AND role != 'admin'")
    active_users = cursor.fetchone()['active_users']

    cursor.execute("SELECT COUNT(*) AS frozen_users FROM users WHERE status = 'Frozen' AND role != 'admin'")
    frozen_users = cursor.fetchone()['frozen_users']

    cursor.execute("SELECT COUNT(*) AS total_conns FROM interests WHERE status = 'accepted'")
    total_conns = cursor.fetchone()['total_conns']

    cursor.execute("SELECT COUNT(*) AS total_msgs FROM messages")
    total_msgs = cursor.fetchone()['total_msgs']

    cursor.execute("SELECT COUNT(*) AS total_blocks FROM blocked_users")
    total_blocks = cursor.fetchone()['total_blocks']

    # Query Users with Profiles
    query = """
        SELECT u.id, u.email, u.role, u.status, u.created_at, 
               p.full_name, p.gender, p.city, p.religion, p.profession, p.income, p.avatar_color, p.avatar_text, p.profile_pic
        FROM users u 
        LEFT JOIN profiles p ON u.id = p.user_id 
        WHERE u.role != 'admin'
    """
    params = []

    if search:
        query += " AND (u.email LIKE %s OR p.full_name LIKE %s OR p.city LIKE %s)"
        params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])
    if status_filter:
        query += " AND u.status = %s"
        params.append(status_filter)
    if gender_filter:
        query += " AND p.gender = %s"
        params.append(gender_filter)

    query += " ORDER BY u.id DESC"
    cursor.execute(query, params)
    users_list = cursor.fetchall()

    # User Support Messages (messages between regular users and admin)
    admin_id = session['user_id']
    cursor.execute("""
        SELECT DISTINCT u.id, u.email, p.full_name, p.avatar_color, p.avatar_text, p.profile_pic,
               (SELECT message_text FROM messages WHERE (sender_id = u.id AND receiver_id = %s) OR (sender_id = %s AND receiver_id = u.id) ORDER BY sent_at DESC LIMIT 1) as last_msg,
               (SELECT sent_at FROM messages WHERE (sender_id = u.id AND receiver_id = %s) OR (sender_id = %s AND receiver_id = u.id) ORDER BY sent_at DESC LIMIT 1) as last_msg_time,
               (SELECT COUNT(*) FROM messages WHERE sender_id = u.id AND receiver_id = %s AND read_status = 0) as unread
        FROM users u
        JOIN profiles p ON u.id = p.user_id
        JOIN messages m ON (m.sender_id = u.id AND m.receiver_id = %s) OR (m.sender_id = %s AND m.receiver_id = u.id)
        WHERE u.id != %s
        ORDER BY last_msg_time DESC
    """, (admin_id, admin_id, admin_id, admin_id, admin_id, admin_id, admin_id, admin_id))
    support_threads = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        'admin_dashboard.html',
        total_users=total_users,
        active_users=active_users,
        frozen_users=frozen_users,
        total_conns=total_conns,
        total_msgs=total_msgs,
        total_blocks=total_blocks,
        users_list=users_list,
        support_threads=support_threads,
        filters={'search': search, 'status': status_filter, 'gender': gender_filter}
    )

@app.route('/admin/user/<int:uid>/toggle-status', methods=['POST'])
@admin_required
def admin_toggle_status(uid):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT status, role FROM users WHERE id = %s", (uid,))
    user = cursor.fetchone()

    if not user or user['role'] == 'admin':
        cursor.close()
        conn.close()
        flash("Action not permitted on this account.", "danger")
        return redirect(url_for('admin_dashboard'))

    new_status = 'Frozen' if user['status'] == 'Active' else 'Active'
    cursor.execute("UPDATE users SET status = %s WHERE id = %s", (new_status, uid))
    cursor.close()
    conn.close()

    flash(f"User account status changed to: {new_status}.", "success")
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/user/<int:uid>/reset-password', methods=['POST'])
@admin_required
def admin_reset_password(uid):
    new_password = request.form.get('new_password', '').strip()
    if len(new_password) < 6:
        flash("New password must be at least 6 characters.", "warning")
        return redirect(url_for('admin_dashboard'))

    conn = get_db()
    cursor = conn.cursor()
    new_hash = generate_password_hash(new_password)
    cursor.execute("UPDATE users SET password_hash = %s WHERE id = %s", (new_hash, uid))
    cursor.close()
    conn.close()

    flash(f"Password reset successfully for user ID #{uid}.", "success")
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/user/<int:uid>/delete', methods=['POST'])
@admin_required
def admin_delete_user(uid):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT role FROM users WHERE id = %s", (uid,))
    user = cursor.fetchone()

    if not user or user['role'] == 'admin':
        cursor.close()
        conn.close()
        flash("Cannot delete this account.", "danger")
        return redirect(url_for('admin_dashboard'))

    cursor.execute("DELETE FROM users WHERE id = %s", (uid,))
    cursor.close()
    conn.close()

    flash(f"User account #{uid} and associated records permanently deleted.", "info")
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/user/create', methods=['POST'])
@admin_required
def admin_create_user():
    email = request.form.get('email', '').strip().lower()
    password = request.form.get('password', '')
    full_name = request.form.get('full_name', '').strip()
    gender = request.form.get('gender')
    dob = request.form.get('dob')
    religion = request.form.get('religion')
    mother_tongue = request.form.get('mother_tongue')
    city = request.form.get('city', '').strip()
    profession = request.form.get('profession', '').strip()
    income = request.form.get('income', 0)
    bio = request.form.get('bio', '').strip()
    sec_answer = request.form.get('security_answer', 'st xaviers').strip().lower()

    if not email or not password or not full_name or not gender or not dob or not religion or not mother_tongue or not city:
        flash("All primary fields are required to create a user.", "danger")
        return redirect(url_for('admin_dashboard'))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
    if cursor.fetchone():
        cursor.close()
        conn.close()
        flash("Email already registered.", "warning")
        return redirect(url_for('admin_dashboard'))

    pass_hash = generate_password_hash(password)
    ans_hash = generate_password_hash(sec_answer)

    cursor.execute("""
        INSERT INTO users (email, password_hash, role, status, security_question, security_answer_hash)
        VALUES (%s, %s, 'user', 'Active', 'What was the name of your first school?', %s)
    """, (email, pass_hash, ans_hash))
    new_uid = cursor.lastrowid

    names = full_name.split()
    initials = ("".join([n[0] for n in names[:2]])).upper()
    palette = ["#D32F2F", "#1976D2", "#7B1FA2", "#388E3C", "#F57C00", "#0288D1", "#C2185B"]
    avatar_col = random.choice(palette)

    cursor.execute("""
        INSERT INTO profiles 
        (user_id, full_name, gender, dob, religion, mother_tongue, city, profession, income, bio, avatar_color, avatar_text)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (new_uid, full_name, gender, dob, religion, mother_tongue, city, profession, int(income) if income else 0, bio, avatar_col, initials))

    cursor.execute("""
        INSERT INTO partner_preferences (user_id, min_age, max_age, religion, mother_tongue, min_income, city)
        VALUES (%s, 21, 38, 'Any', 'Any', 0, 'Any')
    """, (new_uid,))

    cursor.close()
    conn.close()

    flash(f"New user account for '{full_name}' created successfully!", "success")
    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
