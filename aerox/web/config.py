"""AeroX configuration."""

from __future__ import annotations

import os


class Config:
    SECRET_KEY = os.environ.get("AEROX_SECRET_KEY", "aerox-dev-secret-change-me")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///aerox.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Google OAuth
    GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID", "")
    GOOGLE_CLIENT_SECRET = os.environ.get("GOOGLE_CLIENT_SECRET", "")
    GOOGLE_DISCOVERY_URL = "https://accounts.google.com/.well-known/openid-configuration"

    # App settings
    AEROX_ADMIN_EMAILS = os.environ.get("AEROX_ADMIN_EMAILS", "").split(",")
