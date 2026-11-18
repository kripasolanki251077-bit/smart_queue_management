"""
File-based storage for Smart Virtual Queue Management System.
Uses Python standard library (json) to persist patients and queue tokens.
No external database required.
Clean English throughout.
"""

import json
import os
import threading
from datetime import datetime, timedelta

DATA_DIR = os.path.join(os.path.abspath(os.path.dirname(__file__)), "data")
DATA_FILE = os.path.join(DATA_DIR, "queue_data.json")
_lock = threading.Lock()

DEPARTMENTS = [
    {
        "code": "GEN",
        "name": "General Medicine",
        "doctor": "Dr. Sarah Jenkins (MBBS, MD)",
        "room": "Room 101, Ground Floor",
        "description": "General checkups, seasonal infections, fever, and routine prescriptions.",
        "avg_minutes": 8,
    },
    {
        "code": "CAR",
        "name": "Cardiology",
        "doctor": "Dr. Robert Chen (DM Cardiology)",
        "room": "Room 204, Level 2",
        "description": "Heart assessments, ECG reviews, blood pressure management, and follow-ups.",
        "avg_minutes": 15,
    },
    {
        "code": "ORT",
        "name": "Orthopedics",
        "doctor": "Dr. Anita Desai (MS Ortho)",
        "room": "Room 108, Level 1",
        "description": "Joint pains, spine issues, bone fractures, sprains, and sports injuries.",
        "avg_minutes": 12,
    },
    {
        "code": "DER",
        "name": "Dermatology",
        "doctor": "Dr. Marcus Vance (MD Dermatology)",
        "room": "Room 210, Level 2",
        "description": "Skin health, rashes, hair and scalp treatments, and allergy evaluations.",
        "avg_minutes": 10,
    },
]


def _now():
    return datetime.now().replace(microsecond=0)


def _now_str():
    return _now().strftime("%Y-%m-%d %H:%M:%S")


def _today_str():
    return _now().strftime("%Y-%m-%d")


