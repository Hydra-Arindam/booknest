from urllib.parse import urlparse

from email_validator import EmailNotValidError, validate_email
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash

from ..extensions import db, limiter
from ..models import ReadingList, User

auth_bp = Blueprint("auth", __name__)


def _safe_next_url(target):
    if not target:
        return None
    parsed = urlparse(target)
    if parsed.scheme or parsed.netloc or not target.startswith("/") or target.startswith("//"):
        return None
    return target


@auth_bp.route("/register", methods=["GET", "POST"])
@limiter.limit("20 per minute")
def register():
    if current_user.is_authenticated:
        return redirect(url_for("library.dashboard"))

    if request.method == "POST":
        full_name = (request.form.get("full_name") or "").strip()
        raw_email = (request.form.get("email") or "").strip()
        password = request.form.get("password") or ""

        if len(full_name) < 2 or len(full_name) > 120:
            flash("Please enter your full name (2–120 characters).", "danger")
            return render_template("auth/register.html", full_name=full_name, email=raw_email), 400

        try:
            normalized_email = validate_email(raw_email, check_deliverability=False).normalized.lower()
        except EmailNotValidError:
            flash("Please enter a valid email address.", "danger")
            return render_template("auth/register.html", full_name=full_name, email=raw_email), 400

        if len(password) < 8:
            flash("Password must be at least 8 characters long.", "danger")
            return render_template("auth/register.html", full_name=full_name, email=raw_email), 400

        if db.session.query(User).filter(User.email == normalized_email).first():
            flash("An account with this email already exists. Please sign in.", "warning")
            return redirect(url_for("auth.login"))

        user = User(
            full_name=full_name,
            email=normalized_email,
            password_hash=generate_password_hash(password),
            role="reader",
        )
        db.session.add(user)
        db.session.flush()
        db.session.add(
            ReadingList(
                user_id=user.id,
                name="Want to Read",
                description="Your personal reading queue.",
                is_public=False,
            )
        )
        db.session.commit()
        login_user(user, remember=True)
        flash("Welcome to BOOKNEST! Your account is ready.", "success")
        return redirect(url_for("library.dashboard"))

    return render_template("auth/register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
@limiter.limit("30 per minute")
def login():
    if current_user.is_authenticated:
        return redirect(url_for("library.dashboard"))

    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        remember = request.form.get("remember") == "1"

        user = db.session.query(User).filter(User.email == email).first()
        if not user or not check_password_hash(user.password_hash, password):
            flash("Invalid email or password.", "danger")
            return render_template("auth/login.html", email=email), 401

        if not user.is_active_account:
            flash("This account is currently disabled.", "danger")
            return render_template("auth/login.html", email=email), 403

        login_user(user, remember=remember)
        flash(f"Welcome back, {user.full_name}!", "success")
        next_target = _safe_next_url(request.form.get("next") or request.args.get("next"))
        return redirect(next_target or url_for("library.dashboard"))

    return render_template("auth/login.html", next=request.args.get("next", ""))


@auth_bp.post("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been signed out.", "info")
    return redirect(url_for("main.index"))


@auth_bp.route("/account", methods=["GET", "POST"])
@login_required
def account():
    if request.method == "POST":
        full_name = (request.form.get("full_name") or "").strip()
        bio = (request.form.get("bio") or "").strip()
        if len(full_name) < 2 or len(full_name) > 120:
            flash("Full name must be between 2 and 120 characters.", "danger")
            return render_template("auth/account.html"), 400
        current_user.full_name = full_name
        current_user.bio = bio[:500] if bio else None
        db.session.commit()
        flash("Profile updated.", "success")
        return redirect(url_for("auth.account"))

    return render_template("auth/account.html")
