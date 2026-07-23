import os
import sqlite3
import random
import csv
import traceback
import json
import re
import smtplib
import uuid
import jwt
from functools import wraps
from email.mime.text import MIMEText
from datetime import datetime, timedelta, timezone
from flask import Flask, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# Single source of truth for CORS — natively handles preflight OPTIONS and custom headers
CORS(
    app,
    resources={r"/*": {"origins": "*"}},
    supports_credentials=True,
    allow_headers=["Content-Type", "Authorization", "X-Requested-With"],
    methods=["GET", "POST", "OPTIONS", "PUT", "DELETE"]
)


@app.errorhandler(Exception)
def handle_global_exception(e):
    """Prevent CORS failure on unhandled backend exceptions."""
    print("[-] SERVER EXCEPTION TRACEBACK:")
    traceback.print_exc()
    response = jsonify({"success": False, "message": str(e)})
    response.status_code = 500
    response.headers["Access-Control-Allow-Origin"] = "*"
    return response


BASE_DIR = os.path.dirname(__file__)
DB_PATH = os.path.abspath(os.path.join(BASE_DIR, "../database/users.db"))
CSV_PATH = os.path.abspath(os.path.join(BASE_DIR, "../data/pets.csv"))

SENDER_EMAIL = (os.getenv("SENDER_EMAIL") or "").strip()
APP_PASSWORD = (os.getenv("APP_PASSWORD") or "").replace(" ", "").strip()
JWT_SECRET = os.getenv("JWT_SECRET", "default_fallback_secret_key")

PENDING_SIGNUPS = {}