def _initial_seed_data():
    """Generates initial sample data for demonstration."""
    today = _today_str()
    now = _now()

    patients = [
        {"id": 1, "name": "Rahul Sharma", "mobile": "9876543210", "created_at": (now - timedelta(hours=3)).strftime("%Y-%m-%d %H:%M:%S")},
        {"id": 2, "name": "Priya Patel", "mobile": "9812345678", "created_at": (now - timedelta(hours=2, minutes=30)).strftime("%Y-%m-%d %H:%M:%S")},
        {"id": 3, "name": "Amit Kumar", "mobile": "9823456789", "created_at": (now - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S")},
        {"id": 4, "name": "Sneha Gupta", "mobile": "9834567890", "created_at": (now - timedelta(hours=1, minutes=45)).strftime("%Y-%m-%d %H:%M:%S")},
        {"id": 5, "name": "David Wilson", "mobile": "9845678901", "created_at": (now - timedelta(hours=1, minutes=30)).strftime("%Y-%m-%d %H:%M:%S")},
        {"id": 6, "name": "Ananya Roy", "mobile": "9856789012", "created_at": (now - timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S")},
        {"id": 7, "name": "Vikram Malhotra", "mobile": "9867890123", "created_at": (now - timedelta(minutes=40)).strftime("%Y-%m-%d %H:%M:%S")},
        {"id": 8, "name": "Meera Joshi", "mobile": "9878901234", "created_at": (now - timedelta(minutes=25)).strftime("%Y-%m-%d %H:%M:%S")},
    ]

    tokens = [
        # General Medicine: 1 completed, 1 serving, 1 waiting
        {
            "id": 1,
            "token_code": "GEN-001",
            "token_number": 1,
            "department_code": "GEN",
            "patient_name": "Rahul Sharma",
            "mobile": "9876543210",
            "status": "Completed",
            "date": today,
            "joined_at": (now - timedelta(hours=2, minutes=10)).strftime("%Y-%m-%d %H:%M:%S"),
            "called_at": (now - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S"),
            "completed_at": (now - timedelta(hours=1, minutes=50)).strftime("%Y-%m-%d %H:%M:%S"),
        },
        {
            "id": 2,
            "token_code": "GEN-002",
            "token_number": 2,
            "department_code": "GEN",
            "patient_name": "Amit Kumar",
            "mobile": "9823456789",
            "status": "Serving",
            "date": today,
            "joined_at": (now - timedelta(minutes=45)).strftime("%Y-%m-%d %H:%M:%S"),
            "called_at": (now - timedelta(minutes=6)).strftime("%Y-%m-%d %H:%M:%S"),
            "completed_at": None,
        },
        {
            "id": 3,
            "token_code": "GEN-003",
            "token_number": 3,
            "department_code": "GEN",
            "patient_name": "Vikram Malhotra",
            "mobile": "9867890123",
            "status": "Waiting",
            "date": today,
            "joined_at": (now - timedelta(minutes=20)).strftime("%Y-%m-%d %H:%M:%S"),
            "called_at": None,
            "completed_at": None,
        },

        # Cardiology: 1 serving, 1 waiting
        {
            "id": 4,
            "token_code": "CAR-001",
            "token_number": 1,
            "department_code": "CAR",
            "patient_name": "Priya Patel",
            "mobile": "9812345678",
            "status": "Serving",
            "date": today,
            "joined_at": (now - timedelta(minutes=50)).strftime("%Y-%m-%d %H:%M:%S"),
            "called_at": (now - timedelta(minutes=10)).strftime("%Y-%m-%d %H:%M:%S"),
            "completed_at": None,
        },
        {
            "id": 5,
            "token_code": "CAR-002",
            "token_number": 2,
            "department_code": "CAR",
            "patient_name": "Sneha Gupta",
            "mobile": "9834567890",
            "status": "Waiting",
            "date": today,
            "joined_at": (now - timedelta(minutes=30)).strftime("%Y-%m-%d %H:%M:%S"),
            "called_at": None,
            "completed_at": None,
        },

        # Orthopedics: 1 completed, 1 waiting
        {
            "id": 6,
            "token_code": "ORT-001",
            "token_number": 1,
            "department_code": "ORT",
            "patient_name": "David Wilson",
            "mobile": "9845678901",
            "status": "Completed",
            "date": today,
            "joined_at": (now - timedelta(hours=1, minutes=30)).strftime("%Y-%m-%d %H:%M:%S"),
            "called_at": (now - timedelta(hours=1, minutes=15)).strftime("%Y-%m-%d %H:%M:%S"),
            "completed_at": (now - timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S"),
        },
        {
            "id": 7,
            "token_code": "ORT-002",
            "token_number": 2,
            "department_code": "ORT",
            "patient_name": "Ananya Roy",
            "mobile": "9856789012",
            "status": "Waiting",
            "date": today,
            "joined_at": (now - timedelta(minutes=35)).strftime("%Y-%m-%d %H:%M:%S"),
            "called_at": None,
            "completed_at": None,
        },

        # Dermatology: 1 waiting
        {
            "id": 8,
            "token_code": "DER-001",
            "token_number": 1,
            "department_code": "DER",
            "patient_name": "Meera Joshi",
            "mobile": "9878901234",
            "status": "Waiting",
            "date": today,
            "joined_at": (now - timedelta(minutes=25)).strftime("%Y-%m-%d %H:%M:%S"),
            "called_at": None,
            "completed_at": None,
        },
    ]

    return {
        "departments": DEPARTMENTS,
        "patients": patients,
        "tokens": tokens,
        "last_token_id": 8,
        "last_patient_id": 8,
        "admin": {
            "username": "admin",
            "password": "admin123",
            "full_name": "Dr. Administrator",
        },
    }


def load_data():
    """Loads JSON data from file or initializes if absent."""
    os.makedirs(DATA_DIR, exist_ok=True)
    with _lock:
        if not os.path.exists(DATA_FILE):
            data = _initial_seed_data()
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            return data
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                data["departments"] = DEPARTMENTS
                return data
        except Exception:
            data = _initial_seed_data()
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            return data


def save_data(data):
    """Saves data to JSON file atomically."""
    os.makedirs(DATA_DIR, exist_ok=True)
    with _lock:
        tmp_file = DATA_FILE + ".tmp"
        with open(tmp_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        if os.path.exists(DATA_FILE):
            os.replace(tmp_file, DATA_FILE)
        else:
            os.rename(tmp_file, DATA_FILE)


def get_departments():
    """Returns the list of 4 departments."""
    return DEPARTMENTS


def get_department_by_code(code):
    """Finds department by code."""
    code = (code or "").upper().strip()
    for d in DEPARTMENTS:
        if d["code"] == code:
            return d
    return None


def register_patient(name, mobile, department_code):
    """
    Registers a patient and issues an automatic department-wise token.
    Validates name and mobile.
    """
    name = " ".join((name or "").strip().split())
    mobile = "".join(filter(str.isdigit, (mobile or "").strip()))

    if len(name) < 2 or len(name) > 70:
        return None, "Please enter a valid patient name (2 to 70 characters)."

    if len(mobile) == 12 and mobile.startswith("91"):
        mobile = mobile[2:]
    if len(mobile) == 11 and mobile.startswith("0"):
        mobile = mobile[1:]

    if len(mobile) != 10:
        return None, "Please enter a valid 10-digit mobile number."

    dept = get_department_by_code(department_code)
    if not dept:
        return None, "Please select a valid department."

    data = load_data()
    today = _today_str()

    for t in data["tokens"]:
        if t["mobile"] == mobile and t["department_code"] == dept["code"]:
            if t["status"] in ("Waiting", "Serving") and t["date"] == today:
                return t, f"Notice: An active token ({t['token_code']}) already exists for this mobile number."

    existing_numbers = [
        t["token_number"]
        for t in data["tokens"]
        if t["department_code"] == dept["code"] and t.get("date") == today
    ]
    next_number = (max(existing_numbers) + 1) if existing_numbers else 1
    token_code = f"{dept['code']}-{next_number:03d}"

    data["last_token_id"] = data.get("last_token_id", 0) + 1
    data["last_patient_id"] = data.get("last_patient_id", 0) + 1

    new_patient = {
        "id": data["last_patient_id"],
        "name": name,
        "mobile": mobile,
        "created_at": _now_str(),
    }
    data["patients"].append(new_patient)

    new_token = {
        "id": data["last_token_id"],
        "token_code": token_code,
        "token_number": next_number,
        "department_code": dept["code"],
        "patient_name": name,
        "mobile": mobile,
        "status": "Waiting",
        "date": today,
        "joined_at": _now_str(),
        "called_at": None,
        "completed_at": None,
    }
    data["tokens"].append(new_token)
    save_data(data)

    return new_token, None


def get_token_details(token_code_or_id):
    """
    Retrieves full token details, queue position, and estimated wait time.
    """
    data = load_data()
    target = None
    token_query = str(token_code_or_id).upper().strip()

    for t in data["tokens"]:
        if str(t.get("id")) == token_query or t.get("token_code") == token_query:
            target = t
            break

    if not target:
        return None

    dept = get_department_by_code(target["department_code"]) or {}
    avg_mins = dept.get("avg_minutes", 10)

    people_ahead = 0
    now_serving_token = None

    for t in data["tokens"]:
        if t["department_code"] == target["department_code"] and t.get("date") == target.get("date"):
            if t["status"] == "Serving":
                now_serving_token = t["token_code"]
            elif t["status"] == "Waiting":
                if t["id"] < target["id"]:
                    people_ahead += 1

    queue_position = people_ahead + 1 if target["status"] == "Waiting" else 0
    serving_factor = 1 if (now_serving_token and target["status"] == "Waiting") else 0
    estimated_wait = (people_ahead + serving_factor) * avg_mins if target["status"] == "Waiting" else 0

    return {
        **target,
        "department_name": dept.get("name", target["department_code"]),
        "doctor": dept.get("doctor", "Consultant Doctor"),
        "room": dept.get("room", "Desk"),
        "avg_minutes": avg_mins,
        "people_ahead": people_ahead,
        "queue_position": queue_position,
        "estimated_wait": estimated_wait,
        "now_serving": now_serving_token or "None",
        "can_cancel": target["status"] == "Waiting",
    }


def cancel_token(token_code_or_id):
    """Cancels a token if still in Waiting status."""
    data = load_data()
    target = None
    query = str(token_code_or_id).upper().strip()

    for t in data["tokens"]:
        if str(t.get("id")) == query or t.get("token_code") == query:
            target = t
            break

    if not target:
        return False, "Token not found."

    if target["status"] != "Waiting":
        return False, f"Token cannot be cancelled because it is already {target['status']}."

    target["status"] = "Cancelled"
    target["completed_at"] = _now_str()
    save_data(data)
    return True, f"Token {target['token_code']} has been cancelled."


def get_department_summary():
    """Returns overview of all 4 departments with current counters."""
    data = load_data()
    today = _today_str()
    summaries = []

    for dept in DEPARTMENTS:
        waiting = 0
        serving = 0
        completed = 0
        now_serving = None

        for t in data["tokens"]:
            if t["department_code"] == dept["code"] and t.get("date") == today:
                if t["status"] == "Waiting":
                    waiting += 1
                elif t["status"] == "Serving":
                    serving += 1
                    now_serving = t["token_code"]
                elif t["status"] == "Completed":
                    completed += 1

        summaries.append({
            **dept,
            "waiting": waiting,
            "serving": serving,
            "completed": completed,
            "now_serving": now_serving or "—",
            "current_wait": waiting * dept["avg_minutes"],
        })

    return summaries


def get_admin_dashboard_data(selected_dept=None, status_filter=None, search_query=None):
    """
    Returns data required for the admin dashboard.
    """
    data = load_data()
    today = _today_str()
    selected_dept = (selected_dept or "").upper().strip()
    status_filter = (status_filter or "").strip()
    search_query = (search_query or "").lower().strip()

    all_today_tokens = [t for t in data["tokens"] if t.get("date") == today]

    total_registered = len(data["patients"])
    total_waiting = sum(1 for t in all_today_tokens if t["status"] == "Waiting")
    total_serving = sum(1 for t in all_today_tokens if t["status"] == "Serving")
    total_completed = sum(1 for t in all_today_tokens if t["status"] == "Completed")
    total_skipped = sum(1 for t in all_today_tokens if t["status"] == "Skipped")

    currently_serving = None
    for t in all_today_tokens:
        if t["status"] == "Serving":
            if not selected_dept or t["department_code"] == selected_dept:
                currently_serving = t
                break

    table_tokens = []
    for t in data["tokens"]:
        if selected_dept and t["department_code"] != selected_dept:
            continue
        if status_filter and status_filter.lower() != "all":
            if t["status"].lower() != status_filter.lower():
                continue
        if search_query:
            match = (
                search_query in t["token_code"].lower()
                or search_query in t["patient_name"].lower()
                or search_query in t["mobile"]
            )
            if not match:
                continue

        dept = get_department_by_code(t["department_code"])
        dept_name = dept["name"] if dept else t["department_code"]

        table_tokens.append({
            **t,
            "department_name": dept_name,
        })

    def sort_key(item):
        st = item["status"]
        if st == "Serving":
            return (0, item["id"])
        if st == "Waiting":
            return (1, item["id"])
        return (2, -item["id"])

    table_tokens.sort(key=sort_key)

    return {
        "departments": DEPARTMENTS,
        "selected_dept": selected_dept,
        "status_filter": status_filter or "all",
        "search_query": search_query,
        "stats": {
            "registered": total_registered,
            "waiting": total_waiting,
            "serving": total_serving,
            "completed": total_completed,
            "skipped": total_skipped,
        },
        "currently_serving": currently_serving,
        "tokens": table_tokens,
    }


def call_next(department_code):
    """
    Completes current serving patient (if any) and calls next waiting patient.
    """
    dept = get_department_by_code(department_code)
    if not dept:
        return False, "Please select a valid department."

    data = load_data()
    today = _today_str()
    now = _now_str()

    completed_code = None
    for t in data["tokens"]:
        if t["department_code"] == dept["code"] and t["status"] == "Serving" and t.get("date") == today:
            t["status"] = "Completed"
            t["completed_at"] = now
            completed_code = t["token_code"]

    next_patient = None
    for t in data["tokens"]:
        if t["department_code"] == dept["code"] and t["status"] == "Waiting" and t.get("date") == today:
            next_patient = t
            break

    if not next_patient:
        save_data(data)
        if completed_code:
            return True, f"Token {completed_code} completed. Counter is now free."
        return False, f"No patients are waiting in {dept['name']}."

    next_patient["status"] = "Serving"
    next_patient["called_at"] = now
    save_data(data)

    msg = f"Called {next_patient['token_code']} ({next_patient['patient_name']}) to the counter!"
    if completed_code:
        msg = f"Completed {completed_code}. " + msg
    return True, msg


def skip_token(department_code):
    """
    Skips current serving patient (or first waiting patient) and calls next.
    """
    dept = get_department_by_code(department_code)
    if not dept:
        return False, "Please select a valid department."

    data = load_data()
    today = _today_str()
    now = _now_str()

    skipped_code = None
    for t in data["tokens"]:
        if t["department_code"] == dept["code"] and t["status"] == "Serving" and t.get("date") == today:
            t["status"] = "Skipped"
            t["completed_at"] = now
            skipped_code = t["token_code"]
            break

    if not skipped_code:
        for t in data["tokens"]:
            if t["department_code"] == dept["code"] and t["status"] == "Waiting" and t.get("date") == today:
                t["status"] = "Skipped"
                t["completed_at"] = now
                skipped_code = t["token_code"]
                break

    if not skipped_code:
        return False, f"Nobody to skip in {dept['name']}."

    next_patient = None
    for t in data["tokens"]:
        if t["department_code"] == dept["code"] and t["status"] == "Waiting" and t.get("date") == today:
            next_patient = t
            break

    if next_patient:
        next_patient["status"] = "Serving"
        next_patient["called_at"] = now
        save_data(data)
        return True, f"Skipped {skipped_code}. Token {next_patient['token_code']} ({next_patient['patient_name']}) is now being served."

    save_data(data)
    return True, f"Skipped {skipped_code}. No more patients waiting in {dept['name']}."


def complete_service(department_code):
    """
    Marks the currently serving patient in the department as Completed.
    """
    dept = get_department_by_code(department_code)
    if not dept:
        return False, "Please select a valid department."

    data = load_data()
    today = _today_str()
    now = _now_str()

    found = None
    for t in data["tokens"]:
        if t["department_code"] == dept["code"] and t["status"] == "Serving" and t.get("date") == today:
            t["status"] = "Completed"
            t["completed_at"] = now
            found = t["token_code"]
            break

    if not found:
        return False, f"Nobody is currently being served in {dept['name']}."

    save_data(data)
    return True, f"Service completed for token {found}. Counter is now free."


def get_queue_history(query=None):
    """
    Returns list of tokens matching a mobile number or token code, or recent tokens.
    """
    data = load_data()
    query = (query or "").strip().lower()
    results = []

    for t in data["tokens"]:
        if query:
            if query in t["mobile"] or query in t["token_code"].lower() or query in t["patient_name"].lower():
                dept = get_department_by_code(t["department_code"])
                results.append({
                    **t,
                    "department_name": dept["name"] if dept else t["department_code"],
                })
        else:
            dept = get_department_by_code(t["department_code"])
            results.append({
                **t,
                "department_name": dept["name"] if dept else t["department_code"],
            })

    results.sort(key=lambda x: x["id"], reverse=True)
    return results[:50]


def verify_admin(username, password):
    """Checks admin credentials."""
    data = load_data()
    admin = data.get("admin", {})
    return (
        username.strip() == admin.get("username", "admin")
        and password.strip() == admin.get("password", "admin123")
    )
