"""Application settings for Careline."""

import os
import secrets

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")


def load_secret_key():
    """Create a stable local secret so sessions survive a restart."""
    os.makedirs(INSTANCE_DIR, exist_ok=True)
    path = os.path.join(INSTANCE_DIR, ".secret")
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(secrets.token_hex(32))
    with open(path, encoding="utf-8") as handle:
        return handle.read().strip()


# Demo staff accounts. Passwords are hashed before they are stored.
# They are shown on the staff sign-in page so the prototype can be demonstrated.
DEMO_ACCOUNTS = (
    {
        "username": "admin",
        "password": "Careline@2026",
        "full_name": "Asha Menon",
        "role_label": "Supervisor",
        "can_prioritize": 1,
    },
    {
        "username": "desk",
        "password": "Desk@2026",
        "full_name": "Rohan Iyer",
        "role_label": "Front desk",
        "can_prioritize": 0,
    },
)


class Config:
    SECRET_KEY = os.environ.get("CARELINE_SECRET_KEY") or load_secret_key()
    DATABASE_PATH = os.environ.get("CARELINE_DB") or os.path.join(INSTANCE_DIR, "queue.db")
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    WTF_CSRF_TIME_LIMIT = None
    MAX_CONTENT_LENGTH = 1 * 1024 * 1024
    JSON_SORT_KEYS = False


CLINIC = {
    "name": "Harbourview Outpatient Centre",
    "product": "Careline",
    "address": "48 Harbour Road, Ernakulam, Kochi 682011",
    "phone": "+91 484 400 2180",
    "email": "careline@harbourview.example",
    "hours": "Open today · 8:00–18:00",
}
