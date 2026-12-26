
import os
import io
import base64

import pyotp
import qrcode

from flask import (
    Flask,
    request,
    render_template,
    redirect,
    url_for,
    flash,
    session
)

from flask_bcrypt import Bcrypt
from flask_wtf.csrf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from dotenv import load_dotenv

from database import init_db, create_user, get_db_connection


# ----------------------------------
# 1. APPLICATION CONFIGURATION
# ----------------------------------

load_dotenv()

app = Flask(__name__)

app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

if not app.config["SECRET_KEY"]:
    raise RuntimeError("SECRET_KEY is missing. Check your .env file.")

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


# ----------------------------------
# 2. SECURITY INITIALIZATION
# ----------------------------------

bcrypt = Bcrypt(app)

csrf = CSRFProtect(app)

limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["200 per day", "50 per hour"]
)


# ----------------------------------
# 3. HOME ROUTE
# ----------------------------------

@app.route("/")
def home():
    return redirect(url_for("login"))


# ----------------------------------
# 4. USER REGISTRATION
# ----------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not username or not email or not password:
            flash("All fields are required!", "error")

        elif "@" not in email:
            flash("Enter a valid email address!", "error")

        elif len(password) < 8:
            flash("Password must contain at least 8 characters!", "error")

        elif password != confirm_password:
            flash("Passwords do not match!", "error")

        else:

            password_hash = bcrypt.generate_password_hash(
                password
            ).decode("utf-8")

            success = create_user(
                username,
                email,
                password_hash
            )

            if success:
                flash(
                    "Registration successful! Please login.",
                    "success"
                )

                return redirect(url_for("login"))

            else:
                flash(
                    "Username or email already exists!",
                    "error"
                )

    return render_template("register.html")


# ----------------------------------
# 5. USER LOGIN
# ----------------------------------

@app.route("/login", methods=["GET", "POST"])
@limiter.limit("5 per minute", methods=["POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        connection = get_db_connection()

        user = connection.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        connection.close()

        if user and bcrypt.check_password_hash(
            user["password_hash"],
            password
        ):

            session.clear()

            if user["is_2fa_enabled"]:

                session["pending_2fa_user_id"] = user["id"]

                return redirect(url_for("verify_2fa"))

            session["user_id"] = user["id"]
            session["username"] = user["username"]

            return redirect(url_for("dashboard"))

        flash("Invalid username or password!", "error")

    return render_template("login.html")


# ----------------------------------
# 6. TWO-FACTOR AUTHENTICATION SETUP
# ----------------------------------

@app.route("/setup-2fa", methods=["GET", "POST"])
def setup_2fa():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    user = connection.execute(
        "SELECT * FROM users WHERE id = ?",
        (session["user_id"],)
    ).fetchone()

    if not user:
        connection.close()
        session.clear()
        return redirect(url_for("login"))

    if user["is_2fa_enabled"]:
        connection.close()

        flash(
            "Two-factor authentication is already enabled.",
            "error"
        )

        return redirect(url_for("dashboard"))

    if not user["totp_secret"]:

        secret = pyotp.random_base32()

        connection.execute(
            "UPDATE users SET totp_secret = ? WHERE id = ?",
            (secret, session["user_id"])
        )

        connection.commit()

    else:
        secret = user["totp_secret"]

    connection.close()

    totp = pyotp.TOTP(secret)

    provisioning_uri = totp.provisioning_uri(
        name=user["email"],
        issuer_name="Secure Login System"
    )

    qr = qrcode.make(provisioning_uri)

    image_buffer = io.BytesIO()

    qr.save(image_buffer, format="PNG")

    qr_image = base64.b64encode(
        image_buffer.getvalue()
    ).decode("utf-8")

    if request.method == "POST":

        otp = request.form.get("otp", "").strip()

        if totp.verify(otp, valid_window=1):

            connection = get_db_connection()

            connection.execute(
                "UPDATE users SET is_2fa_enabled = 1 WHERE id = ?",
                (session["user_id"],)
            )

            connection.commit()
            connection.close()

            flash(
                "Two-factor authentication enabled successfully!",
                "success"
            )

            return redirect(url_for("dashboard"))

        flash("Invalid authentication code!", "error")

    return render_template(
        "setup_2fa.html",
        qr_image=qr_image
    )


# ----------------------------------
# 7. TWO-FACTOR LOGIN VERIFICATION
# ----------------------------------

@app.route("/verify-2fa", methods=["GET", "POST"])
@limiter.limit("5 per minute", methods=["POST"])
def verify_2fa():

    pending_user_id = session.get("pending_2fa_user_id")

    if not pending_user_id:
        return redirect(url_for("login"))

    if request.method == "POST":

        otp = request.form.get("otp", "").strip()

        connection = get_db_connection()

        user = connection.execute(
            """
            SELECT * FROM users
            WHERE id = ? AND is_2fa_enabled = 1
            """,
            (pending_user_id,)
        ).fetchone()

        connection.close()

        if user and user["totp_secret"]:

            totp = pyotp.TOTP(user["totp_secret"])

            if totp.verify(otp, valid_window=1):

                session.clear()

                session["user_id"] = user["id"]
                session["username"] = user["username"]

                return redirect(url_for("dashboard"))

        flash("Invalid authentication code!", "error")

    return render_template("verify_2fa.html")


# ----------------------------------
# 8. PROTECTED DASHBOARD
# ----------------------------------

@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_template("dashboard.html")


# ----------------------------------
# 9. LOGOUT
# ----------------------------------

@app.route("/logout")
def logout():

    session.clear()

    flash("You have been logged out successfully!", "success")

    return redirect(url_for("login"))


# ----------------------------------
# 10. RUN APPLICATION
# ----------------------------------

if __name__ == "__main__":

    init_db()

    app.run(debug=True)