def init_db():
    """Ensure database directory and tables exist on launch."""
    db_dir = os.path.dirname(DB_PATH)
    if not os.path.exists(db_dir):
        os.makedirs(db_dir, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS adoptions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            request_id TEXT UNIQUE,
            user_id INTEGER,
            pet_id TEXT,
            pet_name TEXT,
            status TEXT,
            request_date TEXT,
            message TEXT
        )
    """)
    conn.commit()
    conn.close()


init_db()


# ==================================================
# JWT AUTHORIZATION DECORATOR
# ==================================================
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]

        if not token:
            return jsonify({"success": False, "message": "Authentication token missing!"}), 401

        try:
            data = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
            current_user_id = data["user_id"]
        except jwt.ExpiredSignatureError:
            return jsonify({"success": False, "message": "Session expired. Please log in again."}), 401
        except jwt.InvalidTokenError:
            return jsonify({"success": False, "message": "Invalid authentication token."}), 401

        return f(current_user_id, *args, **kwargs)

    return decorated


def load_pets_dictionary():
    pets_dict = {}
    if os.path.exists(CSV_PATH):
        try:
            with open(CSV_PATH, mode='r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    data = dict(row)
                    pid = data.get("PetID", "").strip()
                    if pid:
                        name = data.get("Name", "").strip()
                        if not name or name == "NaN" or name.lower() == "nan":
                            data["Name"] = "Unnamed Companion"
                        else:
                            data["Name"] = name
                        pets_dict[pid] = data
        except Exception as e:
            print(f"[-] Failed to load lookup reference dictionary: {e}")
    return pets_dict


# ==================================================
# LIVE INVENTORY & ML INTERFACES
# ==================================================
@app.route("/pets", methods=["GET"])
def get_all_pets():
    if request.args.get("all") == "true":
        try:
            pets_list = []
            if os.path.exists(CSV_PATH):
                with open(CSV_PATH, mode='r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        pet_data = dict(row)
                        if not pet_data.get("Name") or pet_data["Name"] == "NaN" or pet_data["Name"].lower() == "nan":
                            pet_data["Name"] = "Unnamed Companion"
                        pets_list.append(pet_data)

            auth_header = request.headers.get("Authorization")
            user_id = None
            if auth_header and auth_header.startswith("Bearer "):
                try:
                    token = auth_header.split(" ")[1]
                    decoded = jwt.decode(
                        token, JWT_SECRET, algorithms=["HS256"])
                    user_id = decoded.get("user_id")
                except Exception:
                    pass

            if user_id:
                conn = sqlite3.connect(DB_PATH)
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT pet_id FROM adoptions WHERE user_id = ?", (user_id,))
                adopted_pet_ids = {str(row[0]).strip()
                                   for row in cursor.fetchall()}
                conn.close()
                for pet in pets_list:
                    pet["hasAdopted"] = str(
                        pet.get("PetID", "")).strip() in adopted_pet_ids
            return jsonify(pets_list)
        except Exception as e:
            return jsonify([]), 500

    page = int(request.args.get("page", 1))
    search = request.args.get("search", "").strip().lower()
    pet_type = request.args.get("type", "").strip()
    per_page = 20
    offset = (page - 1) * per_page

    try:
        filtered_pets = []
        if os.path.exists(CSV_PATH):
            with open(CSV_PATH, mode='r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    pet_data = dict(row)
                    if not pet_data.get("Name") or pet_data["Name"] == "NaN" or pet_data["Name"].lower() == "nan":
                        pet_data["Name"] = "Unnamed Companion"
                    name = pet_data.get("Name", "").lower()
                    breed = pet_data.get("Breed", "").lower()
                    if search and (search not in name and search not in breed):
                        continue
                    p_type = pet_data.get("Type", "")
                    if pet_type and pet_type != "All" and p_type.lower() != pet_type.lower():
                        continue
                    filtered_pets.append(pet_data)

        total_records = len(filtered_pets)
        total_pages = max(1, (total_records + per_page - 1) // per_page)
        return jsonify({"pets": filtered_pets[offset:offset + per_page], "total_pages": total_pages})
    except Exception as err:
        return jsonify({"pets": [], "total_pages": 1}), 500


@app.route("/recommend", methods=["POST"])
def recommend_pets():
    user_answers = request.json or {}
    try:
        from recommendation import recommend
        return jsonify(recommend(user_answers)[:20])
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ==================================================
# PRODUCTION LIVE GMAIL OTP SIGNUP ROUTE
# ==================================================
@app.route("/signup", methods=["POST"])
def user_signup():
    data = request.json or {}
    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "").strip()

    if not name or not email or not password:
        return jsonify({"success": False, "message": "All fields (name, email, password) are required."}), 400

    # Flexible email match allowing standard valid email structures
    if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email):
        return jsonify({"success": False, "message": "Please enter a valid email address."}), 400

    init_db()  # Ensure table readiness prior to reading user data
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
    existing = cursor.fetchone()
    conn.close()

    if existing:
        return jsonify({"success": False, "message": "This email address is already registered."}), 400

    generated_otp = str(random.randint(100000, 999999))

    # Fallback mode when SENDER_EMAIL or APP_PASSWORD are not configured in environment
    if not SENDER_EMAIL or not APP_PASSWORD:
        print("[-] WARNING: Email environment variables missing. Bypassing live SMTP dispatch for test flow.")
        PENDING_SIGNUPS[email] = {
            "name": name,
            "password": password,
            "otp": generated_otp
        }
        print(
            f"[TEST OTP GENERATED] Verification code for {email}: {generated_otp}")
        return jsonify({
            "success": True,
            "requiresVerification": True,
            "message": f"Verification code generated (Dev mode OTP: {generated_otp})"
        })

    try:
        msg = MIMEText(
            f"Hello {name},\n\nYour Starring Pet Adoption Portal security authorization code is: {generated_otp}\n\nIf you did not request this code, please disregard this transmission.")
        msg["Subject"] = "🔐 Starring Portal Authorization Token"
        msg["From"] = SENDER_EMAIL
        msg["To"] = email

        server = smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=10)
        server.login(SENDER_EMAIL, APP_PASSWORD)
        server.sendmail(SENDER_EMAIL, [email], msg.as_string())
        server.quit()

        PENDING_SIGNUPS[email] = {
            "name": name,
            "password": password,
            "otp": generated_otp
        }

        print(f"[LIVE EMAIL ROUTED] Verification code sent to {email}")

        return jsonify({
            "success": True,
            "requiresVerification": True,
            "message": "A 6-digit security verification token has been sent to your inbox."
        })

    except Exception as smtp_err:
        print("[-] LIVE SMTP FAILURE TRACEBACK:")
        traceback.print_exc()
        return jsonify({
            "success": False,
            "message": f"SMTP delivery failed: {str(smtp_err)}"
        }), 400


@app.route("/verify-otp", methods=["POST"])
def verify_signup_otp():
    data = request.json or {}
    email = data.get("email", "").strip().lower()
    submitted_otp = data.get("otp", "").strip()

    if email not in PENDING_SIGNUPS:
        return jsonify({"success": False, "message": "Session expired. Restart registration."}), 400

    saved_session = PENDING_SIGNUPS[email]
    if submitted_otp != saved_session["otp"]:
        return jsonify({"success": False, "message": "Invalid verification token. Access denied."}), 400

    hashed_password = generate_password_hash(saved_session["password"])

    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO users(name, email, password) VALUES(?,?,?)",
                       (saved_session["name"], email, hashed_password))
        conn.commit()
        conn.close()
        del PENDING_SIGNUPS[email]
        return jsonify({"success": True, "message": "Account verified and registered successfully!"})
    except Exception as e:
        conn.close()
        print(f"[-] Database Error on OTP verification: {e}")
        return jsonify({"success": False, "message": "Database transaction failure."}), 500


# ==================================================
# LOGIN & TRANSACTION ENGINES
# ==================================================
@app.route("/login", methods=["POST"])
def user_login():
    data = request.json or {}
    email = data.get("email", "").strip().lower()
    password = data.get("password", "").strip()

    if not email or not password:
        return jsonify({"success": False, "message": "Email and password are required."}), 400

    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email=?", (email,))
    user = cursor.fetchone()
    conn.close()

    if user and check_password_hash(user["password"], password):
        user_dict = dict(user)

        token_payload = {
            "user_id": user_dict["id"],
            "email": user_dict["email"],
            "exp": datetime.now(timezone.utc) + timedelta(hours=24)
        }
        token = jwt.encode(token_payload, JWT_SECRET, algorithm="HS256")

        return jsonify({
            "success": True,
            "token": token,
            "id": user_dict["id"],
            "name": user_dict["name"],
            "email": user_dict["email"]
        })

    return jsonify({"success": False, "message": "Invalid authentication credentials"}), 401


@app.route('/adopt', methods=['POST'])
@token_required
def adopt_pet(current_user):
    try:
        data = request.get_json() or {}
        pet_id = str(data.get('pet_id', ''))
        pet_name = str(data.get('pet_name', 'Companion'))
        message = str(data.get('message', ''))

        if not pet_id:
            return jsonify({'success': False, 'message': 'Pet ID is required.'}), 400

        if isinstance(current_user, dict):
            user_id = str(current_user.get('id')
                          or current_user.get('user_id'))
        else:
            user_id = str(current_user)

        request_id = "ADP-" + str(uuid.uuid4())[:8].upper()
        current_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        init_db()
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute(
            """INSERT INTO adoptions (request_id, user_id, pet_id, pet_name, status, request_date, message)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (request_id, user_id, pet_id, pet_name,
             "Pending", current_date, message)
        )
        conn.commit()
        conn.close()

        return jsonify({
            'success': True,
            'message': 'Adoption inquiry submitted successfully!',
            'request': request_id,
            'request_id': request_id
        }), 200

    except Exception as e:
        print(f"[-] Error in /adopt: {e}")
        return jsonify({'success': False, 'message': f"Server error: {str(e)}"}), 500


