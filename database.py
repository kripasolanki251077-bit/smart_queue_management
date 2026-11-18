"""SQLite storage, queue rules, and demo data for Careline."""

import random
import re
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta

from werkzeug.security import check_password_hash, generate_password_hash

from config import DEMO_ACCOUNTS, Config

STATUSES = ("waiting", "serving", "completed", "skipped", "cancelled")
NAME_RE = re.compile(r"^[A-Za-z][A-Za-z .'-]{1,78}$")
MOBILE_RE = re.compile(r"^[6-9]\d{9}$")

DEPARTMENTS = [
    ("GM", "General Medicine", "New symptoms, follow-ups, and prescription reviews.", "Ground floor, Wing A", 12),
    ("CD", "Cardiology", "Heart checks, ECG review, and cardiac follow-up.", "Level 2, Wing B", 18),
    ("OR", "Orthopedics", "Bone, joint, and fracture reviews.", "Level 1, Wing C", 15),
    ("PD", "Pediatrics", "Children’s consultations and vaccination advice.", "Ground floor, Wing D", 12),
    ("DM", "Dermatology", "Skin, hair, and follow-up consultations.", "Level 2, Wing A", 10),
    ("EN", "ENT", "Ear, nose, and throat consultations.", "Level 1, Wing A", 10),
    ("LB", "Laboratory", "Sample collection and report handover.", "Ground floor, Diagnostic block", 8),
    ("OP", "Ophthalmology", "Vision tests and eye follow-ups.", "Level 3, Wing B", 14),
]

SERVICES = {
    "GM": [("New consultation", 15), ("Follow-up visit", 10), ("Prescription renewal", 8)],
    "CD": [("New consultation", 20), ("ECG review", 15), ("Follow-up visit", 12)],
    "OR": [("Fracture review", 15), ("Joint consultation", 18), ("Follow-up visit", 12)],
    "PD": [("Acute illness", 12), ("Well-child visit", 15), ("Vaccination advice", 8)],
    "DM": [("Skin consultation", 12), ("Follow-up visit", 8)],
    "EN": [("Ear consultation", 12), ("Throat consultation", 10)],
    "LB": [("Blood sample", 8), ("Report collection", 5)],
    "OP": [("Vision test", 15), ("Follow-up visit", 10)],
}


def _now():
    return datetime.now().replace(microsecond=0)


def _stamp(value):
    return value.strftime("%Y-%m-%d %H:%M:%S")


def _today():
    return _now().strftime("%Y-%m-%d")


