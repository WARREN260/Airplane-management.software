"""Authentication routes (Google OAuth + demo login)."""

from __future__ import annotations

from datetime import datetime

from authlib.integrations.flask_client import OAuth
from flask import Blueprint, current_app, flash, redirect, session, url_for
from flask_login import login_user, logout_user

from aerox.web.database import ActivityLog, User, db

auth_bp = Blueprint("auth", __name__)
oauth = OAuth()


def init_oauth(app):
    oauth.init_app(app)
    if app.config["GOOGLE_CLIENT_ID"]:
        oauth.register(
            name="google",
            client_id=app.config["GOOGLE_CLIENT_ID"],
            client_secret=app.config["GOOGLE_CLIENT_SECRET"],
            server_metadata_url=app.config["GOOGLE_DISCOVERY_URL"],
            client_kwargs={"scope": "openid email profile"},
        )


@auth_bp.route("/login")
def login():
    if current_app.config["GOOGLE_CLIENT_ID"]:
        redirect_uri = url_for("auth.google_callback", _external=True)
        return oauth.google.authorize_redirect(redirect_uri)
    return redirect(url_for("auth.demo_login"))


@auth_bp.route("/login/callback")
def google_callback():
    try:
        token = oauth.google.authorize_access_token()
        user_info = token.get("userinfo")
        if not user_info:
            resp = oauth.google.get("https://openidconnect.googleapis.com/v1/userinfo")
            user_info = resp.json()

        user = User.query.filter_by(google_id=user_info["sub"]).first()
        if not user:
            user = User.query.filter_by(email=user_info["email"]).first()

        if not user:
            role = "admin" if user_info["email"] in current_app.config.get(
                "AEROX_ADMIN_EMAILS", []
            ) else "passenger"
            user = User(
                google_id=user_info["sub"],
                email=user_info["email"],
                name=user_info.get("name", user_info["email"]),
                picture=user_info.get("picture"),
                role=role,
            )
            db.session.add(user)
            _log_activity(None, "signup", "user", None, f"New user: {user.email}")
        else:
            user.google_id = user_info["sub"]
            user.last_login = datetime.utcnow()
            if user_info.get("picture"):
                user.picture = user_info["picture"]

        db.session.commit()
        login_user(user)
        _log_activity(user.id, "login", "user", str(user.id), f"Google login: {user.email}")
        flash(f"Welcome, {user.name}!", "success")
    except Exception as exc:
        flash(f"Login failed: {exc}", "error")
        return redirect(url_for("main.index"))

    return redirect(url_for("main.dashboard"))


@auth_bp.route("/login/demo")
def demo_login():
    user = User.query.filter_by(email="demo@aerox.local").first()
    if not user:
        user = User(
            email="demo@aerox.local",
            name="Demo User",
            role="admin",
        )
        db.session.add(user)
        db.session.commit()
    user.last_login = datetime.utcnow()
    db.session.commit()
    login_user(user)
    _log_activity(user.id, "login", "user", str(user.id), "Demo login")
    flash(f"Welcome, {user.name}! (demo mode)", "success")
    return redirect(url_for("main.dashboard"))


@auth_bp.route("/logout")
def logout():
    logout_user()
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.index"))


def _log_activity(user_id, action, entity_type, entity_id, details):
    log = ActivityLog(
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        details=details,
    )
    db.session.add(log)
    db.session.commit()