@app.route('/user-adoptions', methods=['GET'])
@token_required
def get_user_adoptions(current_user):
    try:
        if isinstance(current_user, dict):
            user_id = str(current_user.get('id')
                          or current_user.get('user_id'))
        else:
            user_id = str(current_user)

        init_db()
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM adoptions WHERE user_id = ? OR user_id = ? ORDER BY id DESC",
            (user_id, int(user_id) if user_id.isdigit() else user_id)
        )
        rows = cursor.fetchall()
        conn.close()

        adoptions = [dict(row) for row in rows]
        return jsonify({'success': True, 'adoptions': adoptions}), 200

    except Exception as e:
        print(f"[-] Error in /user-adoptions: {e}")
        return jsonify({'success': False, 'adoptions': [], 'message': str(e)}), 500


@app.route("/match-single", methods=["POST"])
def match_single_pet():
    data = request.json or {}
    pet_id = str(data.get("pet_id", "")).strip()
    user_quiz = data.get("quiz_answers", {})

    pets_dict = load_pets_dictionary()
    pet = pets_dict.get(pet_id)

    if not pet:
        return jsonify({"success": False, "message": "Pet not found"}), 404

    try:
        from recommendation import map_quiz_to_features
        import joblib

        feature_columns = joblib.load(
            os.path.join(BASE_DIR, "feature_columns.pkl") if os.path.exists(os.path.join(BASE_DIR, "feature_columns.pkl"))
            else os.path.join(BASE_DIR, "../feature_columns.pkl")
        )
        mapped_answers = map_quiz_to_features(user_quiz)

        matches = 0
        total_eval = 0

        for col in feature_columns:
            u_val = mapped_answers.get(col, "No Preference")
            p_val = str(pet.get(col, "")).strip()
            if u_val != "No Preference":
                total_eval += 1
                if u_val.lower() == p_val.lower():
                    matches += 1

        if total_eval > 0:
            compatibility = int((matches / total_eval) * 100)
        else:
            compatibility = 85

        compatibility = max(60, min(compatibility, 98))

    except Exception as e:
        print(f"[-] Match single error: {e}")
        compatibility = 75

    return jsonify({
        "success": True,
        "pet_name": pet.get("Name", "this companion"),
        "compatibility": compatibility,
        "pet_details": pet
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