def connect():
    connection = sqlite3.connect(Config.DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


@contextmanager
def get_db(write=False):
    connection = connect()
    try:
        if write:
            connection.execute("BEGIN IMMEDIATE")
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def init_db():
    import os

    os.makedirs(os.path.dirname(Config.DATABASE_PATH), exist_ok=True)
    with get_db(write=True) as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                full_name TEXT NOT NULL,
                role_label TEXT NOT NULL,
                can_prioritize INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS departments (
                id INTEGER PRIMARY KEY,
                code TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL,
                description TEXT NOT NULL,
                floor_label TEXT NOT NULL,
                avg_minutes INTEGER NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS services (
                id INTEGER PRIMARY KEY,
                department_id INTEGER NOT NULL REFERENCES departments(id),
                name TEXT NOT NULL,
                duration_minutes INTEGER NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY,
                full_name TEXT NOT NULL,
                mobile TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS tokens (
                id INTEGER PRIMARY KEY,
                public_ref TEXT NOT NULL UNIQUE,
                token_code TEXT NOT NULL,
                daily_number INTEGER NOT NULL,
                department_id INTEGER NOT NULL REFERENCES departments(id),
                service_id INTEGER NOT NULL REFERENCES services(id),
                patient_id INTEGER NOT NULL REFERENCES patients(id),
                status TEXT NOT NULL CHECK (status IN ('waiting','serving','completed','skipped','cancelled')),
                is_priority INTEGER NOT NULL DEFAULT 0,
                ahead_at_join INTEGER NOT NULL DEFAULT 0,
                service_date TEXT NOT NULL,
                joined_at TEXT NOT NULL,
                called_at TEXT,
                completed_at TEXT,
                UNIQUE (department_id, service_date, daily_number)
            );

            CREATE TABLE IF NOT EXISTS queue_events (
                id INTEGER PRIMARY KEY,
                token_id INTEGER NOT NULL REFERENCES tokens(id),
                action TEXT NOT NULL,
                actor TEXT NOT NULL,
                admin_id INTEGER REFERENCES admins(id),
                detail TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_tokens_status ON tokens(department_id, status);
            CREATE INDEX IF NOT EXISTS idx_tokens_patient ON tokens(patient_id);
            CREATE INDEX IF NOT EXISTS idx_events_token ON queue_events(token_id);
            """
        )
        _seed(connection)


def _seed(connection):
    existing = connection.execute("SELECT COUNT(*) AS c FROM departments").fetchone()["c"]
    if existing:
        return

    now = _stamp(_now())
    for code, name, description, floor_label, avg_minutes in DEPARTMENTS:
        connection.execute(
            """
            INSERT INTO departments (code, name, description, floor_label, avg_minutes, is_active)
            VALUES (?, ?, ?, ?, ?, 1)
            """,
            (code, name, description, floor_label, avg_minutes),
        )
    departments = {
        row["code"]: row["id"]
        for row in connection.execute("SELECT id, code FROM departments")
    }
    for code, items in SERVICES.items():
        for name, duration in items:
            connection.execute(
                """
                INSERT INTO services (department_id, name, duration_minutes, is_active)
                VALUES (?, ?, ?, 1)
                """,
                (departments[code], name, duration),
            )
    for account in DEMO_ACCOUNTS:
        connection.execute(
            """
            INSERT INTO admins (username, password_hash, full_name, role_label, can_prioritize, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                account["username"],
                generate_password_hash(account["password"]),
                account["full_name"],
                account["role_label"],
                account["can_prioritize"],
                now,
            ),
        )
    _seed_demo_activity(connection, departments)


def _seed_demo_activity(connection, departments):
    """Historical visits make analytics meaningful the first time the app opens."""
    services = {}
    for row in connection.execute("SELECT id, department_id, name, duration_minutes FROM services"):
        services.setdefault(row["department_id"], []).append(dict(row))

    admin_id = connection.execute("SELECT id FROM admins WHERE username = 'admin'").fetchone()["id"]
    rng = random.Random(18)
    first_names = [
        "Ananya", "Joseph", "Fatima", "Vikram", "Sana", "Meenakshi", "Harish",
        "Leela", "Arun", "Devika", "Nithin", "Priya", "Omar", "Gayathri", "Ravi",
        "Isha", "Kiran", "Neha", "Abdul", "Sara",
    ]
    last_names = [
        "Krishnan", "Mathew", "Noor", "Shah", "Qureshi", "Iyer", "Menon",
        "Thomas", "Nambiar", "Rao", "Pillai", "Das", "Fernandez", "Khan", "Bose",
    ]
    mobile_n = 120
    now = _now()
    today = now.date()

    def add_patient():
        nonlocal mobile_n
        mobile_n += 1
        name = f"{rng.choice(first_names)} {rng.choice(last_names)}"
        mobile = str(9000000000 + mobile_n)
        created = _stamp(now - timedelta(days=rng.randint(0, 6)))
        cursor = connection.execute(
            "INSERT INTO patients (full_name, mobile, created_at) VALUES (?, ?, ?)",
            (name, mobile, created),
        )
        return cursor.lastrowid, name

    def add_token(department_id, service, patient_id, status, joined, called=None, completed=None, priority=0):
        service_date = joined.strftime("%Y-%m-%d")
        number = connection.execute(
            """
            SELECT COALESCE(MAX(daily_number), 0) + 1 AS n
            FROM tokens WHERE department_id = ? AND service_date = ?
            """,
            (department_id, service_date),
        ).fetchone()["n"]
        code = connection.execute(
            "SELECT code FROM departments WHERE id = ?", (department_id,)
        ).fetchone()["code"]
        token_code = f"{code}-{number:03d}"
        cursor = connection.execute(
            """
            INSERT INTO tokens (
                public_ref, token_code, daily_number, department_id, service_id, patient_id,
                status, is_priority, ahead_at_join, service_date, joined_at, called_at, completed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                _new_ref(connection),
                token_code,
                number,
                department_id,
                service["id"],
                patient_id,
                status,
                priority,
                rng.randint(1, 8),
                service_date,
                _stamp(joined),
                _stamp(called) if called else None,
                _stamp(completed) if completed else None,
            ),
        )
        token_id = cursor.lastrowid
        connection.execute(
            """
            INSERT INTO queue_events (token_id, action, actor, admin_id, detail, created_at)
            VALUES (?, 'joined', 'patient', NULL, 'Joined the department queue', ?)
            """,
            (token_id, _stamp(joined)),
        )
        if called:
            connection.execute(
                """
                INSERT INTO queue_events (token_id, action, actor, admin_id, detail, created_at)
                VALUES (?, 'called', 'admin', ?, 'Called to the desk', ?)
                """,
                (token_id, admin_id, _stamp(called)),
            )
        if status == "completed" and completed:
            connection.execute(
                """
                INSERT INTO queue_events (token_id, action, actor, admin_id, detail, created_at)
                VALUES (?, 'completed', 'admin', ?, 'Visit completed', ?)
                """,
                (token_id, admin_id, _stamp(completed)),
            )
        if status == "skipped" and called:
            connection.execute(
                """
                INSERT INTO queue_events (token_id, action, actor, admin_id, detail, created_at)
                VALUES (?, 'skipped', 'admin', ?, 'Skipped by staff', ?)
                """,
                (token_id, admin_id, _stamp(called)),
            )
        return token_code

    dept_ids = list(departments.values())
    for days_ago in range(6, 0, -1):
        day = today - timedelta(days=days_ago)
        opening = datetime.combine(day, datetime.min.time()).replace(hour=8, minute=10)
        visits = rng.randint(22, 36)
        for index in range(visits):
            department_id = rng.choice(dept_ids)
            service = rng.choice(services[department_id])
            patient_id, _name = add_patient()
            joined = opening + timedelta(minutes=index * rng.randint(8, 14))
            wait = rng.randint(8, 28)
            called = joined + timedelta(minutes=wait)
            status = "skipped" if rng.random() < 0.06 else "completed"
            completed = called + timedelta(minutes=service["duration_minutes"] - rng.randint(0, 4))
            add_token(
                department_id,
                service,
                patient_id,
                status,
                joined,
                called,
                completed if status == "completed" else None,
            )

    window_start = now - timedelta(hours=4)
    if window_start.date() < today:
        window_start = datetime.combine(today, datetime.min.time())
    if (now - window_start).total_seconds() > 40 * 60:
        for index in range(12):
            department_id = rng.choice(dept_ids)
            service = rng.choice(services[department_id])
            patient_id, _name = add_patient()
            span = (now - timedelta(minutes=20) - window_start).total_seconds()
            joined = window_start + timedelta(seconds=rng.random() * max(span, 60))
            called = joined + timedelta(minutes=rng.randint(10, 22))
            if called >= now - timedelta(minutes=8):
                called = now - timedelta(minutes=rng.randint(12, 25))
                joined = called - timedelta(minutes=rng.randint(10, 20))
            completed = called + timedelta(minutes=max(5, service["duration_minutes"] // 2))
            if completed > now - timedelta(minutes=5):
                completed = now - timedelta(minutes=5)
            add_token(department_id, service, patient_id, "completed", joined, called, completed)

    live_plan = [
        ("OR", "Fracture review", 0, "serving", 36, 7),
        ("OR", "Joint consultation", 0, "waiting", 18, None),
        ("CD", "New consultation", 1, "waiting", 22, None),
        ("CD", "ECG review", 0, "waiting", 14, None),
        ("GM", "Follow-up visit", 0, "waiting", 28, None),
        ("GM", "New consultation", 0, "waiting", 16, None),
        ("PD", "Acute illness", 0, "waiting", 20, None),
        ("PD", "Vaccination advice", 0, "waiting", 9, None),
        ("DM", "Skin consultation", 0, "waiting", 12, None),
        ("LB", "Blood sample", 0, "waiting", 15, None),
        ("LB", "Report collection", 0, "waiting", 6, None),
    ]
    for code, service_name, priority, status, joined_ago, called_ago in live_plan:
        department_id = departments[code]
        service = next(item for item in services[department_id] if item["name"] == service_name)
        patient_id, _name = add_patient()
        joined = now - timedelta(minutes=joined_ago)
        called = now - timedelta(minutes=called_ago) if called_ago else None
        add_token(department_id, service, patient_id, status, joined, called, None, priority)


def _new_ref(connection):
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    while True:
        public_ref = "".join(secrets.choice(alphabet) for _ in range(8))
        found = connection.execute(
            "SELECT 1 FROM tokens WHERE public_ref = ?", (public_ref,)
        ).fetchone()
        if not found:
            return public_ref


def normalize_mobile(value):
    digits = re.sub(r"\D", "", value or "")
    if digits.startswith("91") and len(digits) == 12:
        digits = digits[2:]
    if digits.startswith("0") and len(digits) == 11:
        digits = digits[1:]
    return digits


def validate_patient(full_name, mobile):
    full_name = " ".join((full_name or "").split())
    mobile = normalize_mobile(mobile)
    errors = {}
    if not NAME_RE.match(full_name):
        errors["full_name"] = "Enter a name using letters, spaces, apostrophes, or hyphens."
    if not MOBILE_RE.match(mobile):
        errors["mobile"] = "Enter a 10-digit Indian mobile number."
    return full_name, mobile, errors


def authenticate(username, password):
    username = (username or "").strip().lower()
    with get_db() as connection:
        row = connection.execute(
            "SELECT * FROM admins WHERE username = ?", (username,)
        ).fetchone()
    if not row or not check_password_hash(row["password_hash"], password or ""):
        return None
    return {
        "id": row["id"],
        "username": row["username"],
        "full_name": row["full_name"],
        "role_label": row["role_label"],
        "can_prioritize": bool(row["can_prioritize"]),
    }


def list_departments():
    with get_db() as connection:
        return _department_board(connection)


def _department_board(connection):
    departments = [dict(row) for row in connection.execute(
        "SELECT * FROM departments WHERE is_active = 1 ORDER BY name"
    )]
    counts = {}
    for row in connection.execute(
        """
        SELECT department_id, status, COUNT(*) AS c
        FROM tokens
        WHERE status IN ('waiting', 'serving')
        GROUP BY department_id, status
        """
    ):
        counts.setdefault(row["department_id"], {})[row["status"]] = row["c"]
    serving = {}
    for row in connection.execute(
        """
        SELECT t.department_id, t.token_code
        FROM tokens t
        WHERE t.status = 'serving'
        """
    ):
        serving[row["department_id"]] = row["token_code"]
    for department in departments:
        bucket = counts.get(department["id"], {})
        department["waiting"] = bucket.get("waiting", 0)
        department["serving"] = bucket.get("serving", 0)
        department["now_serving"] = serving.get(department["id"])
        department["join_wait"] = _join_wait(connection, department["id"])
        department["services"] = [
            dict(row)
            for row in connection.execute(
                """
                SELECT id, name, duration_minutes
                FROM services
                WHERE department_id = ? AND is_active = 1
                ORDER BY name
                """,
                (department["id"],),
            )
        ]
    return departments


def _join_wait(connection, department_id):
    row = connection.execute(
        """
        SELECT COALESCE(SUM(s.duration_minutes), 0) AS mins
        FROM tokens t
        JOIN services s ON s.id = t.service_id
        WHERE t.department_id = ? AND t.status IN ('waiting', 'serving')
        """,
        (department_id,),
    ).fetchone()
    return int(row["mins"])


def public_stats():
    with get_db() as connection:
        registered = connection.execute("SELECT COUNT(*) AS c FROM patients").fetchone()["c"]
        waiting = connection.execute(
            "SELECT COUNT(*) AS c FROM tokens WHERE status = 'waiting'"
        ).fetchone()["c"]
        completed_today = connection.execute(
            "SELECT COUNT(*) AS c FROM tokens WHERE status = 'completed' AND service_date = ?",
            (_today(),),
        ).fetchone()["c"]
        average = connection.execute(
            """
            SELECT AVG((julianday(called_at) - julianday(joined_at)) * 1440.0) AS mins
            FROM tokens
            WHERE called_at IS NOT NULL AND service_date = ?
            """,
            (_today(),),
        ).fetchone()["mins"]
        return {
            "registered": registered,
            "waiting": waiting,
            "completed_today": completed_today,
            "average_wait": round(average) if average is not None else None,
        }


def create_visit(full_name, mobile, department_id, service_id):
    full_name, mobile, errors = validate_patient(full_name, mobile)
    try:
        department_id = int(department_id)
        service_id = int(service_id)
    except (TypeError, ValueError):
        errors["department"] = "Choose a department and a service."
        department_id = None
        service_id = None
    if errors:
        return {"ok": False, "errors": errors, "values": _values(full_name, mobile, department_id, service_id)}

    with get_db(write=True) as connection:
        department = connection.execute(
            "SELECT * FROM departments WHERE id = ? AND is_active = 1", (department_id,)
        ).fetchone()
        service = connection.execute(
            """
            SELECT * FROM services
            WHERE id = ? AND department_id = ? AND is_active = 1
            """,
            (service_id, department_id),
        ).fetchone()
        if not department or not service:
            return {
                "ok": False,
                "errors": {"department": "Choose a valid department and service."},
                "values": _values(full_name, mobile, department_id, service_id),
            }
        active = connection.execute(
            """
            SELECT t.public_ref, t.token_code
            FROM tokens t
            JOIN patients p ON p.id = t.patient_id
            WHERE p.mobile = ? AND t.department_id = ? AND t.status IN ('waiting', 'serving')
            """,
            (mobile, department_id),
        ).fetchone()
        if active:
            return {
                "ok": False,
                "errors": {"form": "This mobile number already has an active token in that department."},
                "existing_ref": active["public_ref"],
                "existing_code": active["token_code"],
                "values": _values(full_name, mobile, department_id, service_id),
            }
        patient = connection.execute(
            "SELECT id FROM patients WHERE mobile = ?", (mobile,)
        ).fetchone()
        joined = _now()
        if patient:
            connection.execute(
                "UPDATE patients SET full_name = ? WHERE id = ?", (full_name, patient["id"])
            )
            patient_id = patient["id"]
        else:
            cursor = connection.execute(
                "INSERT INTO patients (full_name, mobile, created_at) VALUES (?, ?, ?)",
                (full_name, mobile, _stamp(joined)),
            )
            patient_id = cursor.lastrowid

        service_date = joined.strftime("%Y-%m-%d")
        number = connection.execute(
            """
            SELECT COALESCE(MAX(daily_number), 0) + 1 AS n
            FROM tokens WHERE department_id = ? AND service_date = ?
            """,
            (department_id, service_date),
        ).fetchone()["n"]
        ahead = _people_ahead_for_new(connection, department_id)
        cursor = connection.execute(
            """
            INSERT INTO tokens (
                public_ref, token_code, daily_number, department_id, service_id, patient_id,
                status, is_priority, ahead_at_join, service_date, joined_at
            ) VALUES (?, ?, ?, ?, ?, ?, 'waiting', 0, ?, ?, ?)
            """,
            (
                _new_ref(connection),
                f"{department['code']}-{number:03d}",
                number,
                department_id,
                service_id,
                patient_id,
                ahead,
                service_date,
                _stamp(joined),
            ),
        )
        token_id = cursor.lastrowid
        _event(connection, token_id, "joined", "patient", None, f"Joined {department['name']}")
        public_ref = connection.execute(
            "SELECT public_ref FROM tokens WHERE id = ?", (token_id,)
        ).fetchone()["public_ref"]
        return {"ok": True, "public_ref": public_ref, "department_id": department_id}


def _values(full_name, mobile, department_id, service_id):
    return {
        "full_name": full_name or "",
        "mobile": mobile or "",
        "department_id": department_id or "",
        "service_id": service_id or "",
    }


def _people_ahead_for_new(connection, department_id):
    row = connection.execute(
        """
        SELECT COUNT(*) AS c FROM tokens
        WHERE department_id = ? AND status IN ('waiting', 'serving')
        """,
        (department_id,),
    ).fetchone()
    return int(row["c"])


def _event(connection, token_id, action, actor, admin_id, detail):
    connection.execute(
        """
        INSERT INTO queue_events (token_id, action, actor, admin_id, detail, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (token_id, action, actor, admin_id, detail, _stamp(_now())),
    )


def get_visit(public_ref):
    with get_db() as connection:
        return _visit_payload(connection, public_ref)


def _load_token(connection, public_ref):
    return connection.execute(
        """
        SELECT t.*, p.full_name, p.mobile, d.name AS department_name, d.code AS department_code,
               d.floor_label, s.name AS service_name, s.duration_minutes
        FROM tokens t
        JOIN patients p ON p.id = t.patient_id
        JOIN departments d ON d.id = t.department_id
        JOIN services s ON s.id = t.service_id
        WHERE t.public_ref = ?
        """,
        (public_ref,),
    ).fetchone()


def _people_ahead(connection, token):
    if token["status"] != "waiting":
        return 0
    row = connection.execute(
        """
        SELECT COUNT(*) AS c FROM tokens
        WHERE department_id = ?
          AND id != ?
          AND (
            status = 'serving'
            OR (
              status = 'waiting' AND (
                is_priority > ?
                OR (is_priority = ? AND (joined_at < ? OR (joined_at = ? AND id < ?)))
              )
            )
          )
        """,
        (
            token["department_id"],
            token["id"],
            token["is_priority"],
            token["is_priority"],
            token["joined_at"],
            token["joined_at"],
            token["id"],
        ),
    ).fetchone()
    return int(row["c"])


def _estimated_minutes(connection, token, people_ahead):
    if token["status"] != "waiting":
        return 0
    row = connection.execute(
        """
        SELECT COALESCE(SUM(s.duration_minutes), 0) AS mins
        FROM tokens t
        JOIN services s ON s.id = t.service_id
        WHERE t.department_id = ?
          AND t.id != ?
          AND (
            t.status = 'serving'
            OR (
              t.status = 'waiting' AND (
                t.is_priority > ?
                OR (t.is_priority = ? AND (t.joined_at < ? OR (t.joined_at = ? AND t.id < ?)))
              )
            )
          )
        """,
        (
            token["department_id"],
            token["id"],
            token["is_priority"],
            token["is_priority"],
            token["joined_at"],
            token["joined_at"],
            token["id"],
        ),
    ).fetchone()
    minutes = int(row["mins"])
    if minutes == 0 and people_ahead:
        minutes = people_ahead * 10
    return minutes


def _progress(token, people_ahead):
    if token["status"] in ("serving", "completed"):
        return 100
    if token["status"] != "waiting":
        return 100
    base = max(int(token["ahead_at_join"]), 1)
    progress = round(100 * (1 - (people_ahead / (base + 1))))
    return max(8, min(92, progress))


def _visit_payload(connection, public_ref, include_private=False):
    token = _load_token(connection, public_ref)
    if not token:
        return None
    ahead = _people_ahead(connection, token)
    serving = connection.execute(
        """
        SELECT token_code FROM tokens
        WHERE department_id = ? AND status = 'serving'
        ORDER BY called_at DESC LIMIT 1
        """,
        (token["department_id"],),
    ).fetchone()
    payload = {
        "public_ref": token["public_ref"],
        "token_code": token["token_code"],
        "patient_name": token["full_name"],
        "mobile_masked": "******" + token["mobile"][-4:],
        "department": {
            "id": token["department_id"],
            "name": token["department_name"],
            "code": token["department_code"],
            "floor": token["floor_label"],
        },
        "service": {
            "name": token["service_name"],
            "duration_minutes": token["duration_minutes"],
        },
        "status": token["status"],
        "status_label": _status_label(token["status"]),
        "is_priority": bool(token["is_priority"]),
        "joined_at": token["joined_at"],
        "called_at": token["called_at"],
        "completed_at": token["completed_at"],
        "people_ahead": ahead,
        "place": ahead + 1 if token["status"] == "waiting" else None,
        "estimated_minutes": _estimated_minutes(connection, token, ahead),
        "now_serving": serving["token_code"] if serving else None,
        "progress": _progress(token, ahead),
        "can_cancel": token["status"] == "waiting",
    }
    if include_private:
        payload["mobile"] = token["mobile"]
        payload["events"] = [
            dict(row)
            for row in connection.execute(
                """
                SELECT action, actor, detail, created_at
                FROM queue_events
                WHERE token_id = ?
                ORDER BY id
                """,
                (token["id"],),
            )
        ]
    return payload


def _status_label(status):
    return {
        "waiting": "Waiting",
        "serving": "Now at the desk",
        "completed": "Completed",
        "skipped": "Skipped",
        "cancelled": "Cancelled",
    }.get(status, status)


def cancel_visit(public_ref):
    with get_db(write=True) as connection:
        token = connection.execute(
            "SELECT * FROM tokens WHERE public_ref = ?", (public_ref,)
        ).fetchone()
        if not token:
            return {"ok": False, "error": "Token not found."}
        if token["status"] != "waiting":
            return {"ok": False, "error": "Only a waiting token can be cancelled."}
        connection.execute(
            "UPDATE tokens SET status = 'cancelled', completed_at = ? WHERE id = ?",
            (_stamp(_now()), token["id"]),
        )
        _event(connection, token["id"], "cancelled", "patient", None, "Cancelled by the patient")
        return {"ok": True, "department_id": token["department_id"], "token_code": token["token_code"]}


def history_for_mobile(mobile):
    mobile = normalize_mobile(mobile)
    if not MOBILE_RE.match(mobile):
        return {"ok": False, "error": "Enter the 10-digit mobile number used at registration."}
    with get_db() as connection:
        rows = connection.execute(
            """
            SELECT t.public_ref, t.token_code, t.status, t.service_date, t.joined_at, t.is_priority,
                   d.name AS department_name, s.name AS service_name
            FROM tokens t
            JOIN patients p ON p.id = t.patient_id
            JOIN departments d ON d.id = t.department_id
            JOIN services s ON s.id = t.service_id
            WHERE p.mobile = ?
            ORDER BY t.joined_at DESC
            """,
            (mobile,),
        ).fetchall()
    return {
        "ok": True,
        "mobile_masked": "******" + mobile[-4:],
        "visits": [
            {
                "public_ref": row["public_ref"],
                "token_code": row["token_code"],
                "status": row["status"],
                "status_label": _status_label(row["status"]),
                "service_date": row["service_date"],
                "joined_at": row["joined_at"],
                "department_name": row["department_name"],
                "service_name": row["service_name"],
                "is_priority": bool(row["is_priority"]),
            }
            for row in rows
        ],
    }


def _clean_query(value):
    return (value or "").strip().replace("%", "").replace("_", "")[:60]


def admin_overview(department_id, query, status):
    query = _clean_query(query)
    if status not in STATUSES and status != "all":
        status = "waiting"
    try:
        department_id = int(department_id) if department_id else None
    except (TypeError, ValueError):
        department_id = None

    with get_db() as connection:
        departments = _department_board(connection)
        stats = _admin_stats(connection)
        clauses = []
        params = []
        if department_id:
            clauses.append("t.department_id = ?")
            params.append(department_id)
        if status != "all":
            clauses.append("t.status = ?")
            params.append(status)
        if query:
            clauses.append(
                "(t.token_code LIKE ? OR p.full_name LIKE ? OR p.mobile LIKE ?)"
            )
            like = f"%{query}%"
            params.extend([like, like, like])
        where = ("WHERE " + " AND ".join(clauses)) if clauses else ""
        order = (
            "t.completed_at DESC, t.joined_at DESC"
            if status in ("completed", "skipped", "cancelled", "all")
            else "t.is_priority DESC, t.joined_at ASC, t.id ASC"
        )
        queue = [
            _queue_row(connection, row)
            for row in connection.execute(
                f"""
                SELECT t.*, p.full_name, p.mobile, d.name AS department_name, d.code AS department_code,
                       d.floor_label, s.name AS service_name, s.duration_minutes
                FROM tokens t
                JOIN patients p ON p.id = t.patient_id
                JOIN departments d ON d.id = t.department_id
                JOIN services s ON s.id = t.service_id
                {where}
                ORDER BY {order}
                LIMIT 200
                """,
                params,
            )
        ]
        serving = None
        if department_id:
            current = connection.execute(
                """
                SELECT t.public_ref FROM tokens t
                WHERE t.department_id = ? AND t.status = 'serving'
                ORDER BY t.called_at DESC LIMIT 1
                """,
                (department_id,),
            ).fetchone()
            if current:
                serving = _visit_payload(connection, current["public_ref"], include_private=True)
        waiting_count = connection.execute(
            """
            SELECT COUNT(*) AS c FROM tokens
            WHERE status = 'waiting' AND (? IS NULL OR department_id = ?)
            """,
            (department_id, department_id),
        ).fetchone()["c"]
        activity_params = []
        activity_filter = ""
        if department_id:
            activity_filter = "WHERE t.department_id = ?"
            activity_params.append(department_id)
        activity = [
            dict(row)
            for row in connection.execute(
                f"""
                SELECT e.action, e.detail, e.created_at, e.actor, t.token_code, t.public_ref,
                       p.full_name, d.name AS department_name
                FROM queue_events e
                JOIN tokens t ON t.id = e.token_id
                JOIN patients p ON p.id = t.patient_id
                JOIN departments d ON d.id = t.department_id
                {activity_filter}
                ORDER BY e.id DESC
                LIMIT 12
                """,
                activity_params,
            )
        ]
    return {
        "ok": True,
        "stats": stats,
        "departments": [
            {
                "id": item["id"],
                "code": item["code"],
                "name": item["name"],
                "floor_label": item["floor_label"],
                "waiting": item["waiting"],
                "serving": item["serving"],
                "now_serving": item["now_serving"],
            }
            for item in departments
        ],
        "serving": serving,
        "queue": queue,
        "activity": activity,
        "waiting_count": waiting_count,
        "actions": {
            "can_call": bool(department_id and waiting_count),
            "can_complete": bool(serving),
            "can_skip": bool(department_id and (serving or waiting_count)),
            "needs_department": not bool(department_id),
        },
    }


def _queue_row(connection, token):
    ahead = _people_ahead(connection, token)
    return {
        "public_ref": token["public_ref"],
        "token_code": token["token_code"],
        "patient_name": token["full_name"],
        "mobile": token["mobile"],
        "mobile_masked": "******" + token["mobile"][-4:],
        "department_name": token["department_name"],
        "service_name": token["service_name"],
        "status": token["status"],
        "status_label": _status_label(token["status"]),
        "is_priority": bool(token["is_priority"]),
        "joined_at": token["joined_at"],
        "called_at": token["called_at"],
        "people_ahead": ahead,
        "estimated_minutes": _estimated_minutes(connection, token, ahead),
    }


def _admin_stats(connection):
    today = _today()
    average = connection.execute(
        """
        SELECT AVG((julianday(called_at) - julianday(joined_at)) * 1440.0) AS mins
        FROM tokens
        WHERE called_at IS NOT NULL AND service_date = ?
        """,
        (today,),
    ).fetchone()["mins"]
    return {
        "registered": connection.execute("SELECT COUNT(*) AS c FROM patients").fetchone()["c"],
        "waiting": connection.execute(
            "SELECT COUNT(*) AS c FROM tokens WHERE status = 'waiting'"
        ).fetchone()["c"],
        "serving": connection.execute(
            "SELECT COUNT(*) AS c FROM tokens WHERE status = 'serving'"
        ).fetchone()["c"],
        "completed_today": connection.execute(
            "SELECT COUNT(*) AS c FROM tokens WHERE status = 'completed' AND service_date = ?",
            (today,),
        ).fetchone()["c"],
        "average_wait": round(average) if average is not None else None,
    }


def token_detail(public_ref):
    with get_db() as connection:
        payload = _visit_payload(connection, public_ref, include_private=True)
    if not payload:
        return None
    return payload


def _next_waiting(connection, department_id):
    return connection.execute(
        """
        SELECT * FROM tokens
        WHERE department_id = ? AND status = 'waiting'
        ORDER BY is_priority DESC, joined_at ASC, id ASC
        LIMIT 1
        """,
        (department_id,),
    ).fetchone()


def _close_serving(connection, department_id, admin_id, status, detail):
    rows = connection.execute(
        "SELECT * FROM tokens WHERE department_id = ? AND status = 'serving'",
        (department_id,),
    ).fetchall()
    closed = []
    for row in rows:
        connection.execute(
            "UPDATE tokens SET status = ?, completed_at = ? WHERE id = ?",
            (status, _stamp(_now()), row["id"]),
        )
        _event(connection, row["id"], status, "admin", admin_id, detail)
        closed.append(row["token_code"])
    return closed


def call_next(department_id, admin_id):
    with get_db(write=True) as connection:
        if not _department_exists(connection, department_id):
            return {"ok": False, "error": "Choose a department first."}
        completed = _close_serving(connection, department_id, admin_id, "completed", "Visit completed")
        nxt = _next_waiting(connection, department_id)
        if not nxt:
            if completed:
                return {
                    "ok": True,
                    "message": "Current visit completed. The counter is free.",
                    "department_id": department_id,
                }
            return {"ok": False, "error": "No patients are waiting in this department."}
        connection.execute(
            "UPDATE tokens SET status = 'serving', called_at = ? WHERE id = ?",
            (_stamp(_now()), nxt["id"]),
        )
        _event(connection, nxt["id"], "called", "admin", admin_id, "Called to the desk")
        return {
            "ok": True,
            "message": f"{nxt['token_code']} is now being served.",
            "department_id": department_id,
            "token_code": nxt["token_code"],
        }


def skip_token(department_id, admin_id):
    with get_db(write=True) as connection:
        if not _department_exists(connection, department_id):
            return {"ok": False, "error": "Choose a department first."}
        serving = connection.execute(
            """
            SELECT * FROM tokens
            WHERE department_id = ? AND status = 'serving'
            ORDER BY called_at DESC LIMIT 1
            """,
            (department_id,),
        ).fetchone()
        if serving:
            connection.execute(
                "UPDATE tokens SET status = 'skipped', completed_at = ? WHERE id = ?",
                (_stamp(_now()), serving["id"]),
            )
            _event(connection, serving["id"], "skipped", "admin", admin_id, "Skipped by staff")
            skipped = serving["token_code"]
        else:
            head = _next_waiting(connection, department_id)
            if not head:
                return {"ok": False, "error": "There is nobody to skip."}
            connection.execute(
                "UPDATE tokens SET status = 'skipped', completed_at = ? WHERE id = ?",
                (_stamp(_now()), head["id"]),
            )
            _event(connection, head["id"], "skipped", "admin", admin_id, "Skipped before being called")
            skipped = head["token_code"]
        nxt = _next_waiting(connection, department_id)
        called = None
        if nxt:
            connection.execute(
                "UPDATE tokens SET status = 'serving', called_at = ? WHERE id = ?",
                (_stamp(_now()), nxt["id"]),
            )
            _event(connection, nxt["id"], "called", "admin", admin_id, "Called to the desk")
            called = nxt["token_code"]
        message = f"{skipped} was skipped."
        if called:
            message += f" {called} is now being served."
        return {"ok": True, "message": message, "department_id": department_id, "token_code": called or skipped}


def complete_service(department_id, admin_id):
    with get_db(write=True) as connection:
        if not _department_exists(connection, department_id):
            return {"ok": False, "error": "Choose a department first."}
        serving = connection.execute(
            "SELECT * FROM tokens WHERE department_id = ? AND status = 'serving'",
            (department_id,),
        ).fetchone()
        if not serving:
            return {"ok": False, "error": "Nobody is being served in this department."}
        connection.execute(
            "UPDATE tokens SET status = 'completed', completed_at = ? WHERE id = ?",
            (_stamp(_now()), serving["id"]),
        )
        _event(connection, serving["id"], "completed", "admin", admin_id, "Visit completed")
        return {
            "ok": True,
            "message": f"{serving['token_code']} is complete. The counter is free.",
            "department_id": department_id,
            "token_code": serving["token_code"],
        }


def set_priority(public_ref, admin_id, allowed):
    if not allowed:
        return {"ok": False, "error": "Your account cannot change priority. Sign in as a supervisor."}
    with get_db(write=True) as connection:
        token = connection.execute(
            "SELECT * FROM tokens WHERE public_ref = ?", (public_ref,)
        ).fetchone()
        if not token:
            return {"ok": False, "error": "Token not found."}
        if token["status"] != "waiting":
            return {"ok": False, "error": "Priority can only be set while the patient is waiting."}
        new_value = 0 if token["is_priority"] else 1
        connection.execute(
            "UPDATE tokens SET is_priority = ? WHERE id = ?", (new_value, token["id"])
        )
        detail = "Marked as priority" if new_value else "Priority cleared"
        _event(connection, token["id"], "priority", "admin", admin_id, detail)
        return {
            "ok": True,
            "message": f"{token['token_code']}: {detail.lower()}.",
            "department_id": token["department_id"],
            "token_code": token["token_code"],
        }


def reset_queue(department_id, admin_id, confirm):
    if confirm != "RESET":
        return {"ok": False, "error": "Type RESET to confirm."}
    with get_db(write=True) as connection:
        if not _department_exists(connection, department_id):
            return {"ok": False, "error": "Choose a department first."}
        rows = connection.execute(
            """
            SELECT * FROM tokens
            WHERE department_id = ? AND status IN ('waiting', 'serving')
            """,
            (department_id,),
        ).fetchall()
        if not rows:
            return {"ok": False, "error": "This department has no active tokens."}
        for row in rows:
            connection.execute(
                "UPDATE tokens SET status = 'cancelled', completed_at = ? WHERE id = ?",
                (_stamp(_now()), row["id"]),
            )
            _event(connection, row["id"], "reset", "admin", admin_id, "Queue reset by staff")
        return {
            "ok": True,
            "message": f"{len(rows)} active token{'s' if len(rows) != 1 else ''} cleared.",
            "department_id": department_id,
        }


def _department_exists(connection, department_id):
    try:
        department_id = int(department_id)
    except (TypeError, ValueError):
        return False
    return connection.execute(
        "SELECT 1 FROM departments WHERE id = ? AND is_active = 1", (department_id,)
    ).fetchone()


def analytics_data():
    today = _today()
    start = (_now() - timedelta(days=6)).strftime("%Y-%m-%d")
    with get_db() as connection:
        daily_rows = {
            row["service_date"]: row["c"]
            for row in connection.execute(
                """
                SELECT service_date, COUNT(*) AS c
                FROM tokens
                WHERE service_date >= ?
                GROUP BY service_date
                """,
                (start,),
            )
        }
        labels = []
        volumes = []
        day = _now().date() - timedelta(days=6)
        for _offset in range(7):
            key = day.strftime("%Y-%m-%d")
            labels.append(day.strftime("%d %b"))
            volumes.append(int(daily_rows.get(key, 0)))
            day += timedelta(days=1)

        status_rows = {
            row["status"]: row["c"]
            for row in connection.execute(
                """
                SELECT status, COUNT(*) AS c
                FROM tokens
                WHERE service_date = ?
                GROUP BY status
                """,
                (today,),
            )
        }
        pending = status_rows.get("waiting", 0) + status_rows.get("serving", 0)
        completed = status_rows.get("completed", 0)
        other = status_rows.get("skipped", 0) + status_rows.get("cancelled", 0)

        departments = [
            dict(row)
            for row in connection.execute(
                """
                SELECT d.name, COUNT(t.id) AS c
                FROM departments d
                LEFT JOIN tokens t ON t.department_id = d.id AND t.service_date = ?
                GROUP BY d.id
                ORDER BY d.name
                """,
                (today,),
            )
        ]
        waits = [
            dict(row)
            for row in connection.execute(
                """
                SELECT d.name,
                       ROUND(AVG((julianday(t.called_at) - julianday(t.joined_at)) * 1440.0), 1) AS mins
                FROM departments d
                LEFT JOIN tokens t
                  ON t.department_id = d.id
                 AND t.called_at IS NOT NULL
                 AND t.service_date >= ?
                GROUP BY d.id
                ORDER BY d.name
                """,
                (start,),
            )
        ]
        trend_rows = {
            row["service_date"]: row["mins"]
            for row in connection.execute(
                """
                SELECT service_date,
                       AVG((julianday(called_at) - julianday(joined_at)) * 1440.0) AS mins
                FROM tokens
                WHERE called_at IS NOT NULL AND service_date >= ?
                GROUP BY service_date
                """,
                (start,),
            )
        }
        trend = []
        day = _now().date() - timedelta(days=6)
        for _offset in range(7):
            key = day.strftime("%Y-%m-%d")
            value = trend_rows.get(key)
            trend.append(round(value, 1) if value is not None else 0)
            day += timedelta(days=1)

        hourly_map = {
            row["hour"]: row["c"]
            for row in connection.execute(
                """
                SELECT strftime('%H', joined_at) AS hour, COUNT(*) AS c
                FROM tokens
                WHERE service_date = ?
                GROUP BY hour
                """,
                (today,),
            )
        }
        hours = [f"{hour:02d}:00" for hour in range(8, 19)]
        hourly = [int(hourly_map.get(f"{hour:02d}", 0)) for hour in range(8, 19)]

    return {
        "ok": True,
        "daily": {"labels": labels, "values": volumes},
        "status": {"completed": completed, "pending": pending, "closed_other": other},
        "departments": {
            "labels": [row["name"] for row in departments],
            "values": [row["c"] for row in departments],
        },
        "waits": {
            "labels": [row["name"] for row in waits],
            "values": [row["mins"] or 0 for row in waits],
        },
        "trend": {"labels": labels, "values": trend},
        "hourly": {"labels": hours, "values": hourly},
    }


def format_minutes(value):
    if value is None:
        return "—"
    minutes = int(round(value))
    if minutes <= 0:
        return "Under a minute"
    if minutes < 60:
        return f"{minutes} min"
    hours, remainder = divmod(minutes, 60)
    if remainder == 0:
        return f"{hours} hr"
    return f"{hours} hr {remainder} min"
